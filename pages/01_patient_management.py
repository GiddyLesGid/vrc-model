import streamlit as st
import pandas as pd
from datetime import datetime
from services.data_manager import DataManager
from models.patient import Patient
from utils.helpers import format_date, validate_phone_number
import altair as alt

# Initialize data manager
data_manager = DataManager()

st.title("👥 Patient Management")
st.markdown("---")

# Tabs for different views
tab1, tab2, tab3 = st.tabs(["📋 All Patients", "🔍 Search Patients", "📊 Patient Statistics"])

with tab1:
    st.subheader("All Patients")
    
    # Get all patients
    patients = data_manager.get_all_patients()
    
    if patients:
        # Create patient dataframe for display
        patient_data = []
        for patient in patients:
            patient_data.append({
                "Client Number": patient.client_number,
                "Name": patient.client_name,
                "Gender": patient.gender,
                "Age": patient.get_age_from_dob() or patient.age_in_years,
                "Status": patient.status,
                "Admission Date": format_date(patient.admission_date) if patient.admission_date else "Not Set",
                "Contact": patient.client_phone
            })
        
        df = pd.DataFrame(patient_data)
        
        # Filter options
        col1, col2, col3 = st.columns(3)
        with col1:
            status_filter = st.selectbox(
                "Filter by Status",
                options=["All", "Active", "Discharged", "On Leave", "Transferred"]
            )
        
        with col2:
            gender_filter = st.selectbox(
                "Filter by Gender",
                options=["All", "Male", "Female"]
            )
        
        with col3:
            sort_by = st.selectbox(
                "Sort by",
                options=["Name", "Client Number", "Admission Date", "Age"]
            )
        
        # Apply filters
        filtered_df = df.copy()
        if status_filter != "All":
            filtered_df = filtered_df[filtered_df["Status"] == status_filter]
        if gender_filter != "All":
            filtered_df = filtered_df[filtered_df["Gender"] == gender_filter]
        
        # Sort data
        if sort_by == "Name":
            filtered_df = filtered_df.sort_values("Name")
        elif sort_by == "Client Number":
            filtered_df = filtered_df.sort_values("Client Number")
        elif sort_by == "Admission Date":
            filtered_df = filtered_df.sort_values("Admission Date")
        elif sort_by == "Age":
            filtered_df = filtered_df.sort_values("Age", ascending=False)
        
        # Display patients table
        st.dataframe(filtered_df, use_container_width=True, hide_index=True)
        
        # Patient selection for detailed view
        st.markdown("---")
        st.subheader("Patient Details")
        
        selected_client = st.selectbox(
            "Select patient for detailed view",
            options=[""] + [f"{p.client_name} ({p.client_number})" for p in patients],
            key="patient_detail_select"
        )
        
        if selected_client:
            client_number = selected_client.split('(')[1].split(')')[0]
            patient = data_manager.get_patient(client_number)
            
            if patient:
                # Patient information tabs
                detail_tab1, detail_tab2, detail_tab3, detail_tab4 = st.tabs(
                    ["📋 Basic Info", "🏥 Medical History", "📞 Contacts", "⚙️ Actions"]
                )
                
                with detail_tab1:
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Client Number:** {patient.client_number}")
                        st.write(f"**Name:** {patient.client_name}")
                        st.write(f"**Gender:** {patient.gender}")
                        st.write(f"**Age:** {patient.get_age_from_dob() or patient.age_in_years}")
                        st.write(f"**Date of Birth:** {format_date(patient.date_of_birth)}")
                        st.write(f"**Status:** {patient.status}")
                    
                    with col2:
                        st.write(f"**Phone:** {patient.client_phone}")
                        st.write(f"**County:** {patient.county}")
                        st.write(f"**Sub County:** {patient.sub_county}")
                        st.write(f"**Address:** {patient.postal_address}")
                        st.write(f"**Admission Date:** {format_date(patient.admission_date)}")
                        st.write(f"**Education:** {patient.education_level}")
                
                with detail_tab2:
                    st.write(f"**Has Health Issues:** {'Yes' if patient.has_health_issues else 'No'}")
                    if patient.has_health_issues:
                        st.write(f"**Health Issues:** {patient.health_issues_description}")
                        st.write(f"**Duration:** {patient.health_issues_duration}")
                    
                    st.write(f"**Main Drug Problem:** {patient.main_drug_problem.drug_name if hasattr(patient.main_drug_problem, 'drug_name') else 'Not specified'}")
                    st.write(f"**Previous Treatment:** {'Yes' if patient.previous_treatment else 'No'}")
                    if patient.previous_treatment:
                        st.write(f"**Treatment Type:** {patient.previous_treatment_type}")
                
                with detail_tab3:
                    st.write("**Emergency Contacts:**")
                    if patient.emergency_contacts:
                        for i, contact in enumerate(patient.emergency_contacts, 1):
                            st.write(f"{i}. {contact.relationship}: {contact.name} - {contact.phone}")
                    else:
                        st.write("No emergency contacts recorded")
                
                with detail_tab4:
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        if st.button("📝 Edit Patient", use_container_width=True):
                            st.session_state['edit_patient'] = patient.client_number
                            st.switch_page("pages/02_admission_form.py")
                    
                    with col2:
                        if st.button("🔬 View Assessments", use_container_width=True):
                            st.session_state['view_assessments_for'] = patient.client_number
                            st.switch_page("pages/03_asi_assessment.py")
                    
                    with col3:
                        if st.button("📋 Clinical Notes", use_container_width=True):
                            st.session_state['view_clinical_for'] = patient.client_number
                            st.switch_page("pages/04_clinical_notes.py")
                    
                    # Status update
                    st.markdown("---")
                    st.write("**Update Patient Status:**")
                    new_status = st.selectbox(
                        "New Status",
                        options=["Active", "Discharged", "On Leave", "Transferred"],
                        index=["Active", "Discharged", "On Leave", "Transferred"].index(patient.status)
                    )
                    
                    if st.button("Update Status", type="primary"):
                        patient.status = new_status
                        if new_status == "Discharged" and not patient.discharge_date:
                            patient.discharge_date = datetime.now()
                        
                        if data_manager.save_patient(patient):
                            st.success(f"Patient status updated to {new_status}")
                            st.rerun()
                        else:
                            st.error("Failed to update patient status")
    else:
        st.info("No patients found in the system. Use the admission form to add new patients.")
        if st.button("➕ Add New Patient"):
            st.switch_page("pages/02_admission_form.py")

with tab2:
    st.subheader("Search Patients")
    
    search_term = st.text_input("Search by name or client number", key="patient_search")
    
    if search_term:
        search_results = data_manager.search_patients(search_term)
        
        if search_results:
            st.write(f"Found {len(search_results)} patient(s):")
            
            for patient in search_results:
                with st.expander(f"{patient.client_name} ({patient.client_number})"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Gender:** {patient.gender}")
                        st.write(f"**Age:** {patient.get_age_from_dob() or patient.age_in_years}")
                        st.write(f"**Status:** {patient.status}")
                        st.write(f"**Phone:** {patient.client_phone}")
                    
                    with col2:
                        st.write(f"**County:** {patient.county}")
                        st.write(f"**Education:** {patient.education_level}")
                        st.write(f"**Admission Date:** {format_date(patient.admission_date)}")
                        
                        if st.button(f"View Details", key=f"view_{patient.client_number}"):
                            st.session_state['selected_patient'] = patient.client_number
                            st.rerun()
        else:
            st.info("No patients found matching the search term.")

with tab3:
    st.subheader("Patient Statistics")
    
    # Get statistics
    stats = data_manager.get_statistics()
    patients = data_manager.get_all_patients()
    
    # Basic metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Patients", stats['total_patients'])
    
    with col2:
        st.metric("Active Patients", stats['active_patients'])
    
    with col3:
        discharged = stats['total_patients'] - stats['active_patients']
        st.metric("Discharged Patients", discharged)
    
    with col4:
        st.metric("Monthly Admissions", stats['monthly_admissions'])
    
    if patients:
        # Gender distribution
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Gender Distribution")
            gender_counts = {'Male': 0, 'Female': 0, 'Not Specified': 0}
            for patient in patients:
                if patient.gender == 'Male':
                    gender_counts['Male'] += 1
                elif patient.gender == 'Female':
                    gender_counts['Female'] += 1
                else:
                    gender_counts['Not Specified'] += 1
            
            gender_df = pd.DataFrame(list(gender_counts.items()), columns=['Gender', 'Count'])
            st.bar_chart(gender_df.set_index('Gender'))
        
        with col2:
            st.subheader("Status Distribution")
            status_counts = {}
            for patient in patients:
                status = patient.status or 'Unknown'
                status_counts[status] = status_counts.get(status, 0) + 1
            
            status_df = pd.DataFrame(list(status_counts.items()), columns=['Status', 'Count'])
            st.bar_chart(status_df.set_index('Status'))
        
        # Age distribution
        st.subheader("Age Distribution")
        ages = []
        for patient in patients:
            age = patient.get_age_from_dob() or patient.age_in_years
            if age > 0:
                ages.append(age)
        
        if ages:
            age_df = pd.DataFrame({'Age': ages})
            chart = alt.Chart(age_df).mark_bar().encode(
                alt.X("Age", bin=alt.Bin(maxbins=10), title="Age"),
                y=alt.Y("count()", title="Number of Patients")
            ).properties(
                width="container",
                height=300,
                title="Age Distribution"
            )
            st.altair_chart(chart, use_container_width=True)
        
        # Education levels
        st.subheader("Education Levels")
        education_counts = {}
        for patient in patients:
            education = patient.education_level or 'Not Specified'
            education_counts[education] = education_counts.get(education, 0) + 1
        
        education_df = pd.DataFrame(list(education_counts.items()), columns=['Education Level', 'Count'])
        st.bar_chart(education_df.set_index('Education Level'))

# Export functionality
st.markdown("---")
st.subheader("📤 Export Data")

col1, col2 = st.columns(2)

with col1:
    if st.button("Export Patients to CSV", use_container_width=True):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = f"data/patients_export_{timestamp}.csv"
        
        if data_manager.export_patients_to_csv(filepath):
            st.success(f"Patients exported to {filepath}")
            
            # Provide download link
            with open(filepath, 'r', encoding='utf-8') as f:
                csv_data = f.read()
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=f"patients_export_{timestamp}.csv",
                mime="text/csv"
            )
        else:
            st.error("Failed to export patients")

with col2:
    if st.button("Generate Detailed Report", use_container_width=True):
        st.switch_page("pages/05_reports.py")
