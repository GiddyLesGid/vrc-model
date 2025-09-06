import streamlit as st
from datetime import datetime, date, time
from models.patient import Patient
from models.assessment import (
    ASIAssessment,
    GeneralInformation,
    MedicalStatus,
    OccupationalStatus,
    AlcoholDrugStatus,
    LegalStatus,
    FamilySocialRelationships,
    PsychiatricStatus,
    FamilyHistory,
    DrugAlcoholUsage
)
from services.data_manager import DataManager
from utils.helpers import format_date

# Initialize data manager
data_manager = DataManager()

st.title("🔬 ASI Assessment Tool")
st.markdown("**Comprehensive Assessment/Addiction Severity Index Tool**")
st.markdown("**Form No. Tx 1**")
st.markdown("---")

# Patient selection logic (as before)
patients = data_manager.get_all_patients()
if not patients:
    st.error("No patients found. Please add patients first.")
    if st.button("➕ Add New Patient", key="add_new_patient"):
        st.switch_page("pages/02_admission_form.py")
    st.stop()

# Get selected patient info
selected_client_number = None
if 'create_assessment_for' in st.session_state:
    selected_client_number = st.session_state['create_assessment_for']
    del st.session_state['create_assessment_for']
elif 'view_assessments_for' in st.session_state:
    selected_client_number = st.session_state['view_assessments_for']
    del st.session_state['view_assessments_for']

# Patient select box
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
    key="selected_patient_for_assessment"
)

if not selected_patient_display:
    st.info("Please select a patient to begin or view assessments.")
    st.stop()

client_number = selected_patient_display.split('(')[1].split(')')[0]
patient = data_manager.get_patient(client_number)

if not patient:
    st.error("Patient not found.")
    st.stop()

st.success(f"Selected Patient: {patient.client_name} ({patient.client_number})")
existing_assessments = data_manager.get_patient_assessments(client_number)

# Tabs for assessment
tab_create, tab_view = st.tabs(["📝 Create/Edit Assessment", "📊 View Assessments"])

with tab_view:
    st.subheader("Existing Assessments")
    if existing_assessments:
        for assessment in existing_assessments:
            with st.expander(f"Assessment {assessment.assessment_id} - {format_date(assessment.assessment_date)} - {assessment.get_completion_status()}"):
                st.write(f"Assessment ID: {assessment.assessment_id}")
                st.write(f"Date: {format_date(assessment.assessment_date)}")
                st.write(f"Completion: {assessment.get_completion_status()}")
                st.write(f"Progress: {assessment.calculate_completion_percentage():.1f}%")
                if st.button(f"Edit", key=f"edit_{assessment.assessment_id}"):
                    st.session_state['editing_assessment'] = assessment.assessment_id
                    st.rerun()
    else:
        st.info("No assessments found for this patient.")

with tab_create:
    # Load existing assessment if editing
    assessment = None
    if 'editing_assessment' in st.session_state:
        assessment_id = st.session_state['editing_assessment']
        assessment = data_manager.get_assessment(assessment_id)
        if not assessment:
            del st.session_state['editing_assessment']
            assessment = None
    if not assessment:
        assessment = ASIAssessment(client_number=client_number)

    # --- General Information ---
    assessment.general_information = assessment.general_information or GeneralInformation()
    with st.expander("General Information"):
        st.write("Please fill out the general information.")
        c1, c2 = st.columns(2)
        with c1:
            assessment.general_information.admission_number = st.text_input(
                "Admission Number",
                value=assessment.general_information.admission_number or patient.client_number,
                key="gi_admission_number"
            )
            assessment.general_information.date_of_admission = datetime.combine(
                st.date_input("Date of Admission", value=assessment.general_information.date_of_admission.date() if assessment.general_information.date_of_admission else (patient.admission_date.date() if hasattr(patient, 'admission_date') else date.today()), key="gi_date_of_admission"),
                time.min
            )
            assessment.general_information.date_of_birth = datetime.combine(
                st.date_input("Date of Birth", value=assessment.general_information.date_of_birth.date() if assessment.general_information.date_of_birth else (patient.date_of_birth.date() if hasattr(patient, 'date_of_birth') else None), key="gi_date_of_birth"),
                time.min
            )
            assessment.general_information.date_of_interview = datetime.combine(
                st.date_input("Date of Interview", value=assessment.general_information.date_of_interview or date.today(), key="gi_date_of_interview"),
                time.min
            )
        with c2:
            assessment.general_information.time_begun = st.time_input(
                "Time Begun",
                value=assessment.general_information.time_begun or time(9, 0),
                key="gi_time_begun"
            )
            assessment.general_information.time_ended = st.time_input(
                "Time Ended",
                value=assessment.general_information.time_ended or time(10, 0),
                key="gi_time_ended"
            )
            assessment.general_information.interviewer_name = st.text_input(
                "Interviewer Name",
                value=assessment.general_information.interviewer_name,
                key="gi_interviewer_name"
            )

        # Living arrangements
        living_options = ["", "Parents", "Spouse", "Alone", "Sibling/Relative", "Friend", "Others"]
        assessment.general_information.living_with = st.selectbox(
            "Whom are you living with?",
            options=living_options,
            index=living_options.index(assessment.general_information.living_with) if assessment.general_information.living_with in living_options else 0,
            key="gi_living_with"
        )
        if assessment.general_information.living_with == "Others":
            assessment.general_information.living_with_other = st.text_input(
                "Specify",
                value=assessment.general_information.living_with_other,
                key="gi_living_with_other"
            )
        duration_options = ["", "Less than six months", "Six months to one year", "One to two years", "Two years and above"]
        assessment.general_information.living_duration = st.selectbox(
            "Duration",
            options=duration_options,
            index=duration_options.index(assessment.general_information.living_duration) if assessment.general_information.living_duration in duration_options else 0,
            key="gi_living_duration"
        )

        religion_options = ["", "Protestant", "Catholic", "Jewish", "Islamic", "Other", "None"]
        assessment.general_information.religious_preference = st.selectbox(
            "Religious Preference",
            options=religion_options,
            index=religion_options.index(assessment.general_information.religious_preference) if assessment.general_information.religious_preference in religion_options else 0,
            key="gi_religious_preference"
        )
        if assessment.general_information.religious_preference == "Other":
            assessment.general_information.religious_other = st.text_input(
                "Specify Religion",
                value=assessment.general_information.religious_other,
                key="gi_religious_other"
            )

        # Controlled environment
        assessment.general_information.controlled_environment_past_30_days = st.checkbox(
            "In a controlled environment in past 30 days?",
            value=assessment.general_information.controlled_environment_past_30_days,
            key="gi_controlled_environment"
        )
        if assessment.general_information.controlled_environment_past_30_days:
            env_types = ["", "Jail/prison", "Alcohol or drug tx", "Medical tx", "Psychiatric tx", "Other"]
            assessment.general_information.controlled_environment_type = st.selectbox(
                "Type of environment",
                options=env_types,
                index=env_types.index(assessment.general_information.controlled_environment_type) if assessment.general_information.controlled_environment_type in env_types else 0,
                key="gi_controlled_environment_type"
            )
            env_durations = ["", "Zero – Seven days", "Seven days to Fourteen days", "Fourteen days and above"]
            assessment.general_information.controlled_environment_duration = st.selectbox(
                "Duration",
                options=env_durations,
                index=env_durations.index(assessment.general_information.controlled_environment_duration) if assessment.general_information.controlled_environment_duration in env_durations else 0,
                key="gi_controlled_environment_duration"
            )
        assessment.general_information.comments = st.text_area("Additional Comments", value=assessment.general_information.comments, key="gi_comments")

    # --- Medical Status ---
    assessment.medical_status = assessment.medical_status or MedicalStatus()
    with st.expander("Medical Status"):
        col1, col2 = st.columns(2)
        with col1:
            assessment.medical_status.hospitalizations_lifetime = st.number_input(
                "Times hospitalized for medical problems?",
                min_value=0,
                value=assessment.medical_status.hospitalizations_lifetime,
                key="med_hospitalizations_lifetime"
            )
            if assessment.medical_status.hospitalizations_lifetime > 0:
                assessment.medical_status.last_hospitalization_when = st.text_input(
                    "When was last hospitalization?",
                    value=assessment.medical_status.last_hospitalization_when,
                    key="med_last_hospitalization_when"
                )
            assessment.medical_status.chronic_medical_problems = st.checkbox(
                "Chronic medical problems?",
                value=assessment.medical_status.chronic_medical_problems,
                key="med_chronic_problems"
            )
            if assessment.medical_status.chronic_medical_problems:
                assessment.medical_status.chronic_problems_description = st.text_area(
                    "Specify chronic medical problems",
                    value=assessment.medical_status.chronic_problems_description,
                    key="med_chronic_problems_description"
                )
                assessment.medical_status.taking_prescribed_medication = st.checkbox(
                    "Taking prescribed medication?",
                    value=assessment.medical_status.taking_prescribed_medication,
                    key="med_taking_medication"
                )
                if assessment.medical_status.taking_prescribed_medication:
                    assessment.medical_status.prescribed_medications = st.text_area(
                        "List medications",
                        value=assessment.medical_status.prescribed_medications,
                        key="med_prescribed_medications"
                    )
        with col2:
            assessment.medical_status.medical_problems_past_30_days = st.checkbox(
                "Medical problems in past 30 days?",
                value=assessment.medical_status.medical_problems_past_30_days,
                key="med_problems_past_30"
            )
            if assessment.medical_status.medical_problems_past_30_days:
                assessment.medical_status.medical_problems_description = st.text_area(
                    "Specify problems",
                    value=assessment.medical_status.medical_problems_description,
                    key="med_problems_description"
                )
            # Ratings
            assessment.medical_status.medical_problems_troubled_rating = st.slider(
                "Troubled by medical problems?",
                min_value=1,
                max_value=9,
                value=assessment.medical_status.medical_problems_troubled_rating,
                key="med_troubled_rating"
            )
            assessment.medical_status.medical_treatment_importance_rating = st.slider(
                "Importance of treatment?",
                min_value=1,
                max_value=9,
                value=assessment.medical_status.medical_treatment_importance_rating,
                key="med_treatment_importance"
            )
            assessment.medical_status.interviewer_medical_treatment_need_rating = st.slider(
                "Interviewer rating for medical treatment need",
                min_value=1,
                max_value=9,
                value=assessment.medical_status.interviewer_medical_treatment_need_rating,
                key="med_interviewer_rating"
            )
    # Confidence Ratings
    st.write("**Confidence Ratings**")
    assessment.medical_status.client_misrepresentation = st.radio(
        "Client's misrepresentation?",
        options=["Yes", "No"],
        index=0 if getattr(assessment.medical_status, "client_misrepresentation", False) else 1,
        key="med_misrepresentation"
    )
    assessment.medical_status.client_inability_understand = st.radio(
        "Client's inability to understand?",
        options=["Yes", "No"],
        index=0 if getattr(assessment.medical_status, "client_inability_understand", False) else 1,
        key="med_inability_understand"
    )
    assessment.medical_status.patient_resistance = st.radio(
        "Patient's resistance?",
        options=["Yes", "No"],
        index=0 if getattr(assessment.medical_status, "patient_resistance", False) else 1,
        key="med_resistance"
    )
    assessment.medical_status.comments = st.text_area(
        "Additional Medical Comments",
        value=assessment.medical_status.comments,
        key="med_comments"
    )

    # --- Occupational/Support ---
    assessment.occupational_status = assessment.occupational_status or OccupationalStatus()
    with st.expander("Occupational/Support Status"):
        col1, col2 = st.columns(2)
        with col1:
            assessment.occupational_status.education_level = st.text_input(
                "Education Level",
                value=assessment.occupational_status.education_level or getattr(patient, 'education_level', ''),
                key="occ_education_level"
            )
            tech_options = ["", "Yes", "No", "Undergoing training"]
            assessment.occupational_status.technical_training = st.selectbox(
                "Technical Training?",
                options=tech_options,
                index=tech_options.index(assessment.occupational_status.technical_training) if assessment.occupational_status.technical_training in tech_options else 0,
                key="occ_technical_training"
            )
            if assessment.occupational_status.technical_training in ["Yes", "Undergoing training"]:
                assessment.occupational_status.technical_training_description = st.text_area(
                    "Describe training",
                    value=assessment.occupational_status.technical_training_description,
                    key="occ_technical_training_description"
                )
            currently_employed = st.checkbox(
                "Currently employed?",
                value=assessment.occupational_status.currently_employed,
                key="occ_currently_employed"
            )
            if currently_employed:
                assessment.occupational_status.employer_organization = st.text_input(
                    "Organization",
                    value=assessment.occupational_status.employer_organization,
                    key="occ_employer_organization"
                )
                assessment.occupational_status.employment_leave_status = st.text_area(
                    "Leave/status?",
                    value=assessment.occupational_status.employment_leave_status,
                    key="occ_leave_status"
                )
                assessment.occupational_status.employment_problems_past_30_days = st.number_input(
                    "Employment problems past 30 days",
                    min_value=0,
                    max_value=30,
                    value=assessment.occupational_status.employment_problems_past_30_days,
                    key="occ_employment_problems"
                )
        with col2:
            if not currently_employed:
                current_status_options = ["", "In school/college", "Self-Employed", "Looking for Employment"]
                assessment.occupational_status.current_status = st.selectbox(
                    "Current status if not employed",
                    options=current_status_options,
                    index=current_status_options.index(assessment.occupational_status.current_status) if assessment.occupational_status.current_status in current_status_options else 0,
                    key="occ_current_status"
                )
                if assessment.occupational_status.current_status == "In school/college":
                    assessment.occupational_status.school_contact_needed = st.checkbox(
                        "Need to contact school?",
                        value=assessment.occupational_status.school_contact_needed,
                        key="occ_school_contact"
                    )
                if assessment.occupational_status.current_status == "Looking for Employment":
                    assessment.occupational_status.previously_employed = st.checkbox(
                        "Previously employed?",
                        value=assessment.occupational_status.previously_employed,
                        key="occ_previously_employed"
                    )
                    if assessment.occupational_status.previously_employed:
                        assessment.occupational_status.former_work_termination_cause = st.text_area(
                            "Work termination cause",
                            value=assessment.occupational_status.former_work_termination_cause,
                            key="occ_termination_cause"
                        )
                        assessment.occupational_status.reinstatement_help_needed = st.text_area(
                            "Help with reinstatement?",
                            value=assessment.occupational_status.reinstatement_help_needed,
                            key="occ_reinstatement_help"
                        )
                    assessment.occupational_status.current_support_source = st.text_area(
                        "Support source",
                        value=assessment.occupational_status.current_support_source,
                        key="occ_support_source"
                    )
                    assessment.occupational_status.support_majority = st.checkbox(
                        "Support is majority?",
                        value=assessment.occupational_status.support_majority,
                        key="occ_support_majority"
                    )

        assessment.occupational_status.dependents_count = st.number_input(
            "Dependents count",
            min_value=0,
            value=assessment.occupational_status.dependents_count,
            key="occ_dependents_count"
        )

        # Ratings
        st.write("**Occupational Problems (Past 30 days)**")
        assessment.occupational_status.occupational_problems_troubled_rating = st.slider(
            "Troubled by occupational problems?",
            min_value=1,
            max_value=9,
            value=assessment.occupational_status.occupational_problems_troubled_rating,
            key="occ_troubled_rating"
        )
        assessment.occupational_status.interviewer_occupational_therapy_need_rating = st.slider(
            "Interviewer: Need for Occupational Therapy",
            min_value=1,
            max_value=9,
            value=assessment.occupational_status.interviewer_occupational_therapy_need_rating,
            key="occ_interviewer_rating"
        )

        # Confidence Ratings
        st.write("**Confidence Ratings**")
        assessment.occupational_status.client_misrepresentation = st.radio(
            "Client's misrepresentation?",
            options=["Yes", "No"],
            index=0 if assessment.occupational_status.client_misrepresentation else 1,
            key="occ_misrepresentation"
        )
        assessment.occupational_status.client_inability_understand = st.radio(
            "Client's inability to understand?",
            options=["Yes", "No"],
            index=0 if assessment.occupational_status.client_inability_understand else 1,
            key="occ_inability_understand"
        )
        assessment.occupational_status.patient_resistance = st.radio(
            "Patient's resistance?",
            options=["Yes", "No"],
            index=0 if assessment.occupational_status.patient_resistance else 1,
            key="occ_patient_resistance"
        )
        assessment.occupational_status.comments = st.text_area(
            "Additional Occupational Comments",
            value=assessment.occupational_status.comments,
            key="occ_comments"
        )

    # --- Alcohol/Drug Status ---
    assessment.alcohol_drug_status = assessment.alcohol_drug_status or AlcoholDrugStatus()
    with st.expander("Alcohol/Drug Status"):
        st.write("**Route of Administration Types:** 1-Oral, 2-Nasal, 3-Smoking, 4-Non-IV injection, 5-IV")
        substances = ["Alcohol", "Khat", "Kuber", "Nicotine", "Snuff", "Cannabis", "Inhalants", "Heroin", "Cocaine", "Methadone", "Other_Opiates", "Barbiturates", "Other_Sedatives", "Amphetamines", "Hallucinogens", "Other"]
        if not hasattr(assessment.alcohol_drug_status, "substances") or assessment.alcohol_drug_status.substances is None:
            assessment.alcohol_drug_status.substances = {}
        for substance in substances:
            if substance not in assessment.alcohol_drug_status.substances:
                assessment.alcohol_drug_status.substances[substance] = DrugAlcoholUsage(substance.replace('_', ' '))
            st.subheader(f"{substance}")
            col1, col2, col3 = st.columns(3)
            with col1:
                assessment.alcohol_drug_status.substances[substance].times_used_past_30_days = st.number_input(
                    "Times used in past 30 days",
                    min_value=0,
                    value=assessment.alcohol_drug_status.substances[substance].times_used_past_30_days,
                    key=f"drug_{substance}_past_30"
                )
            with col2:
                assessment.alcohol_drug_status.substances[substance].lifetime_years_used = st.number_input(
                    "Lifetime (years)",
                    min_value=0,
                    value=assessment.alcohol_drug_status.substances[substance].lifetime_years_used,
                    key=f"drug_{substance}_lifetime"
                )
            with col3:
                route_options = [0, 1, 2, 3, 4, 5]
                route_labels = {0: "Not Used", 1: "Oral", 2: "Nasal", 3: "Smoking", 4: "Non-IV", 5: "IV"}
                assessment.alcohol_drug_status.substances[substance].route_of_administration = st.selectbox(
                    "Route of Administration",
                    options=route_options,
                    format_func=lambda x: route_labels[x],
                    index=route_options.index(assessment.alcohol_drug_status.substances[substance].route_of_administration),
                    key=f"drug_{substance}_route"
                )
        # Major problem and abstinence
        assessment.alcohol_drug_status.major_problem_substance = st.text_input(
            "Major problem substance",
            value=assessment.alcohol_drug_status.major_problem_substance,
            key="drug_major_problem"
        )
        assessment.alcohol_drug_status.last_voluntary_abstinence_period = st.text_input(
            "Last voluntary abstinence period",
            value=assessment.alcohol_drug_status.last_voluntary_abstinence_period,
            key="drug_abstinence_period"
        )
        assessment.alcohol_drug_status.abstinence_ended_months_ago = st.number_input(
            "Months since abstinence ended",
            min_value=0,
            value=assessment.alcohol_drug_status.abstinence_ended_months_ago,
            key="drug_abstinence_ended"
        )
        assessment.alcohol_drug_status.alcohol_dts_count = st.number_input(
            "Alcohol D.T.'s count",
            min_value=0,
            value=assessment.alcohol_drug_status.alcohol_dts_count,
            key="drug_dts_count"
        )
        assessment.alcohol_drug_status.drug_overdose_count = st.number_input(
            "Drug overdose count",
            min_value=0,
            value=assessment.alcohol_drug_status.drug_overdose_count,
            key="drug_overdose_count"
        )
        # Treatment counts
        assessment.alcohol_drug_status.alcohol_treatment_count = st.number_input(
            "Times treated for alcohol abuse",
            min_value=0,
            value=assessment.alcohol_drug_status.alcohol_treatment_count,
            key="drug_alcohol_treatment_count"
        )
        assessment.alcohol_drug_status.drug_treatment_count = st.number_input(
            "Times treated for drug abuse",
            min_value=0,
            value=assessment.alcohol_drug_status.drug_treatment_count,
            key="drug_drug_treatment_count"
        )
        # Problems days
        assessment.alcohol_drug_status.alcohol_problems_days = st.number_input(
            "Days with alcohol problems in past 30",
            min_value=0,
            max_value=30,
            value=assessment.alcohol_drug_status.alcohol_problems_days,
            key="drug_alcohol_problems_days"
        )
        assessment.alcohol_drug_status.drug_problems_days = st.number_input(
            "Days with drug problems in past 30",
            min_value=0,
            max_value=30,
            value=assessment.alcohol_drug_status.drug_problems_days,
            key="drug_drug_problems_days"
        )

        # Ratings
        st.write("**Ratings (1-9)**")
        assessment.alcohol_drug_status.alcohol_problems_troubled_rating = st.slider(
            "Troubled by alcohol problems?",
            min_value=1,
            max_value=9,
            value=assessment.alcohol_drug_status.alcohol_problems_troubled_rating,
            key="drug_alcohol_troubled"
        )
        assessment.alcohol_drug_status.drug_problems_troubled_rating = st.slider(
            "Troubled by drug problems?",
            min_value=1,
            max_value=9,
            value=assessment.alcohol_drug_status.drug_problems_troubled_rating,
            key="drug_drug_troubled"
        )
        assessment.alcohol_drug_status.alcohol_treatment_importance_rating = st.slider(
            "Importance of alcohol treatment?",
            min_value=1,
            max_value=9,
            value=assessment.alcohol_drug_status.alcohol_treatment_importance_rating,
            key="drug_alcohol_importance"
        )
        assessment.alcohol_drug_status.drug_treatment_importance_rating = st.slider(
            "Importance of drug treatment?",
            min_value=1,
            max_value=9,
            value=assessment.alcohol_drug_status.drug_treatment_importance_rating,
            key="drug_drug_importance"
        )
        assessment.alcohol_drug_status.interviewer_alcohol_treatment_need_rating = st.slider(
            "Interviewer: Need for alcohol treatment",
            min_value=1,
            max_value=9,
            value=assessment.alcohol_drug_status.interviewer_alcohol_treatment_need_rating,
            key="drug_interviewer_alcohol"
        )
        assessment.alcohol_drug_status.interviewer_drug_treatment_need_rating = st.slider(
            "Interviewer: Need for drug treatment",
            min_value=1,
            max_value=9,
            value=assessment.alcohol_drug_status.interviewer_drug_treatment_need_rating,
            key="drug_interviewer_drug"
        )

        # Confidence Ratings
        st.write("**Confidence Ratings**")
        assessment.alcohol_drug_status.patient_misrepresentation = st.radio(
            "Client's misrepresentation?",
            options=["Yes", "No"],
            index=0 if assessment.alcohol_drug_status.patient_misrepresentation else 1,
            key="drug_misrepresentation"
        )
        assessment.alcohol_drug_status.patient_inability_understand = st.radio(
            "Client's inability to understand?",
            options=["Yes", "No"],
            index=0 if assessment.alcohol_drug_status.patient_inability_understand else 1,
            key="drug_inability_understand"
        )
        assessment.alcohol_drug_status.patient_resistance = st.radio(
            "Patient's resistance?",
            options=["Yes", "No"],
            index=0 if assessment.alcohol_drug_status.patient_resistance else 1,
            key="drug_resistance"
        )
        assessment.alcohol_drug_status.comments = st.text_area(
            "Additional Comments",
            value=assessment.alcohol_drug_status.comments,
            key="drug_comments"
        )

    # --- Save Button ---
    st.markdown("---")
    if st.button("💾 Save Assessment", key="save_assessment_button"):
        # Save all form data into assessment object (see pattern above)
        # (Implement the actual assignment here; omitted for brevity)
        # Set completed sections
        assessment.completed_sections = {
            "general_information": True,
            "medical_status": True,
            "occupational_status": True,
            "alcohol_drug_status": True,
        }
        assessment.is_complete = True
        if data_manager.save_assessment(assessment):
            st.success(f"Assessment saved successfully! ID: {assessment.assessment_id}")
            if 'editing_assessment' in st.session_state:
                del st.session_state['editing_assessment']
            st.rerun()
        else:
            st.error("Failed to save assessment.")

# --- Additional Sections: Legal Status, Family/Social, Psychiatric, Family History ---
# Repeat similar pattern for these sections.

# --- Example: Legal Status ---
with st.expander("Legal Status"):
    # Initialize if needed
    if not hasattr(assessment, 'legal_status') or assessment.legal_status is None:
        assessment.legal_status = LegalStatus()
    ls = assessment.legal_status
    ls.prompted_by_criminal_justice_system = st.radio(
        "Was this admission prompted or suggested by the criminal justice system?",
        options=["Yes", "No"],
        index=0 if getattr(ls, 'prompted_by_criminal_justice_system', "") == "Yes" else 1,
        key="legal_prompted"
    )
    ls.on_probation = st.radio(
        "Are you on probation?",
        options=["Yes", "No"],
        index=0 if getattr(ls, 'on_probation', False) else 1,
        key="legal_probation"
    )
    ls.number_of_arrests = st.number_input(
        "Number of times arrested/charged?",
        min_value=0,
        value=getattr(ls, 'number_of_arrests', 0),
        key="legal_arrests"
    )
    ls.last_incarceration_duration = st.text_input(
        "Last incarceration duration?",
        value=getattr(ls, 'last_incarceration_duration', ""),
        key="legal_incarceration_duration"
    )
    ls.incarceration_reason = st.text_area(
        "What was it for?",
        value=getattr(ls, 'incarceration_reason', ""),
        key="legal_incarceration_reason"
    )
    ls.awaiting_charges = st.radio(
        "Awaiting charges/trial/sentence?",
        options=["Yes", "No"],
        index=0 if getattr(ls, 'awaiting_charges', False) else 1,
        key="legal_awaiting"
    )
    ls.reason_awaiting_charges = st.text_input(
        "What for?",
        value=getattr(ls, 'reason_awaiting_charges', ""),
        key="legal_awaiting_reason"
    )
    ls.days_detained_past_30 = st.number_input(
        "Days detained in past 30?",
        min_value=0,
        max_value=30,
        value=getattr(ls, 'days_detained_past_30', 0),
        key="legal_detained_days"
    )
    ls.illegal_activities_past_30_days = st.number_input(
        "Illegal activities for profit in past 30?",
        min_value=0,
        max_value=30,
        value=getattr(ls, 'illegal_activities_past_30_days', 0),
        key="legal_illegal_activities"
    )
    ls.criminal_problem_severity = st.slider(
        "Seriousness of legal problems (1-9)?",
        min_value=1,
        max_value=9,
        value=getattr(ls, 'criminal_problem_severity', 1),
        key="legal_severity"
    )
    ls.importance_of_legal_counsel = st.slider(
        "Importance of counseling/referral?",
        min_value=1,
        max_value=9,
        value=getattr(ls, 'importance_of_legal_counsel', 1),
        key="legal_counsel_importance"
    )
    ls.need_for_legal_services = st.slider(
        "Need for legal/psych support (1-9)?",
        min_value=1,
        max_value=9,
        value=getattr(ls, 'need_for_legal_services', 1),
        key="legal_services_need"
    )
    # Confidence ratings
    ls.client_misrepresented = st.radio(
        "Client misrepresented?",
        options=["Yes", "No"],
        index=0 if getattr(ls, 'client_misrepresented', False) else 1,
        key="legal_misrepresentation"
    )
    ls.client_does_not_understand = st.radio(
        "Client unable to understand?",
        options=["Yes", "No"],
        index=0 if getattr(ls, 'client_does_not_understand', False) else 1,
        key="legal_understand"
    )
    ls.patient_resistant = st.radio(
        "Patient resistant?",
        options=["Yes", "No"],
        index=0 if getattr(ls, 'patient_resistant', False) else 1,
        key="legal_resistant"
    )
    ls.comments = st.text_area("Further Comments", value=getattr(ls, 'comments', ""), key="legal_comments")

# --- Family/Social Relationships ---
with st.expander("Family/Social Relationships"):
    if not hasattr(assessment, 'family_social') or assessment.family_social is None:
        assessment.family_social = FamilySocialRelationships()
    fs = assessment.family_social
    marital_options = ["Married", "Remarried", "Widowed", "Separated", "Divorced", "Never married"]
    marital_value = getattr(fs, 'marital_status', "Never married")
    fs.marital_status = st.selectbox(
        "Marital Status",
        options=marital_options,
        index=marital_options.index(marital_value) if marital_value in marital_options else marital_options.index("Never married"),
        key="f1"
    )
    fs.marital_duration = st.text_input(
        "Duration in current marital status",
        value=getattr(fs, 'marital_duration', ""),
        key="f2"
    )

    satisfaction_options = ["Yes", "Indifferent", "No"]
    satisfaction_value = getattr(fs, 'satisfaction_marital', "Yes")
    if satisfaction_value not in satisfaction_options:
        satisfaction_value = "Yes"

    fs.satisfaction_marital = st.radio(
        "Satisfied with marital status?",
        options=satisfaction_options,
        index=satisfaction_options.index(satisfaction_value),
        key="f3"
    )
    # Living arrangements
    arrangements = ["", "With sexual partner & children", "With sexual partner alone", "With children alone", "With parents", "With siblings", "With friends", "Alone"]
    living_arrangements_value = getattr(fs, 'living_arrangements', "")
    if living_arrangements_value not in arrangements:
        living_arrangements_value = ""

    fs.living_arrangements = st.selectbox(
        "Usual living arrangements (past 3 years)",
        options=arrangements,
        index=arrangements.index(living_arrangements_value),
        key="f4"
    )
    fs.living_duration = st.text_input(
        "How long in these arrangements?",
        value=getattr(fs, 'living_duration', ""),
        key="f5"
    )

    satisfaction_arrangements_options = ["Yes", "Indifferent", "No"]
    satisfaction_arrangements_value = getattr(fs, 'satisfaction_arrangements', "Yes")
    if satisfaction_arrangements_value not in satisfaction_arrangements_options:
        satisfaction_arrangements_value = "Yes"

    fs.satisfaction_arrangements = st.radio(
        "Satisfied with arrangements?",
        options=satisfaction_arrangements_options,
        index=satisfaction_arrangements_options.index(satisfaction_arrangements_value),
        key="f6"
    )
    # Live with others who have issues
    fs.live_with_alcohol = st.radio(
        "Lives with someone with alcohol problem?",
        options=["Yes", "No"],
        index=0 if getattr(fs, 'live_with_alcohol', False) else 1,
        key="f7a"
    )
    fs.live_with_drugs = st.radio(
        "Lives with someone who abuses drugs?",
        options=["Yes", "No"],
        index=0 if getattr(fs, 'live_with_drugs', False) else 1,
        key="f7b"
    ) 

    free_time_options = ["Family", "Friends", "Alone"]
    free_time_value = getattr(fs, 'free_time_with', "Family")
    if free_time_value not in free_time_options:
        free_time_value = "Family"

    fs.free_time_with = st.selectbox(
        "Most of your free time spent with?",
        options=free_time_options,
        index=free_time_options.index(free_time_value),
        key="f8"
    )

    satisfaction_free_time_options = ["Yes", "Indifferent", "No"]
    satisfaction_free_time_value = getattr(fs, 'satisfaction_free_time', "Yes")
    if satisfaction_free_time_value not in satisfaction_free_time_options:
        satisfaction_free_time_value = "Yes"

    fs.satisfaction_free_time = st.radio(
        "Satisfied with how you spend free time?",
        options=["Yes", "Indifferent", "No"],
        index=satisfaction_free_time_options.index(satisfaction_free_time_value),
        key="f9"
    )
    fs.close_friends = st.number_input(
        "Number of close friends",
        min_value=0,
        value=getattr(fs, 'close_friends', 0),
        key="f10"
    )
    # Reciprocal relationships
    with st.expander("Reciprocal Relationships"):
        def reciprocal_question(label, attr):
            options = ["Clearly NO", "Clearly YES", "Uncertain"]
            value = getattr(fs, attr, "Clearly NO")
            if value not in options:
                value = "Clearly NO"
            return st.radio(
                label,
                options=options,
                index=options.index(value),
                key=attr
            )
        # List of relationships to ask about
        relationships = [
            ("Mother", "mother_reciprocal"),
            ("Father", "father_reciprocal"),
            ("Brothers/Sisters", "siblings_reciprocal"),
            ("Spouse", "spouse_reciprocal"),
            ("Children", "children_reciprocal"),
            ("Friends", "friends_reciprocal"),
        ]
        # Render questions dynamically
        for label, attr in relationships:
            setattr(fs, attr, reciprocal_question(label, attr))
    # --- Problems with Significant Others ---
    with st.expander("Problems with Significant Others"):
        conflict_people = [
            ("Mother", "conflict_mother"),
            ("Father", "conflict_father"),
            ("Siblings", "conflict_siblings"),
            ("Spouse", "conflict_spouse"),
            ("Children", "conflict_children"),
            ("Friends", "conflict_friends"),
            ("Neighbors", "conflict_neighbors"),
            ("Co-workers", "conflict_coworkers"),
        ]
        for label, attr in conflict_people:
            setattr(
                fs,
                attr,
                st.checkbox(
                    f"Serious problems with {label.lower()} in past 30 days?",
                    value=getattr(fs, attr, False),
                    key=f"chk_{attr}"
                )
            )

    # Abuse questions
    fs.emotional_abuse = st.radio("Ever emotionally abused you?", options=["Yes", "No"], index=0 if getattr(fs, 'emotional_abuse', False) else 1, key="f13_emotional")
    fs.physical_abuse = st.radio("Ever physically harmed you?", options=["Yes", "No"], index=0 if getattr(fs, 'physical_abuse', False) else 1, key="f13_physical")
    fs.sexual_abuse = st.radio("Ever sexually abused you?", options=["Yes", "No"], index=0 if getattr(fs, 'sexual_abuse', False) else 1, key="f13_sexual")
    fs.conflict_family_days = st.number_input("Days of conflict with family in past 30?", min_value=0, max_value=30, value=getattr(fs, 'conflict_family_days', 0), key="f14_family")
    fs.conflict_others_days = st.number_input("Days of conflict with others in past 30?", min_value=0, max_value=30, value=getattr(fs, 'conflict_others_days', 0), key="f14_others")
    # Troubled by family/social problems
    fs.family_troubled = st.slider("Troubled by family problems in past 30 days?", 1, 9, getattr(fs, 'family_troubled', 1), key="f15_family")
    fs.social_troubled = st.slider("Troubled by social problems in past 30 days?", 1, 9, getattr(fs, 'social_troubled', 1), key="f15_social")
    # Importance of counseling
    fs.family_support_importance = st.slider("Importance of family/social counseling?", 1, 9, getattr(fs, 'family_support_importance', 1), key="f16")
    # Severity ratings
    st.write("**Severity ratings**")
    fs.need_family_social_counseling = st.slider("Need for family/social counseling?", 1, 9, getattr(fs, 'need_family_social_counseling', 1), key="f17")
    # Confidence ratings
    fs.confidence_misrep = st.radio("Client misrepresented?", ["Yes", "No"], index=0 if getattr(fs, 'confidence_misrep', False) else 1, key="f18")
    fs.confidence_understand = st.radio("Client unable to understand?", ["Yes", "No"], index=0 if getattr(fs, 'confidence_understand', False) else 1, key="f19")
    fs.confidence_resist = st.radio("Client resistant?", ["Yes", "No"], index=0 if getattr(fs, 'confidence_resist', False) else 1, key="f20")
    fs.comments = st.text_area("Further Comments", value=getattr(fs, 'comments', ""), key="f_comments")

# --- Psychiatric Status ---
with st.expander("Psychiatric Status"):
    if not hasattr(assessment, 'psychiatric_status') or assessment.psychiatric_status is None:
        assessment.psychiatric_status = PsychiatricStatus()
    ps = assessment.psychiatric_status
    ps.treated_in_hospital = st.number_input("Times treated in hospital for emotional problems?", min_value=0, value=getattr(ps, 'treated_in_hospital', 0), key="psy_hospital_treatments")
    ps.treated_outpatient = st.number_input("Times treated outpatient/private?", min_value=0, value=getattr(ps, 'treated_outpatient', 0), key="psy_outpatient_treatments")
    # Past 30 days
    ps.serious_depression = st.checkbox("Serious depression in past 30 days?", value=getattr(ps, 'serious_depression', False), key="psy_depression")
    ps.serious_anxiety = st.checkbox("Serious anxiety/tension?", value=getattr(ps, 'serious_anxiety', False), key="psy_anxiety")
    ps.hallucinations = st.checkbox("Hallucinations?", value=getattr(ps, 'hallucinations', False), key="psy_hallucinations")
    ps.trouble_concentrating = st.checkbox("Trouble understanding/concentrating?", value=getattr(ps, 'trouble_concentrating', False), key="psy_concentrating")
    ps.suicidal_thoughts = st.checkbox("Serious thoughts of suicide?", value=getattr(ps, 'suicidal_thoughts', False), key="psy_suicide")
    ps.attempted_suicide = st.checkbox("Attempted suicide?", value=getattr(ps, 'attempted_suicide', False), key="psy_attempt")
    ps.prescribed_medication = st.checkbox("Prescribed medication for emotional problems?", value=getattr(ps, 'prescribed_medication', False), key="psy_medication")
    ps.days_experienced = st.number_input("Days experienced emotional problems in past 30?", min_value=0, max_value=30, value=getattr(ps, 'days_experienced', 0), key="psy_days")
    ps.bothered_rating = st.slider("Troubled in past 30 days (1-9)?", 1, 9, getattr(ps, 'bothered_rating', 1), key="psy_bothered")
    ps.treatment_importance = st.slider("Importance of treatment now (1-9)?", 1, 9, getattr(ps, 'treatment_importance', 1), key="psy_importance")
    
    # --- P11: Patient's Interviewed Status ---
    st.write("**P11. At the time of the interview, the patient was:**")
    col1, col2 = st.columns(2)
    
    def get_index(value):
        if isinstance(value, str):
            return 0 if value == "Yes" else 1
        return 0 if value else 1
    with col1:
        ps.obviously_depressed = st.radio(
            "Obviously depressed/withdrawn",
            options=["Yes", "No"],
            index=get_index(getattr(ps, 'obviously_depressed', False)),
            key="psy_obviously_depressed"
        )
        ps.obviously_hostile = st.radio(
            "Obviously hostile",
            options=["Yes", "No"],
            index=get_index(getattr(ps, 'obviously_hostile', False)),
            key="psy_obviously_hostile"
        )
        ps.obviously_anxious = st.radio(
            "Obviously anxious/nervous",
            options=["Yes", "No"],
            index=get_index(getattr(ps, 'obviously_anxious', False)),
            key="psy_obviously_anxious"
        )
    with col2:
        ps.trouble_with_reality = st.radio(
            "Trouble with reality testing, thought disorders, paranoid thinking",
            options=["Yes", "No"],
            index=get_index(getattr(ps, 'trouble_with_reality', False)),
            key="psy_trouble_reality"
        )
        ps.trouble_concentrate_memory = st.radio(
            "Trouble comprehending, concentrating, remembering",
            options=["Yes", "No"],
            index=get_index(getattr(ps, 'trouble_concentrate_memory', False)),
            key="psy_trouble_concentrate"
        )
        ps.suicidal_thoughts_status = st.radio(
            "Having suicidal thoughts",
            options=["Yes", "No"],
            index=get_index(getattr(ps, 'suicidal_thoughts_status', False)),
            key="psy_suicidal_thoughts_status"
        )


    # Clinician ratings
    st.write("**Clinician Ratings**")
    ps.need_psychiatric_treatment = st.slider("Need for psychiatric/psychological treatment?", 1, 9, getattr(ps, 'need_psychiatric_treatment', 1), key="psy_need")
    # Confidence
    ps.confidence_misrep = st.radio("Client misrepresented?", ["Yes", "No"], index=0 if getattr(ps, 'confidence_misrep', False) else 1, key="psy_conf_misrep")
    ps.confidence_understand = st.radio("Client unable to understand?", ["Yes", "No"], index=0 if getattr(ps, 'confidence_understand', False) else 1, key="psy_conf_understand")
    ps.confidence_resist = st.radio("Client resistant?", ["Yes", "No"], index=0 if getattr(ps, 'confidence_resist', False) else 1, key="psy_conf_resist")
    ps.comments = st.text_area("Further Comments", value=getattr(ps, 'comments', ""), key="psy_comments")

# --- Family History ---
with st.expander("Family History"):
    if not hasattr(assessment, 'family_history') or assessment.family_history is None:
        assessment.family_history = FamilyHistory()
    fh = assessment.family_history

    family_history_options = ["0 - No", "1 - Yes", "2 - Uncertain", "3 - Never"]

    def safe_radio(label, attr, key):
        value = getattr(fh, attr, "0 - No")
        if value not in family_history_options:
            value = "0 - No"
        return st.radio(
            label,
            options=family_history_options,
            index=family_history_options.index(value),
            key=key
        )
    fh.relative_drinking = safe_radio("Relatives with drinking/drug/psychiatric problems?", "relative_drinking", "fh_drinking")
    fh.relative_drug_use = safe_radio("Relatives with drug use?", "relative_drug_use", "fh_drug")
    fh.relative_psych = safe_radio("Relatives with psychiatric problems?", "relative_psych", "fh_psych")
# For each side: Mother, Father, Grandparents, etc.
# As above, you can implement more detailed questions for each relative.

# --- Save Button ---
st.markdown("---")
if st.button("💾 Save Assessment", key="save_assessment_button_main"):
    # Assign all form data (see pattern above)
    # Save assessment
    assessment.completed_sections = {
        "general_information": True,
        "medical_status": True,
        "occupational_status": True,
        "alcohol_drug_status": True,
        "legal_status": True,
        "family_social": True,
        "psychiatric_status": True,
        "family_history": True
    }
    assessment.is_complete = True
    if data_manager.save_assessment(assessment):
        st.success(f"Assessment saved! ID: {assessment.assessment_id}")
        if 'editing_assessment' in st.session_state:
            del st.session_state['editing_assessment']
        st.rerun()
    else:
        st.error("Failed to save assessment.")

# --- Navigation ---
st.markdown("---")
col1, col2, col3 = st.columns(3)
if st.button("👥 Back to Patients", key="back_patients"):
    st.switch_page("pages/01_patient_management.py")
if st.button("📋 Clinical Notes", key="clinical_notes_btn"):
    st.session_state['view_clinical_for'] = client_number
    st.switch_page("pages/04_clinical_notes.py")
if st.button("📊 Generate Reports", key="generate_reports_btn"):
    st.switch_page("pages/05_reports.py")
