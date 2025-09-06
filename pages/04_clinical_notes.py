import streamlit as st
from datetime import datetime, date, time
from models.patient import Patient, PatientSession
from models.clinical import SOAPNote, IndividualTreatmentPlan, TreatmentGoal, ProgressNote, DischargeNote
from services.data_manager import DataManager
from utils.helpers import format_date

# Initialize data manager
data_manager = DataManager()

st.title("📋 Clinical Notes & Documentation")
st.markdown("**Clinical Documentation and Treatment Planning**")
st.markdown("---")

# Patient selection
patients = data_manager.get_all_patients()
if not patients:
    st.error("No patients found. Please add patients first.")
    if st.button("➕ Add New Patient"):
        st.switch_page("pages/02_admission_form.py")
    st.stop()

# Check if we should view clinical notes for specific patient
selected_client_number = None
if 'view_clinical_for' in st.session_state:
    selected_client_number = st.session_state['view_clinical_for']
    del st.session_state['view_clinical_for']

# Patient selection
patient_options = [""] + [f"{p.client_name} ({p.client_number})" for p in patients]
default_index = 0

if selected_client_number:
    for i, option in enumerate(patient_options):
        if selected_client_number in option:
            default_index = i
            break

selected_patient_display = st.selectbox(
    "Select Patient",
    options=patient_options,
    index=default_index,
    key="selected_patient_for_clinical"
)

if not selected_patient_display:
    st.info("Please select a patient to view or create clinical documentation.")
    st.stop()

# Get selected patient
client_number = selected_patient_display.split('(')[1].split(')')[0]
patient = data_manager.get_patient(client_number)

if not patient:
    st.error("Patient not found.")
    st.stop()

st.success(f"Selected Patient: {patient.client_name} ({patient.client_number})")

# Main tabs for different types of clinical documentation
main_tabs = st.tabs([
    "📝 SOAP Notes", 
    "📋 Treatment Plans", 
    "📊 Progress Notes", 
    "🏃‍♂️ Session Tracking",
    "🚪 Discharge Planning"
])

with main_tabs[0]:
    st.subheader("SOAP Notes")
    st.write("**Subjective, Objective, Assessment, Plan**")
    
    # Tabs for viewing and creating SOAP notes
    soap_tabs = st.tabs(["📖 View SOAP Notes", "✏️ Create/Edit SOAP Note"])
    
    with soap_tabs[0]:
        # Get existing SOAP notes
        soap_notes = data_manager.get_patient_soap_notes(client_number)
        
        if soap_notes:
            for note in soap_notes:
                with st.expander(f"SOAP Note {note.note_id} - {format_date(note.session_date)}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Note ID:** {note.note_id}")
                        st.write(f"**Session Date:** {format_date(note.session_date)}")
                        st.write(f"**Clinician:** {note.clinician_name}")
                        st.write(f"**Duration:** {note.session_duration_minutes} minutes")
                    
                    with col2:
                        st.write(f"**Next Appointment:** {format_date(note.next_appointment) if note.next_appointment else 'Not scheduled'}")
                    
                    st.markdown("**Subjective:**")
                    st.write(note.subjective or "No subjective data recorded")
                    
                    st.markdown("**Objective:**")
                    st.write(note.objective or "No objective data recorded")
                    
                    st.markdown("**Assessment:**")
                    st.write(note.assessment or "No assessment recorded")
                    
                    st.markdown("**Plan:**")
                    st.write(note.plan or "No plan recorded")
                    
                    if st.button(f"Edit SOAP Note {note.note_id}", key=f"edit_soap_{note.note_id}"):
                        st.session_state['editing_soap_note'] = note.note_id
                        st.rerun()
        else:
            st.info("No SOAP notes found for this patient.")
    
    with soap_tabs[1]:
        # Check if editing existing SOAP note
        editing_soap_note = None
        if 'editing_soap_note' in st.session_state:
            soap_notes = data_manager.get_patient_soap_notes(client_number)
            editing_soap_note = next((note for note in soap_notes if note.note_id == st.session_state['editing_soap_note']), None)
            if editing_soap_note:
                st.info(f"Editing SOAP Note: {editing_soap_note.note_id}")
            else:
                del st.session_state['editing_soap_note']
        
        # SOAP Note form
        if editing_soap_note:
            soap_note = editing_soap_note
        else:
            soap_note = SOAPNote(client_number=client_number)
        
        col1, col2 = st.columns(2)
        
        with col1:
            session_date = st.date_input(
                "Session Date",
                value=soap_note.session_date.date(),
                key="soap_session_date"
            )
            
            clinician_name = st.text_input(
                "Clinician Name",
                value=soap_note.clinician_name,
                key="soap_clinician_name"
            )
        
        with col2:
            session_duration_minutes = st.number_input(
                "Session Duration (minutes)",
                min_value=0,
                value=soap_note.session_duration_minutes,
                key="soap_duration"
            )
            
            next_appointment = st.date_input(
                "Next Appointment",
                value=soap_note.next_appointment.date() if soap_note.next_appointment else None,
                key="soap_next_appointment"
            )
        
        # SOAP components
        subjective = st.text_area(
            "Subjective (Patient's subjective report)",
            value=soap_note.subjective,
            height=100,
            key="soap_subjective",
            help="What the patient reports, their symptoms, concerns, and experiences"
        )
        
        objective = st.text_area(
            "Objective (Objective observations)",
            value=soap_note.objective,
            height=100,
            key="soap_objective",
            help="Observable, measurable data - vital signs, behavior, test results"
        )
        
        assessment = st.text_area(
            "Assessment (Clinical assessment)",
            value=soap_note.assessment,
            height=100,
            key="soap_assessment",
            help="Clinical judgment, diagnosis, progress evaluation"
        )
        
        plan = st.text_area(
            "Plan (Treatment plan)",
            value=soap_note.plan,
            height=100,
            key="soap_plan",
            help="Treatment interventions, medications, follow-up plans"
        )
        
        if st.button("💾 Save SOAP Note", type="primary"):
            # Update SOAP note with form data
            soap_note.session_date = datetime.combine(session_date, datetime.min.time())
            soap_note.clinician_name = clinician_name
            soap_note.session_duration_minutes = session_duration_minutes
            if next_appointment:
                soap_note.next_appointment = datetime.combine(next_appointment, datetime.min.time())
            soap_note.subjective = subjective
            soap_note.objective = objective
            soap_note.assessment = assessment
            soap_note.plan = plan
            
            if data_manager.save_soap_note(soap_note):
                st.success(f"SOAP note saved successfully! ID: {soap_note.note_id}")
                if 'editing_soap_note' in st.session_state:
                    del st.session_state['editing_soap_note']
                st.rerun()
            else:
                st.error("Failed to save SOAP note. Please try again.")

with main_tabs[1]:
    st.subheader("Individual Treatment Plans")
    
    # Tabs for viewing and creating treatment plans
    itp_tabs = st.tabs(["📖 View Treatment Plans", "✏️ Create/Edit Treatment Plan"])
    
    with itp_tabs[0]:
        # Get existing treatment plans
        treatment_plans = data_manager.get_patient_treatment_plans(client_number)
        
        if treatment_plans:
            for plan in treatment_plans:
                with st.expander(f"Treatment Plan {plan.plan_id} - {format_date(plan.created_date)} - {plan.status}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Plan ID:** {plan.plan_id}")
                        st.write(f"**Created:** {format_date(plan.created_date)}")
                        st.write(f"**Effective Date:** {format_date(plan.effective_date)}")
                        st.write(f"**Review Date:** {format_date(plan.review_date) if plan.review_date else 'Not set'}")
                        st.write(f"**Status:** {plan.status}")
                    
                    with col2:
                        st.write(f"**Clinician:** {plan.clinician_name}")
                        st.write(f"**Supervisor:** {plan.supervisor_name}")
                        st.write(f"**Supervisor Approval:** {'Yes' if plan.supervisor_approval else 'No'}")
                    
                    if plan.primary_diagnosis:
                        st.write(f"**Primary Diagnosis:** {plan.primary_diagnosis}")
                    if plan.secondary_diagnosis:
                        st.write(f"**Secondary Diagnosis:** {plan.secondary_diagnosis}")
                    
                    if plan.presenting_problems:
                        st.write("**Presenting Problems:**")
                        for problem in plan.presenting_problems:
                            st.write(f"• {problem}")
                    
                    if plan.short_term_goals:
                        st.write("**Short-term Goals:**")
                        for goal in plan.short_term_goals:
                            st.write(f"• {goal.goal_text} (Status: {goal.status})")
                    
                    if plan.long_term_goals:
                        st.write("**Long-term Goals:**")
                        for goal in plan.long_term_goals:
                            st.write(f"• {goal.goal_text} (Status: {goal.status})")
                    
                    if st.button(f"Edit Treatment Plan {plan.plan_id}", key=f"edit_itp_{plan.plan_id}"):
                        st.session_state['editing_treatment_plan'] = plan.plan_id
                        st.rerun()
        else:
            st.info("No treatment plans found for this patient.")
    
    with itp_tabs[1]:
        # Check if editing existing treatment plan
        editing_treatment_plan = None
        if 'editing_treatment_plan' in st.session_state:
            treatment_plans = data_manager.get_patient_treatment_plans(client_number)
            editing_treatment_plan = next((plan for plan in treatment_plans if plan.plan_id == st.session_state['editing_treatment_plan']), None)
            if editing_treatment_plan:
                st.info(f"Editing Treatment Plan: {editing_treatment_plan.plan_id}")
            else:
                del st.session_state['editing_treatment_plan']
        
        # Treatment Plan form
        if editing_treatment_plan:
            treatment_plan = editing_treatment_plan
        else:
            treatment_plan = IndividualTreatmentPlan(client_number=client_number)
        
        col1, col2 = st.columns(2)
        
        with col1:
            effective_date = st.date_input(
                "Effective Date",
                value=treatment_plan.effective_date.date(),
                key="itp_effective_date"
            )
            
            review_date = st.date_input(
                "Review Date",
                value=treatment_plan.review_date.date() if treatment_plan.review_date else None,
                key="itp_review_date"
            )
            
            clinician_name = st.text_input(
                "Clinician Name",
                value=treatment_plan.clinician_name,
                key="itp_clinician_name"
            )
        
        with col2:
            status_options = ["Active", "Completed", "Modified", "Discontinued"]
            status = st.selectbox(
                "Plan Status",
                options=status_options,
                index=status_options.index(treatment_plan.status) if treatment_plan.status in status_options else 0,
                key="itp_status"
            )
            
            supervisor_name = st.text_input(
                "Supervisor Name",
                value=treatment_plan.supervisor_name,
                key="itp_supervisor_name"
            )
            
            supervisor_approval = st.checkbox(
                "Supervisor Approval",
                value=treatment_plan.supervisor_approval,
                key="itp_supervisor_approval"
            )
        
        # Diagnosis
        primary_diagnosis = st.text_input(
            "Primary Diagnosis",
            value=treatment_plan.primary_diagnosis,
            key="itp_primary_diagnosis"
        )
        
        secondary_diagnosis = st.text_input(
            "Secondary Diagnosis",
            value=treatment_plan.secondary_diagnosis,
            key="itp_secondary_diagnosis"
        )
        
        # Presenting problems
        st.write("**Presenting Problems**")
        presenting_problems_text = st.text_area(
            "Enter presenting problems (one per line)",
            value="\n".join(treatment_plan.presenting_problems),
            key="itp_presenting_problems"
        )
        
        # Treatment modalities
        st.subheader("Treatment Modalities")
        
        col1, col2 = st.columns(2)
        
        with col1:
            individual_therapy_frequency = st.text_input(
                "Individual Therapy Frequency",
                value=treatment_plan.individual_therapy_frequency,
                key="itp_individual_frequency"
            )
            
            family_therapy_needed = st.checkbox(
                "Family Therapy Needed",
                value=treatment_plan.family_therapy_needed,
                key="itp_family_therapy"
            )
        
        with col2:
            group_therapy_frequency = st.text_input(
                "Group Therapy Frequency",
                value=treatment_plan.group_therapy_frequency,
                key="itp_group_frequency"
            )
            
            medical_management_needed = st.checkbox(
                "Medical Management Needed",
                value=treatment_plan.medical_management_needed,
                key="itp_medical_management"
            )
        
        other_interventions_text = st.text_area(
            "Other Interventions (one per line)",
            value="\n".join(treatment_plan.other_interventions),
            key="itp_other_interventions"
        )
        
        # Goals management
        st.subheader("Treatment Goals")
        
        goal_tabs = st.tabs(["Short-term Goals", "Long-term Goals"])
        
        with goal_tabs[0]:
            st.write("**Short-term Goals**")
            
            # Display existing short-term goals
            if treatment_plan.short_term_goals:
                for i, goal in enumerate(treatment_plan.short_term_goals):
                    with st.expander(f"Goal {i+1}: {goal.goal_text[:50]}..."):
                        st.write(f"**Goal:** {goal.goal_text}")
                        st.write(f"**Status:** {goal.status}")
                        st.write(f"**Target Date:** {format_date(goal.target_date) if goal.target_date else 'Not set'}")
                        if goal.progress_notes:
                            st.write("**Progress Notes:**")
                            for note in goal.progress_notes:
                                st.write(f"• {note}")
            
            # Add new short-term goal
            new_st_goal = st.text_area(
                "Add New Short-term Goal",
                key="new_short_term_goal"
            )
            
            if st.button("Add Short-term Goal") and new_st_goal:
                new_goal = TreatmentGoal(goal_text=new_st_goal)
                treatment_plan.short_term_goals.append(new_goal)
                st.success("Short-term goal added!")
                st.rerun()
        
        with goal_tabs[1]:
            st.write("**Long-term Goals**")
            
            # Display existing long-term goals
            if treatment_plan.long_term_goals:
                for i, goal in enumerate(treatment_plan.long_term_goals):
                    with st.expander(f"Goal {i+1}: {goal.goal_text[:50]}..."):
                        st.write(f"**Goal:** {goal.goal_text}")
                        st.write(f"**Status:** {goal.status}")
                        st.write(f"**Target Date:** {format_date(goal.target_date) if goal.target_date else 'Not set'}")
                        if goal.progress_notes:
                            st.write("**Progress Notes:**")
                            for note in goal.progress_notes:
                                st.write(f"• {note}")
            
            # Add new long-term goal
            new_lt_goal = st.text_area(
                "Add New Long-term Goal",
                key="new_long_term_goal"
            )
            
            if st.button("Add Long-term Goal") and new_lt_goal:
                new_goal = TreatmentGoal(goal_text=new_lt_goal)
                treatment_plan.long_term_goals.append(new_goal)
                st.success("Long-term goal added!")
                st.rerun()
        
        if st.button("💾 Save Treatment Plan", type="primary"):
            # Update treatment plan with form data
            treatment_plan.effective_date = datetime.combine(effective_date, datetime.min.time())
            if review_date:
                treatment_plan.review_date = datetime.combine(review_date, datetime.min.time())
            treatment_plan.clinician_name = clinician_name
            treatment_plan.status = status
            treatment_plan.supervisor_name = supervisor_name
            treatment_plan.supervisor_approval = supervisor_approval
            treatment_plan.primary_diagnosis = primary_diagnosis
            treatment_plan.secondary_diagnosis = secondary_diagnosis
            treatment_plan.presenting_problems = [p.strip() for p in presenting_problems_text.split('\n') if p.strip()]
            treatment_plan.individual_therapy_frequency = individual_therapy_frequency
            treatment_plan.group_therapy_frequency = group_therapy_frequency
            treatment_plan.family_therapy_needed = family_therapy_needed
            treatment_plan.medical_management_needed = medical_management_needed
            treatment_plan.other_interventions = [i.strip() for i in other_interventions_text.split('\n') if i.strip()]
            
            if data_manager.save_treatment_plan(treatment_plan):
                st.success(f"Treatment plan saved successfully! ID: {treatment_plan.plan_id}")
                if 'editing_treatment_plan' in st.session_state:
                    del st.session_state['editing_treatment_plan']
                st.rerun()
            else:
                st.error("Failed to save treatment plan. Please try again.")

with main_tabs[2]:
    st.subheader("Progress Notes")
    st.info("Progress notes functionality will be implemented in future versions.")

with main_tabs[3]:
    st.subheader("Session Tracking")
    
    # Tabs for viewing and creating sessions
    session_tabs = st.tabs(["📖 View Sessions", "✏️ Create/Edit Session"])
    
    with session_tabs[0]:
        # Get existing sessions
        sessions = data_manager.get_patient_sessions(client_number)
        
        if sessions:
            for session in sessions:
                with st.expander(f"Session {session.session_id} - {format_date(session.session_date)} - {session.session_type}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Session ID:** {session.session_id}")
                        st.write(f"**Date:** {format_date(session.session_date)}")
                        st.write(f"**Type:** {session.session_type}")
                        st.write(f"**Duration:** {session.duration_minutes} minutes")
                    
                    with col2:
                        st.write(f"**Therapist:** {session.therapist_name}")
                        st.write(f"**Next Appointment:** {format_date(session.next_appointment) if session.next_appointment else 'Not scheduled'}")
                    
                    if session.notes:
                        st.write("**Session Notes:**")
                        st.write(session.notes)
                    
                    if st.button(f"Edit Session {session.session_id}", key=f"edit_session_{session.session_id}"):
                        st.session_state['editing_session'] = session.session_id
                        st.rerun()
        else:
            st.info("No sessions found for this patient.")
    
    with session_tabs[1]:
        # Check if editing existing session
        editing_session = None
        if 'editing_session' in st.session_state:
            sessions = data_manager.get_patient_sessions(client_number)
            editing_session = next((session for session in sessions if session.session_id == st.session_state['editing_session']), None)
            if editing_session:
                st.info(f"Editing Session: {editing_session.session_id}")
            else:
                del st.session_state['editing_session']
        
        # Session form
        if editing_session:
            session = editing_session
        else:
            session = PatientSession(client_number=client_number)
        
        col1, col2 = st.columns(2)
        
        with col1:
            session_date = st.date_input(
                "Session Date",
                value=session.session_date.date(),
                key="session_date"
            )
            
            session_type_options = ["Individual Therapy", "Group Therapy", "Medical Check", "Assessment", "Family Therapy", "Other"]
            session_type = st.selectbox(
                "Session Type",
                options=session_type_options,
                index=session_type_options.index(session.session_type) if session.session_type in session_type_options else 0,
                key="session_type"
            )
            
            therapist_name = st.text_input(
                "Therapist/Clinician Name",
                value=session.therapist_name,
                key="session_therapist"
            )
        
        with col2:
            duration_minutes = st.number_input(
                "Duration (minutes)",
                min_value=0,
                value=session.duration_minutes,
                key="session_duration"
            )
            
            next_appointment = st.date_input(
                "Next Appointment",
                value=session.next_appointment.date() if session.next_appointment else None,
                key="session_next_appointment"
            )
        
        session_notes = st.text_area(
            "Session Notes",
            value=session.notes,
            height=150,
            key="session_notes"
        )
        
        if st.button("💾 Save Session", type="primary"):
            # Update session with form data
            session.session_date = datetime.combine(session_date, datetime.min.time())
            session.session_type = session_type
            session.therapist_name = therapist_name
            session.duration_minutes = duration_minutes
            if next_appointment:
                session.next_appointment = datetime.combine(next_appointment, datetime.min.time())
            session.notes = session_notes
            
            if data_manager.save_session(session):
                st.success(f"Session saved successfully! ID: {session.session_id}")
                if 'editing_session' in st.session_state:
                    del st.session_state['editing_session']
                st.rerun()
            else:
                st.error("Failed to save session. Please try again.")

with main_tabs[4]:
    st.subheader("Discharge Planning")
    st.info("Discharge planning functionality will be implemented in future versions.")

# Navigation buttons
st.markdown("---")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("👥 Back to Patients"):
        st.switch_page("pages/01_patient_management.py")

with col2:
    if st.button("🔬 ASI Assessment"):
        st.session_state['view_assessments_for'] = client_number
        st.switch_page("pages/03_asi_assessment.py")

with col3:
    if st.button("📊 Generate Reports"):
        st.switch_page("pages/05_reports.py")
