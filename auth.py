import streamlit as st
from typing import Optional
from models.user import User, create_user_with_role
from services.data_manager import DataManager

class AuthManager:
    """Authentication manager for the application"""
    
    def __init__(self):
        self.data_manager = DataManager()
        
        # Initialize session state
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = False
        if 'current_user' not in st.session_state:
            st.session_state.current_user = None
    
    def show_login_form(self):
        """Display login form"""
        st.markdown("""
        <style>
        .login-container {
            max-width: 400px;
            margin: 0 auto;
            padding: 2rem;
            border: 1px solid #ddd;
            border-radius: 10px;
            background-color: #f9f9f9;
        }
        .login-header {
            text-align: center;
            color: #003366;
            margin-bottom: 2rem;
        }
        </style>
        """, unsafe_allow_html=True)
        
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        st.markdown('<h2 class="login-header">🔐 System Login</h2>', unsafe_allow_html=True)
        
        # Check if this is the first run (no users exist)
        users = self.data_manager.load_users()
        
        if not users:
            st.warning("No users found. Creating default administrator account.")
            st.info("Default admin credentials: admin / admin123")
            
            # Create default admin user
            admin_user = create_user_with_role(
                username="admin",
                password="admin123",
                role="Admin",
                first_name="System",
                last_name="Administrator",
                email="admin@vrc.com"
            )
            
            if self.data_manager.save_user(admin_user):
                st.success("Default administrator account created!")
                st.rerun()
            else:
                st.error("Failed to create administrator account")
                return
        
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.form_submit_button("🔑 Login", type="primary"):
                    if username and password:
                        user = self.data_manager.authenticate_user(username, password)
                        if user:
                            st.session_state.authenticated = True
                            st.session_state.current_user = user
                            st.success(f"Welcome, {user.get_full_name()}!")
                            st.rerun()
                        else:
                            st.error("Invalid username or password")
                    else:
                        st.error("Please enter username and password")
            
            with col2:
                if st.form_submit_button("ℹ️ Help"):
                    st.info("Contact your system administrator for login assistance")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # System information
        st.markdown("---")
        st.markdown(
            '<p style="text-align: center; color: #666; font-size: 0.9rem;">'
            'Victory Rehabilitation Centre Management System<br>'
            '"Every Life Matters"</p>',
            unsafe_allow_html=True
        )
    
    def logout(self):
        """Logout current user"""
        st.session_state.authenticated = False
        st.session_state.current_user = None
        st.rerun()
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated"""
        return st.session_state.get('authenticated', False)
    
    def get_current_user(self) -> Optional[User]:
        """Get current authenticated user"""
        return st.session_state.get('current_user')
    
    def has_permission(self, permission: str) -> bool:
        """Check if current user has permission"""
        user = self.get_current_user()
        if user:
            return user.has_permission(permission)
        return False
    
    def require_permission(self, permission: str, error_message: Optional[str] = None):
        """Require specific permission or show error"""
        if not self.has_permission(permission):
            if error_message:
                st.error(error_message)
            else:
                st.error(f"Access denied. Required permission: {permission}")
            st.stop()
    
    def show_user_info(self):
        """Show current user information in sidebar"""
        if self.is_authenticated():
            user = self.get_current_user()
            st.sidebar.markdown("---")
            st.sidebar.markdown("**👤 Current User**")
            st.sidebar.write(f"**Name:** {user.get_full_name()}")
            st.sidebar.write(f"**Role:** {user.role}")
            st.sidebar.write(f"**Username:** {user.username}")
            
            if st.sidebar.button("🚪 Logout"):
                self.logout()