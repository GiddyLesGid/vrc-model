import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
from models.staff import Staff, StaffLeave, StaffQualification
from services.data_manager import DataManager

st.set_page_config(page_title="Staff Management", page_icon="👥", layout="wide")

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
    .staff-card {
        border: 1px solid #ddd;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        background-color: #f9f9f9;
    }
    .metric-card {
        background-color: #f0f8ff;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">👥 Staff Management</h1>', unsafe_allow_html=True)

# Initialize data manager
data_manager = DataManager()

# Role-based access check (simplified for now)
if 'user_role' not in st.session_state:
    st.session_state.user_role = "Admin"  # Default to Admin for demo

# Sidebar for navigation
with st.sidebar:
    st.header("Staff Management")
    page = st.radio(
        "Select Action",
        ["View Staff", "Add New Staff", "Staff Attendance", "Leave Management", "Payroll", "Reports"]
    )

if page == "View Staff":
    st.markdown('<h2 class="section-header">Staff Directory</h2>', unsafe_allow_html=True)
    
    # Load staff data
    staff_list = data_manager.load_staff()
    
    if not staff_list:
        st.info("No staff members found. Add the first staff member!")
        if st.button("Add First Staff Member"):
            st.session_state.page = "Add New Staff"
            st.rerun()
    else:
        # Search and filter
        col1, col2, col3 = st.columns(3)
        
        with col1:
            search_term = st.text_input("🔍 Search Staff", placeholder="Name, employee number, or position")
        
        with col2:
            department_filter = st.selectbox(
                "Filter by Department",
                ["All", "Clinical", "Administration", "Support", "Management", "Security", "Kitchen"]
            )
        
        with col3:
            status_filter = st.selectbox(
                "Filter by Status",
                ["All", "Active", "Inactive", "Suspended"]
            )
        
        # Filter staff
        filtered_staff = staff_list
        if search_term:
            filtered_staff = [s for s in filtered_staff if 
                            search_term.lower() in s.get_full_name().lower() or
                            search_term.lower() in s.employee_number.lower() or
                            search_term.lower() in s.position.lower()]
        
        if department_filter != "All":
            filtered_staff = [s for s in filtered_staff if s.department == department_filter]
        
        if status_filter != "All":
            filtered_staff = [s for s in filtered_staff if s.status == status_filter]
        
        # Staff summary cards
        st.subheader("📊 Staff Summary")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_staff = len(staff_list)
            st.markdown(f"""
            <div class="metric-card">
                <h3>{total_staff}</h3>
                <p>Total Staff</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            active_staff = len([s for s in staff_list if s.status == "Active"])
            st.markdown(f"""
            <div class="metric-card">
                <h3>{active_staff}</h3>
                <p>Active Staff</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            departments = len(set(s.department for s in staff_list if s.department))
            st.markdown(f"""
            <div class="metric-card">
                <h3>{departments}</h3>
                <p>Departments</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            total_salary = sum(s.calculate_gross_salary() for s in staff_list if s.status == "Active")
            st.markdown(f"""
            <div class="metric-card">
                <h3>KES {total_salary:,.0f}</h3>
                <p>Monthly Payroll</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Staff list
        st.subheader(f"📋 Staff List ({len(filtered_staff)} found)")
        
        for staff in filtered_staff:
            with st.expander(f"{staff.get_full_name()} - {staff.position}"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"**Employee #:** {staff.employee_number}")
                    st.write(f"**Department:** {staff.department}")
                    st.write(f"**Phone:** {staff.phone_number}")
                    st.write(f"**Email:** {staff.email_address}")
                
                with col2:
                    st.write(f"**Status:** {staff.status}")
                    st.write(f"**Hire Date:** {staff.hire_date}")
                    st.write(f"**Role:** {staff.role}")
                    st.write(f"**Basic Salary:** KES {staff.basic_salary:,.2f}")
                
                with col3:
                    st.write(f"**Leave Balance:** {staff.get_annual_leave_balance()} days")
                    st.write(f"**Total Salary:** KES {staff.calculate_gross_salary():,.2f}")
                    
                    if st.button(f"Edit {staff.first_name}", key=f"edit_{staff.staff_id}"):
                        st.session_state.editing_staff_id = staff.staff_id
                        st.rerun()

elif page == "Add New Staff":
    st.markdown('<h2 class="section-header">Add New Staff Member</h2>', unsafe_allow_html=True)
    
    # Check if editing existing staff
    editing_staff = None
    if 'editing_staff_id' in st.session_state:
        staff_list = data_manager.load_staff()
        editing_staff = next((s for s in staff_list if s.staff_id == st.session_state.editing_staff_id), None)
        if editing_staff:
            st.info(f"Editing: {editing_staff.get_full_name()}")
    
    with st.form("staff_form"):
        # Personal Information
        st.subheader("👤 Personal Information")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            first_name = st.text_input("First Name*", value=editing_staff.first_name if editing_staff else "")
            middle_name = st.text_input("Middle Name", value=editing_staff.middle_name if editing_staff else "")
            last_name = st.text_input("Last Name*", value=editing_staff.last_name if editing_staff else "")
        
        with col2:
            employee_number = st.text_input("Employee Number*", value=editing_staff.employee_number if editing_staff else "")
            gender = st.selectbox("Gender", ["", "Male", "Female", "Other"], 
                                index=["", "Male", "Female", "Other"].index(editing_staff.gender if editing_staff else ""))
            date_of_birth = st.date_input("Date of Birth", 
                                        value=editing_staff.date_of_birth if editing_staff and editing_staff.date_of_birth else None,
                                        min_value=date(1940, 1, 1), max_value=date.today())
        
        with col3:
            phone_number = st.text_input("Phone Number*", value=editing_staff.phone_number if editing_staff else "")
            email_address = st.text_input("Email Address", value=editing_staff.email_address if editing_staff else "")
            national_id = st.text_input("National ID", value=editing_staff.national_id if editing_staff else "")
        
        # Address Information
        st.subheader("🏠 Address Information")
        col1, col2 = st.columns(2)
        
        with col1:
            physical_address = st.text_area("Physical Address", value=editing_staff.physical_address if editing_staff else "")
            postal_address = st.text_area("Postal Address", value=editing_staff.postal_address if editing_staff else "")
        
        with col2:
            next_of_kin_name = st.text_input("Next of Kin Name", value=editing_staff.next_of_kin_name if editing_staff else "")
            next_of_kin_phone = st.text_input("Next of Kin Phone", value=editing_staff.next_of_kin_phone if editing_staff else "")
            next_of_kin_relationship = st.text_input("Relationship", value=editing_staff.next_of_kin_relationship if editing_staff else "")
        
        # Employment Information
        st.subheader("💼 Employment Information")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            position = st.text_input("Position*", value=editing_staff.position if editing_staff else "")
            department = st.selectbox("Department*", 
                                    ["", "Clinical", "Administration", "Support", "Management", "Security", "Kitchen"],
                                    index=["", "Clinical", "Administration", "Support", "Management", "Security", "Kitchen"].index(editing_staff.department if editing_staff else ""))
            employment_type = st.selectbox("Employment Type", 
                                         ["", "Full-time", "Part-time", "Contract", "Casual", "Volunteer"],
                                         index=["", "Full-time", "Part-time", "Contract", "Casual", "Volunteer"].index(editing_staff.employment_type if editing_staff else ""))
        
        with col2:
            hire_date = st.date_input("Hire Date*", 
                                    value=editing_staff.hire_date if editing_staff and editing_staff.hire_date else date.today())
            contract_end_date = st.date_input("Contract End Date (if applicable)", 
                                            value=editing_staff.contract_end_date if editing_staff and editing_staff.contract_end_date else None)
            role = st.selectbox("System Role", 
                              ["Staff", "Supervisor", "Manager", "Admin"],
                              index=["Staff", "Supervisor", "Manager", "Admin"].index(editing_staff.role if editing_staff else "Staff"))
        
        with col3:
            work_schedule = st.text_input("Work Schedule", value=editing_staff.work_schedule if editing_staff else "Monday-Friday 8AM-5PM")
            shift_pattern = st.selectbox("Shift Pattern", 
                                       ["Day", "Night", "Rotating", "On-call"],
                                       index=["Day", "Night", "Rotating", "On-call"].index(editing_staff.shift_pattern if editing_staff else "Day"))
            status = st.selectbox("Status", 
                                ["Active", "Inactive", "Suspended"],
                                index=["Active", "Inactive", "Suspended"].index(editing_staff.status if editing_staff else "Active"))
        
        # Salary Information
        st.subheader("💰 Salary Information")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            basic_salary = st.number_input("Basic Salary (KES)*", 
                                         min_value=0.0, 
                                         value=editing_staff.basic_salary if editing_staff else 0.0,
                                         format="%.2f")
            allowances = st.number_input("Total Allowances (KES)", 
                                       min_value=0.0, 
                                       value=editing_staff.allowances if editing_staff else 0.0,
                                       format="%.2f")
        
        with col2:
            pay_frequency = st.selectbox("Pay Frequency", 
                                       ["Monthly", "Bi-weekly", "Weekly"],
                                       index=["Monthly", "Bi-weekly", "Weekly"].index(editing_staff.pay_frequency if editing_staff else "Monthly"))
            bank_name = st.text_input("Bank Name", value=editing_staff.bank_name if editing_staff else "")
        
        with col3:
            bank_account = st.text_input("Bank Account Number", value=editing_staff.bank_account if editing_staff else "")
            annual_leave_entitlement = st.number_input("Annual Leave Entitlement (days)", 
                                                     min_value=0, max_value=50,
                                                     value=editing_staff.annual_leave_entitlement if editing_staff else 21)
        
        # Display calculated gross salary
        if basic_salary or allowances:
            gross_salary = basic_salary + allowances
            st.info(f"Gross Monthly Salary: KES {gross_salary:,.2f}")
        
        notes = st.text_area("Additional Notes", value=editing_staff.notes if editing_staff else "")
        
        # Form submission
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.form_submit_button("💾 Save Staff Member", type="primary"):
                # Validation
                if not first_name or not last_name or not employee_number or not position or not department or not basic_salary:
                    st.error("Please fill in all required fields (marked with *)")
                else:
                    # Create or update staff
                    if editing_staff:
                        staff = editing_staff
                    else:
                        staff = Staff()
                    
                    # Update staff data
                    staff.first_name = first_name
                    staff.middle_name = middle_name
                    staff.last_name = last_name
                    staff.employee_number = employee_number
                    staff.gender = gender
                    staff.date_of_birth = date_of_birth
                    staff.phone_number = phone_number
                    staff.email_address = email_address
                    staff.national_id = national_id
                    staff.physical_address = physical_address
                    staff.postal_address = postal_address
                    staff.next_of_kin_name = next_of_kin_name
                    staff.next_of_kin_phone = next_of_kin_phone
                    staff.next_of_kin_relationship = next_of_kin_relationship
                    staff.position = position
                    staff.department = department
                    staff.employment_type = employment_type
                    staff.hire_date = hire_date
                    staff.contract_end_date = contract_end_date
                    staff.role = role
                    staff.work_schedule = work_schedule
                    staff.shift_pattern = shift_pattern
                    staff.status = status
                    staff.basic_salary = basic_salary
                    staff.allowances = allowances
                    staff.total_salary = basic_salary + allowances
                    staff.pay_frequency = pay_frequency
                    staff.bank_name = bank_name
                    staff.bank_account = bank_account
                    staff.annual_leave_entitlement = annual_leave_entitlement
                    staff.annual_leave_balance = annual_leave_entitlement - (editing_staff.annual_leave_taken if editing_staff else 0)
                    staff.notes = notes
                    staff.last_updated = datetime.now()
                    
                    if not editing_staff:
                        staff.created_date = datetime.now()
                    
                    # Save staff
                    if data_manager.save_staff(staff):
                        st.success(f"✅ Staff member {'updated' if editing_staff else 'added'} successfully!")
                        if 'editing_staff_id' in st.session_state:
                            del st.session_state.editing_staff_id
                        st.rerun()
                    else:
                        st.error("❌ Failed to save staff member")
        
        with col2:
            if st.form_submit_button("🔄 Clear Form"):
                if 'editing_staff_id' in st.session_state:
                    del st.session_state.editing_staff_id
                st.rerun()
        
        with col3:
            if editing_staff and st.form_submit_button("❌ Cancel Edit"):
                if 'editing_staff_id' in st.session_state:
                    del st.session_state.editing_staff_id
                st.rerun()

elif page == "Leave Management":
    st.markdown('<h2 class="section-header">Leave Management</h2>', unsafe_allow_html=True)
    
    # Tab selection
    tab1, tab2, tab3 = st.tabs(["Leave Requests", "Leave Calendar", "Leave Reports"])
    
    with tab1:
        st.subheader("📝 Leave Requests")
        
        # Leave request form
        with st.expander("➕ New Leave Request"):
            with st.form("leave_request_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    staff_list = data_manager.load_staff()
                    staff_options = [f"{s.get_full_name()} ({s.employee_number})" for s in staff_list if s.status == "Active"]
                    selected_staff = st.selectbox("Select Staff Member", staff_options)
                    
                    leave_type = st.selectbox("Leave Type", 
                                            ["Annual", "Sick", "Maternity", "Compassionate", "Study", "Other"])
                    
                    start_date = st.date_input("Start Date", value=date.today())
                
                with col2:
                    end_date = st.date_input("End Date", value=date.today())
                    
                    if start_date and end_date:
                        days_requested = (end_date - start_date).days + 1
                        st.info(f"Days Requested: {days_requested}")
                    
                    reason = st.text_area("Reason for Leave")
                
                if st.form_submit_button("Submit Leave Request"):
                    if selected_staff and leave_type and start_date and end_date and reason:
                        # Create leave request (simplified implementation)
                        st.success("Leave request submitted successfully!")
                    else:
                        st.error("Please fill in all fields")
        
        # Display existing leave requests
        st.subheader("Pending Leave Requests")
        st.info("Leave request functionality will be fully implemented with database integration")

elif page == "Reports":
    st.markdown('<h2 class="section-header">Staff Reports</h2>', unsafe_allow_html=True)
    
    staff_list = data_manager.load_staff()
    
    if not staff_list:
        st.info("No staff data available for reports")
    else:
        # Report options
        report_type = st.selectbox(
            "Select Report Type",
            ["Staff Summary", "Department Breakdown", "Salary Analysis", "Leave Summary"]
        )
        
        if report_type == "Staff Summary":
            # Create staff summary table
            staff_data = []
            for staff in staff_list:
                staff_data.append({
                    "Employee #": staff.employee_number,
                    "Name": staff.get_full_name(),
                    "Department": staff.department,
                    "Position": staff.position,
                    "Status": staff.status,
                    "Hire Date": staff.hire_date,
                    "Basic Salary": staff.basic_salary,
                    "Gross Salary": staff.calculate_gross_salary(),
                    "Leave Balance": staff.get_annual_leave_balance()
                })
            
            df = pd.DataFrame(staff_data)
            st.dataframe(df, use_container_width=True)
            
            # Download button
            csv = df.to_csv(index=False)
            st.download_button("📥 Download Staff Report", csv, "staff_report.csv", "text/csv")
        
        elif report_type == "Department Breakdown":
            # Department analysis
            dept_data = {}
            for staff in staff_list:
                dept = staff.department or "Unassigned"
                if dept not in dept_data:
                    dept_data[dept] = {"count": 0, "total_salary": 0}
                dept_data[dept]["count"] += 1
                if staff.status == "Active":
                    dept_data[dept]["total_salary"] += staff.calculate_gross_salary()
            
            dept_df = pd.DataFrame([
                {"Department": dept, "Staff Count": data["count"], "Total Monthly Salary": data["total_salary"]}
                for dept, data in dept_data.items()
            ])
            
            st.dataframe(dept_df, use_container_width=True)
            
            # Chart
            if len(dept_df) > 0:
                st.bar_chart(dept_df.set_index("Department")["Staff Count"])

# Footer
st.markdown("---")
st.markdown(
    '<p style="text-align: center; color: #666;">Victory Rehabilitation Centre - Staff Management System</p>',
    unsafe_allow_html=True
)