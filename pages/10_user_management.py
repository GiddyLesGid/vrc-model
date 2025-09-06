import streamlit as st
import pandas as pd
from datetime import datetime
from models.user import User, create_user_with_role, ROLE_PERMISSIONS, Permissions
from services.data_manager import DataManager

st.set_page_config(page_title="User Management", page_icon="👤", layout="wide")

# Apply custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #228B22;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .section-header {
        color: #003366;
        border-bottom: 2px solid #228B22;
        padding-bottom: 0.5rem;
        margin-top: 2rem;
    }
    .user-card {
        border: 1px solid #ddd;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        background-color: #f9f9f9;
    }
    .admin-badge {
        background-color: #dc3545;
        color: white;
        padding: 0.2rem 0.5rem;
        border-radius: 15px;
        font-size: 0.8rem;
    }
    .role-badge {
        background-color: #007bff;
        color: white;
        padding: 0.2rem 0.5rem;
        border-radius: 15px;
        font-size: 0.8rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">👤 User Management</h1>', unsafe_allow_html=True)

# Check admin access
if 'user_role' not in st.session_state:
    st.session_state.user_role = "Admin"  # Default for demo

if st.session_state.user_role != "Admin":
    st.error("🚫 Access Denied: Only administrators can access user management")
    st.stop()

# Initialize data manager
data_manager = DataManager()

# Sidebar navigation
with st.sidebar:
    st.header("User Management")
    page = st.radio(
        "Select Action",
        ["View Users", "Add User", "Role Management", "System Settings"]
    )

if page == "View Users":
    st.markdown('<h2 class="section-header">System Users</h2>', unsafe_allow_html=True)
    
    # Load users
    users = data_manager.load_users()
    
    if not users:
        st.info("No users found. Create the first administrator account!")
        if st.button("Create First Admin"):
            st.session_state.create_first_admin = True
            st.rerun()
    else:
        # Search functionality
        search_term = st.text_input("🔍 Search Users", placeholder="Username, name, or email")
        
        # Filter users
        filtered_users = users
        if search_term:
            filtered_users = [u for u in users if 
                            search_term.lower() in u.username.lower() or
                            search_term.lower() in u.get_full_name().lower() or
                            search_term.lower() in u.email.lower()]
        
        # User summary
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Users", len(users))
        
        with col2:
            active_users = len([u for u in users if u.is_active])
            st.metric("Active Users", active_users)
        
        with col3:
            admin_users = len([u for u in users if u.is_admin])
            st.metric("Administrators", admin_users)
        
        with col4:
            recent_logins = len([u for u in users if u.last_login and 
                               (datetime.now() - u.last_login).days <= 7])
            st.metric("Recent Logins", recent_logins)
        
        # User list
        st.subheader(f"👥 Users ({len(filtered_users)} found)")
        
        for user in filtered_users:
            with st.expander(f"{user.get_full_name()} (@{user.username})"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"**Username:** {user.username}")
                    st.write(f"**Email:** {user.email}")
                    st.write(f"**Role:** {user.role}")
                    
                    if user.is_admin:
                        st.markdown('<span class="admin-badge">Administrator</span>', unsafe_allow_html=True)
                    else:
                        st.markdown(f'<span class="role-badge">{user.role}</span>', unsafe_allow_html=True)
                
                with col2:
                    st.write(f"**Status:** {'Active' if user.is_active else 'Inactive'}")
                    st.write(f"**Created:** {user.created_date.strftime('%Y-%m-%d') if user.created_date else 'N/A'}")
                    st.write(f"**Last Login:** {user.last_login.strftime('%Y-%m-%d %H:%M') if user.last_login else 'Never'}")
                    st.write(f"**Login Count:** {user.login_count}")
                
                with col3:
                    st.write(f"**Permissions:** {len(user.permissions)}")
                    
                    # Action buttons
                    col_edit, col_disable, col_reset = st.columns(3)
                    
                    with col_edit:
                        if st.button(f"✏️ Edit", key=f"edit_{user.user_id}"):
                            st.session_state.editing_user_id = user.user_id
                            st.rerun()
                    
                    with col_disable:
                        action = "Enable" if not user.is_active else "Disable"
                        if st.button(f"{'✅' if not user.is_active else '❌'} {action}", key=f"toggle_{user.user_id}"):
                            user.is_active = not user.is_active
                            data_manager.save_user(user)
                            st.success(f"User {action.lower()}d successfully!")
                            st.rerun()
                    
                    with col_reset:
                        if st.button(f"🔑 Reset Password", key=f"reset_{user.user_id}"):
                            st.session_state.reset_password_user_id = user.user_id
                            st.rerun()

elif page == "Add User":
    st.markdown('<h2 class="section-header">Add New User</h2>', unsafe_allow_html=True)
    
    # Check if editing existing user
    editing_user = None
    if 'editing_user_id' in st.session_state:
        users = data_manager.load_users()
        editing_user = next((u for u in users if u.user_id == st.session_state.editing_user_id), None)
        if editing_user:
            st.info(f"Editing: {editing_user.get_full_name()} (@{editing_user.username})")
    
    # Check if creating first admin
    if 'create_first_admin' in st.session_state:
        st.warning("⚠️ Creating first administrator account")
    
    with st.form("user_form"):
        # Basic Information
        st.subheader("👤 Basic Information")
        col1, col2 = st.columns(2)
        
        with col1:
            username = st.text_input("Username*", value=editing_user.username if editing_user else "")
            first_name = st.text_input("First Name*", value=editing_user.first_name if editing_user else "")
            last_name = st.text_input("Last Name*", value=editing_user.last_name if editing_user else "")
        
        with col2:
            email = st.text_input("Email Address", value=editing_user.email if editing_user else "")
            role = st.selectbox("Role*", 
                              list(ROLE_PERMISSIONS.keys()),
                              index=list(ROLE_PERMISSIONS.keys()).index(editing_user.role) if editing_user else 0)
            is_active = st.checkbox("Active User", value=editing_user.is_active if editing_user else True)
        
        # Password section
        st.subheader("🔐 Authentication")
        if editing_user:
            st.info("Leave password fields empty to keep current password")
        
        col1, col2 = st.columns(2)
        
        with col1:
            password = st.text_input("Password*", type="password")
        
        with col2:
            confirm_password = st.text_input("Confirm Password*", type="password")
        
        # Custom permissions
        st.subheader("🔑 Permissions")
        
        # Show default permissions for selected role
        default_permissions = ROLE_PERMISSIONS.get(role, [])
        st.info(f"Default permissions for {role}: {len(default_permissions)} permissions")
        
        # Allow custom permission selection
        custom_permissions = st.checkbox("Customize Permissions")
        
        selected_permissions = default_permissions.copy()
        
        if custom_permissions:
            st.write("Select specific permissions:")
            
            # Group permissions by category
            permission_categories = {
                "Patient Management": [Permissions.PATIENT_VIEW, Permissions.PATIENT_CREATE, 
                                     Permissions.PATIENT_EDIT, Permissions.PATIENT_DELETE],
                "Clinical Operations": [Permissions.CLINICAL_VIEW, Permissions.CLINICAL_CREATE, 
                                      Permissions.CLINICAL_EDIT, Permissions.ASI_ASSESSMENT],
                "Staff Management": [Permissions.STAFF_VIEW, Permissions.STAFF_CREATE, 
                                   Permissions.STAFF_EDIT, Permissions.STAFF_DELETE],
                "Inventory Management": [Permissions.INVENTORY_VIEW, Permissions.INVENTORY_CREATE, 
                                       Permissions.INVENTORY_EDIT, Permissions.INVENTORY_STOCK],
                "Financial Management": [Permissions.FINANCIAL_VIEW, Permissions.FINANCIAL_CREATE, 
                                       Permissions.FINANCIAL_EDIT, Permissions.PAYMENT_RECORD, 
                                       Permissions.EXPENSE_RECORD],
                "Pocket Money": [Permissions.POCKET_MONEY_VIEW, Permissions.POCKET_MONEY_MANAGE],
                "Reports": [Permissions.REPORTS_VIEW, Permissions.REPORTS_EXPORT],
                "System Administration": [Permissions.USER_MANAGEMENT, Permissions.SYSTEM_SETTINGS, 
                                        Permissions.BACKUP_RESTORE]
            }
            
            selected_permissions = []
            
            for category, perms in permission_categories.items():
                st.write(f"**{category}**")
                category_col1, category_col2 = st.columns(2)
                
                for i, perm in enumerate(perms):
                    col = category_col1 if i % 2 == 0 else category_col2
                    with col:
                        perm_name = perm.replace("_", " ").title()
                        is_selected = perm in (editing_user.permissions if editing_user else default_permissions)
                        if st.checkbox(perm_name, value=is_selected, key=f"perm_{perm}"):
                            selected_permissions.append(perm)
        
        # Form submission
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.form_submit_button("💾 Save User", type="primary"):
                # Validation
                validation_errors = []
                
                if not username or not first_name or not last_name:
                    validation_errors.append("Username, first name, and last name are required")
                
                if not editing_user and not password:
                    validation_errors.append("Password is required for new users")
                
                if password and password != confirm_password:
                    validation_errors.append("Passwords do not match")
                
                if password and len(password) < 6:
                    validation_errors.append("Password must be at least 6 characters long")
                
                # Check for duplicate username
                existing_users = data_manager.load_users()
                if not editing_user and any(u.username == username for u in existing_users):
                    validation_errors.append("Username already exists")
                
                if validation_errors:
                    for error in validation_errors:
                        st.error(f"❌ {error}")
                else:
                    # Create or update user
                    if editing_user:
                        user = editing_user
                    else:
                        user = User()
                    
                    # Update user data
                    user.username = username
                    user.email = email
                    user.first_name = first_name
                    user.last_name = last_name
                    user.role = role
                    user.is_active = is_active
                    user.is_admin = (role == "Admin")
                    user.permissions = selected_permissions
                    user.last_updated = datetime.now()
                    
                    if not editing_user:
                        user.created_date = datetime.now()
                    
                    # Set password if provided
                    if password:
                        user.set_password(password)
                    
                    # Save user
                    if data_manager.save_user(user):
                        st.success(f"✅ User {'updated' if editing_user else 'created'} successfully!")
                        
                        # Clear session state
                        if 'editing_user_id' in st.session_state:
                            del st.session_state.editing_user_id
                        if 'create_first_admin' in st.session_state:
                            del st.session_state.create_first_admin
                        
                        st.rerun()
                    else:
                        st.error("❌ Failed to save user")
        
        with col2:
            if st.form_submit_button("🔄 Clear Form"):
                if 'editing_user_id' in st.session_state:
                    del st.session_state.editing_user_id
                if 'create_first_admin' in st.session_state:
                    del st.session_state.create_first_admin
                st.rerun()
        
        with col3:
            if editing_user and st.form_submit_button("❌ Cancel Edit"):
                if 'editing_user_id' in st.session_state:
                    del st.session_state.editing_user_id
                st.rerun()

elif page == "Role Management":
    st.markdown('<h2 class="section-header">Role Management</h2>', unsafe_allow_html=True)
    
    # Display role information
    st.subheader("📋 Available Roles and Permissions")
    
    for role_name, permissions in ROLE_PERMISSIONS.items():
        with st.expander(f"{role_name} ({len(permissions)} permissions)"):
            # Categorize permissions for better display
            permission_categories = {}
            
            for perm in permissions:
                category = perm.split('_')[0].title()
                if category not in permission_categories:
                    permission_categories[category] = []
                permission_categories[category].append(perm.replace('_', ' ').title())
            
            for category, perms in permission_categories.items():
                st.write(f"**{category}:**")
                for perm in perms:
                    st.write(f"  • {perm}")
    
    # Role assignment summary
    st.subheader("👥 Current Role Assignments")
    
    users = data_manager.load_users()
    
    if users:
        role_counts = {}
        for user in users:
            role = user.role
            role_counts[role] = role_counts.get(role, 0) + 1
        
        role_df = pd.DataFrame(list(role_counts.items()), columns=['Role', 'User Count'])
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.dataframe(role_df, use_container_width=True)
        
        with col2:
            if len(role_df) > 0:
                st.bar_chart(role_df.set_index('Role'))

elif page == "System Settings":
    st.markdown('<h2 class="section-header">System Settings</h2>', unsafe_allow_html=True)
    
    # System information
    st.subheader("ℹ️ System Information")
    
    users = data_manager.load_users()
    patients = data_manager.load_patients()
    staff = data_manager.load_staff()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Users", len(users))
        st.metric("Total Patients", len(patients))
    
    with col2:
        st.metric("Total Staff", len(staff))
        st.metric("System Version", "1.0.0")
    
    with col3:
        st.metric("Database Type", "JSON File System")
        st.metric("Data Directory", "data/")
    
    # Backup and maintenance
    st.subheader("🔧 System Maintenance")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📦 Create Data Backup"):
            backup_dir = f"backups/backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            if data_manager.backup_data(backup_dir):
                st.success(f"✅ Backup created successfully: {backup_dir}")
            else:
                st.error("❌ Backup failed")
    
    with col2:
        if st.button("🗑️ Clear System Logs"):
            st.warning("⚠️ This feature is not yet implemented")
    
    # Security settings
    st.subheader("🔐 Security Settings")
    
    st.info("Security settings will be implemented in future versions")

# Password reset modal
if 'reset_password_user_id' in st.session_state:
    st.markdown("---")
    st.subheader("🔑 Reset User Password")
    
    users = data_manager.load_users()
    reset_user = next((u for u in users if u.user_id == st.session_state.reset_password_user_id), None)
    
    if reset_user:
        st.info(f"Resetting password for: {reset_user.get_full_name()} (@{reset_user.username})")
        
        with st.form("reset_password_form"):
            new_password = st.text_input("New Password", type="password")
            confirm_new_password = st.text_input("Confirm New Password", type="password")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.form_submit_button("🔑 Reset Password"):
                    if new_password and new_password == confirm_new_password and len(new_password) >= 6:
                        reset_user.set_password(new_password)
                        if data_manager.save_user(reset_user):
                            st.success("✅ Password reset successfully!")
                            del st.session_state.reset_password_user_id
                            st.rerun()
                        else:
                            st.error("❌ Failed to reset password")
                    else:
                        st.error("❌ Please enter a valid password (minimum 6 characters) and confirm it")
            
            with col2:
                if st.form_submit_button("❌ Cancel"):
                    del st.session_state.reset_password_user_id
                    st.rerun()

# Footer
st.markdown("---")
st.markdown(
    '<p style="text-align: center; color: #666;">Victory Rehabilitation Centre - User Management System</p>',
    unsafe_allow_html=True
)
