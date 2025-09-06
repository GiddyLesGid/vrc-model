import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import json
from services.data_manager import DataManager
from services.report_generator import ReportGenerator
from utils.helpers import format_date

# Initialize data manager and report generator
data_manager = DataManager()
report_generator = ReportGenerator(data_manager)

st.title("📊 Reports & Analytics")
st.markdown("**Generate comprehensive reports and analytics**")
st.markdown("---")

# Report type selection
report_tabs = st.tabs([
    "📈 Dashboard Reports", 
    "👥 Patient Reports", 
    "📋 Clinical Reports",
    "💾 Data Export"
])

with report_tabs[0]:
    st.subheader("System Dashboard Reports")
    
    # Quick statistics
    stats = data_manager.get_statistics()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Patients", 
            stats['total_patients'],
            help="Total number of patients in the system"
        )
    
    with col2:
        st.metric(
            "Active Patients", 
            stats['active_patients'],
            help="Patients currently in treatment"
        )
    
    with col3:
        st.metric(
            "Completed Assessments", 
            stats['completed_assessments'],
            help="ASI assessments marked as complete"
        )
    
    with col4:
        st.metric(
            "Monthly Admissions", 
            stats['monthly_admissions'],
            help="New admissions this month"
        )
    
    st.markdown("---")
    
    # Report generation buttons
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📊 Generate Patient Summary Report", use_container_width=True):
            with st.spinner("Generating patient summary report..."):
                report_data = report_generator.generate_patient_summary_report()
                
                st.success("Patient summary report generated!")
                
                # Display report
                st.subheader("Patient Summary Report")
                st.write(f"**Generated:** {format_date(datetime.fromisoformat(report_data['report_date']))}")
                
                # Basic statistics
                st.write("### Basic Statistics")
                basic_stats = report_data['basic_statistics']
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(f"**Total Patients:** {basic_stats['total_patients']}")
                    st.write(f"**Active Patients:** {basic_stats['active_patients']}")
                
                with col2:
                    st.write(f"**Discharged Patients:** {basic_stats['discharged_patients']}")
                    st.write(f"**Male Patients:** {basic_stats['male_patients']}")
                
                with col3:
                    st.write(f"**Female Patients:** {basic_stats['female_patients']}")
                
                # Age distribution
                if report_data['age_distribution']:
                    st.write("### Age Distribution")
                    age_df = pd.DataFrame(list(report_data['age_distribution'].items()), 
                                        columns=['Age Group', 'Count'])
                    st.bar_chart(age_df.set_index('Age Group'))
                
                # Substance abuse patterns
                if report_data['substance_abuse_patterns']:
                    st.write("### Primary Substance Abuse Patterns")
                    substance_df = pd.DataFrame(list(report_data['substance_abuse_patterns'].items()), 
                                              columns=['Substance', 'Count'])
                    st.bar_chart(substance_df.set_index('Substance'))
                
                # Education levels
                if report_data['education_levels']:
                    st.write("### Education Levels")
                    education_df = pd.DataFrame(list(report_data['education_levels'].items()), 
                                              columns=['Education Level', 'Count'])
                    st.bar_chart(education_df.set_index('Education Level'))
                
                # Download option
                st.download_button(
                    label="📥 Download Report (JSON)",
                    data=json.dumps(report_data, indent=2),
                    file_name=f"patient_summary_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
    
    with col2:
        if st.button("📈 Generate Admission Trends Report", use_container_width=True):
            months = st.number_input("Number of months to analyze", min_value=1, max_value=24, value=12)
            
            with st.spinner("Generating admission trends report..."):
                report_data = report_generator.generate_admission_trends_report(months)
                
                st.success("Admission trends report generated!")
                
                # Display report
                st.subheader("Admission Trends Report")
                st.write(f"**Generated:** {format_date(datetime.fromisoformat(report_data['report_date']))}")
                st.write(f"**Period:** {report_data['period_months']} months")
                
                # Monthly trends chart
                monthly_data = report_data['monthly_data']
                if monthly_data:
                    chart_data = []
                    for month, data in monthly_data.items():
                        chart_data.append({
                            'Month': month,
                            'Total Admissions': data['admissions'],
                            'Male Admissions': data['male_admissions'],
                            'Female Admissions': data['female_admissions']
                        })
                    
                    trends_df = pd.DataFrame(chart_data)
                    st.line_chart(trends_df.set_index('Month'))
                    
                    # Data table
                    st.write("### Monthly Data")
                    st.dataframe(trends_df, use_container_width=True)
                else:
                    st.info("No admission data available for the selected period.")
                
                # Download option
                st.download_button(
                    label="📥 Download Report (JSON)",
                    data=json.dumps(report_data, indent=2),
                    file_name=f"admission_trends_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
    
    # Treatment outcomes report
    if st.button("🎯 Generate Treatment Outcomes Report", use_container_width=True):
        with st.spinner("Generating treatment outcomes report..."):
            report_data = report_generator.generate_treatment_outcomes_report()
            
            st.success("Treatment outcomes report generated!")
            
            # Display report
            st.subheader("Treatment Outcomes Report")
            st.write(f"**Generated:** {format_date(datetime.fromisoformat(report_data['report_date']))}")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("### Treatment Status")
                treatment_status = report_data['treatment_status']
                st.write(f"**Completed Treatment:** {treatment_status['completed_treatment']}")
                st.write(f"**Ongoing Treatment:** {treatment_status['ongoing_treatment']}")
                st.write(f"**Completion Rate:** {treatment_status['completion_rate_percent']:.1f}%")
            
            with col2:
                st.write("### Assessment Completion")
                assessment_completion = report_data['assessment_completion']
                st.write(f"**Total Assessments:** {assessment_completion['total_assessments']}")
                st.write(f"**Completed Assessments:** {assessment_completion['completed_assessments']}")
                st.write(f"**Completion Rate:** {assessment_completion['completion_rate_percent']:.1f}%")
            
            st.write(f"**Average Length of Stay:** {report_data['average_length_of_stay_days']} days")
            
            # Download option
            st.download_button(
                label="📥 Download Report (JSON)",
                data=json.dumps(report_data, indent=2),
                file_name=f"treatment_outcomes_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )

with report_tabs[1]:
    st.subheader("Individual Patient Reports")
    
    # Patient selection
    patients = data_manager.get_all_patients()
    
    if patients:
        patient_options = [""] + [f"{p.client_name} ({p.client_number})" for p in patients]
        selected_patient_display = st.selectbox(
            "Select Patient for Detailed Report",
            options=patient_options,
            key="patient_report_select"
        )
        
        if selected_patient_display:
            client_number = selected_patient_display.split('(')[1].split(')')[0]
            
            if st.button("📋 Generate Patient Detailed Report"):
                with st.spinner("Generating patient detailed report..."):
                    report_data = report_generator.get_patient_detailed_report(client_number)
                    
                    if report_data:
                        st.success("Patient detailed report generated!")
                        
                        # Display report
                        patient_info = report_data['patient_info']
                        
                        st.subheader(f"Detailed Report: {patient_info['client_name']} ({patient_info['client_number']})")
                        st.write(f"**Generated:** {format_date(datetime.fromisoformat(report_data['report_date']))}")
                        
                        # Patient overview
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.write("### Patient Information")
                            st.write(f"**Gender:** {patient_info['gender']}")
                            st.write(f"**Age:** {patient_info['age_in_years']}")
                            st.write(f"**Status:** {patient_info['status']}")
                            st.write(f"**County:** {patient_info['county']}")
                        
                        with col2:
                            st.write("### Treatment Activity")
                            st.write(f"**Assessments:** {report_data['assessments_count']}")
                            st.write(f"**Sessions:** {report_data['sessions_count']}")
                            st.write(f"**SOAP Notes:** {report_data['soap_notes_count']}")
                            st.write(f"**Treatment Plans:** {report_data['treatment_plans_count']}")
                        
                        with col3:
                            st.write("### Dates")
                            if patient_info.get('admission_date'):
                                st.write(f"**Admission:** {format_date(datetime.fromisoformat(patient_info['admission_date']))}")
                            if patient_info.get('date_of_birth'):
                                st.write(f"**Date of Birth:** {format_date(datetime.fromisoformat(patient_info['date_of_birth']))}")
                        
                        # Latest assessment info
                        if report_data['latest_assessment']:
                            st.write("### Latest Assessment")
                            latest_assessment = report_data['latest_assessment']
                            st.write(f"**Assessment ID:** {latest_assessment['assessment_id']}")
                            st.write(f"**Date:** {format_date(datetime.fromisoformat(latest_assessment['assessment_date']))}")
                            st.write(f"**Completion:** {latest_assessment.get('is_complete', False)}")
                        
                        # Latest session info
                        if report_data['latest_session']:
                            st.write("### Latest Session")
                            latest_session = report_data['latest_session']
                            st.write(f"**Session ID:** {latest_session['session_id']}")
                            st.write(f"**Date:** {format_date(datetime.fromisoformat(latest_session['session_date']))}")
                            st.write(f"**Type:** {latest_session['session_type']}")
                            st.write(f"**Therapist:** {latest_session['therapist_name']}")
                        
                        # Download option
                        st.download_button(
                            label="📥 Download Patient Report (JSON)",
                            data=json.dumps(report_data, indent=2),
                            file_name=f"patient_report_{client_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                    else:
                        st.error("Patient not found or unable to generate report.")
    else:
        st.info("No patients found in the system.")

with report_tabs[2]:
    st.subheader("Clinical Reports")
    
    # Assessment completion report
    if st.button("📋 Assessment Completion Report"):
        assessments_data = data_manager._load_json_file(data_manager.assessments_file)
        
        if assessments_data:
            st.subheader("ASI Assessment Completion Report")
            
            # Calculate completion statistics
            total_assessments = len(assessments_data)
            completed_assessments = [a for a in assessments_data if a.get('is_complete', False)]
            in_progress_assessments = [a for a in assessments_data if not a.get('is_complete', False)]
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Assessments", total_assessments)
            
            with col2:
                st.metric("Completed", len(completed_assessments))
            
            with col3:
                st.metric("In Progress", len(in_progress_assessments))
            
            # Assessment details table
            assessment_table_data = []
            for assessment in assessments_data:
                completed_sections = sum(1 for completed in assessment.get('completed_sections', {}).values() if completed)
                total_sections = len(assessment.get('completed_sections', {}))
                completion_percentage = (completed_sections / total_sections * 100) if total_sections > 0 else 0
                
                assessment_table_data.append({
                    'Assessment ID': assessment['assessment_id'],
                    'Client Number': assessment['client_number'],
                    'Date': format_date(datetime.fromisoformat(assessment['assessment_date'])),
                    'Completion %': f"{completion_percentage:.1f}%",
                    'Status': 'Complete' if assessment.get('is_complete', False) else 'In Progress'
                })
            
            assessment_df = pd.DataFrame(assessment_table_data)
            st.dataframe(assessment_df, use_container_width=True, hide_index=True)
            
            # Download CSV
            csv_data = assessment_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Assessment Report (CSV)",
                data=csv_data,
                file_name=f"assessment_completion_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        else:
            st.info("No assessments found in the system.")
    
    # Session frequency report
    if st.button("📅 Session Frequency Report"):
        sessions_data = data_manager._load_json_file(data_manager.sessions_file)
        
        if sessions_data:
            st.subheader("Session Frequency Report")
            
            # Analyze session data
            session_types = {}
            monthly_sessions = {}
            
            for session in sessions_data:
                # Count by session type
                session_type = session.get('session_type', 'Unknown')
                session_types[session_type] = session_types.get(session_type, 0) + 1
                
                # Count by month
                session_date = datetime.fromisoformat(session['session_date'])
                month_key = session_date.strftime('%Y-%m')
                monthly_sessions[month_key] = monthly_sessions.get(month_key, 0) + 1
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("### Sessions by Type")
                if session_types:
                    session_type_df = pd.DataFrame(list(session_types.items()), 
                                                 columns=['Session Type', 'Count'])
                    st.bar_chart(session_type_df.set_index('Session Type'))
            
            with col2:
                st.write("### Sessions by Month")
                if monthly_sessions:
                    monthly_sessions_df = pd.DataFrame(list(monthly_sessions.items()), 
                                                     columns=['Month', 'Count'])
                    st.line_chart(monthly_sessions_df.set_index('Month'))
            
            # Session details table
            session_table_data = []
            for session in sessions_data:
                session_table_data.append({
                    'Session ID': session['session_id'],
                    'Client Number': session['client_number'],
                    'Date': format_date(datetime.fromisoformat(session['session_date'])),
                    'Type': session.get('session_type', 'Unknown'),
                    'Duration (min)': session.get('duration_minutes', 0),
                    'Therapist': session.get('therapist_name', 'Unknown')
                })
            
            session_df = pd.DataFrame(session_table_data)
            st.dataframe(session_df, use_container_width=True, hide_index=True)
            
            # Download CSV
            csv_data = session_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Session Report (CSV)",
                data=csv_data,
                file_name=f"session_frequency_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        else:
            st.info("No sessions found in the system.")

with report_tabs[3]:
    st.subheader("Data Export & Backup")
    
    # Export options
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("### Export Patient Data")
        
        if st.button("📤 Export All Patients (CSV)", use_container_width=True):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = f"data/patients_export_{timestamp}.csv"
            
            if data_manager.export_patients_to_csv(filepath):
                st.success("Patients exported successfully!")
                
                # Provide download
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        csv_data = f.read()
                    
                    st.download_button(
                        label="📥 Download Patients CSV",
                        data=csv_data,
                        file_name=f"patients_export_{timestamp}.csv",
                        mime="text/csv"
                    )
                except FileNotFoundError:
                    st.error("Export file not found.")
            else:
                st.error("Failed to export patients.")
        
        if st.button("📤 Export Assessment Data (JSON)", use_container_width=True):
            assessments_data = data_manager._load_json_file(data_manager.assessments_file)
            
            if assessments_data:
                json_data = json.dumps(assessments_data, indent=2)
                
                st.download_button(
                    label="📥 Download Assessments JSON",
                    data=json_data,
                    file_name=f"assessments_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
                
                st.success("Assessment data ready for download!")
            else:
                st.info("No assessment data to export.")
    
    with col2:
        st.write("### System Backup")
        
        if st.button("💾 Create System Backup", use_container_width=True):
            backup_dir = f"backups/backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            if data_manager.backup_data(backup_dir):
                st.success(f"System backup created successfully!")
                st.info(f"Backup location: {backup_dir}")
            else:
                st.error("Failed to create system backup.")
        
        st.write("### Recent Activities")
        recent_activities = data_manager.get_recent_activities(10)
        
        if recent_activities:
            for activity in recent_activities[-5:]:  # Show last 5 activities
                st.write(f"📅 {activity['date']} - {activity['activity']}")
        else:
            st.info("No recent activities recorded.")

# Custom report generator
st.markdown("---")
st.subheader("🔧 Custom Report Generator")

with st.expander("Create Custom Report"):
    st.write("**Available Data Sources:**")
    
    col1, col2 = st.columns(2)
    
    with col1:
        include_patients = st.checkbox("Patient Data", value=True)
        include_assessments = st.checkbox("Assessment Data")
        include_sessions = st.checkbox("Session Data")
    
    with col2:
        include_soap_notes = st.checkbox("SOAP Notes")
        include_treatment_plans = st.checkbox("Treatment Plans")
    
    date_range = st.date_input(
        "Date Range (optional)",
        value=[],
        help="Select start and end dates to filter data"
    )
    
    if st.button("🎯 Generate Custom Report"):
        custom_report_data = {
            "report_type": "Custom Report",
            "generated_date": datetime.now().isoformat(),
            "filters": {
                "date_range": [d.isoformat() for d in date_range] if date_range else None,
                "included_data": {
                    "patients": include_patients,
                    "assessments": include_assessments,
                    "sessions": include_sessions,
                    "soap_notes": include_soap_notes,
                    "treatment_plans": include_treatment_plans
                }
            },
            "data": {}
        }
        
        # Include selected data
        if include_patients:
            patients_data = [patient.to_dict() for patient in data_manager.get_all_patients()]
            custom_report_data["data"]["patients"] = patients_data
        
        if include_assessments:
            assessments_data = data_manager._load_json_file(data_manager.assessments_file)
            custom_report_data["data"]["assessments"] = assessments_data
        
        if include_sessions:
            sessions_data = data_manager._load_json_file(data_manager.sessions_file)
            custom_report_data["data"]["sessions"] = sessions_data
        
        if include_soap_notes:
            soap_notes_data = data_manager._load_json_file(data_manager.soap_notes_file)
            custom_report_data["data"]["soap_notes"] = soap_notes_data
        
        if include_treatment_plans:
            treatment_plans_data = data_manager._load_json_file(data_manager.treatment_plans_file)
            custom_report_data["data"]["treatment_plans"] = treatment_plans_data
        
        st.success("Custom report generated!")
        
        # Show summary
        data_counts = {}
        for key, value in custom_report_data["data"].items():
            data_counts[key] = len(value) if isinstance(value, list) else 0
        
        st.write("**Report Summary:**")
        for data_type, count in data_counts.items():
            st.write(f"• {data_type.replace('_', ' ').title()}: {count} records")
        
        # Download custom report
        st.download_button(
            label="📥 Download Custom Report (JSON)",
            data=json.dumps(custom_report_data, indent=2),
            file_name=f"custom_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )

# Navigation
st.markdown("---")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🏠 Dashboard"):
        st.switch_page("app.py")

with col2:
    if st.button("👥 Patient Management"):
        st.switch_page("pages/01_patient_management.py")

with col3:
    if st.button("📝 Admission Form"):
        st.switch_page("pages/02_admission_form.py")
