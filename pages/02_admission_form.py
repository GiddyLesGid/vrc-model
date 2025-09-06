import streamlit as st
from datetime import datetime, date
from models.patient import Patient, EmergencyContact, DrugUsageHistory
from services.data_manager import DataManager
from utils.helpers import validate_phone_number, calculate_age

# Initialize data manager
data_manager = DataManager()

st.title("📝 Patient Admission Form")
st.markdown("**Form No.: VRC/Admn/01**")
st.markdown("---")

# Check if editing existing patient
editing_patient = None
if 'edit_patient' in st.session_state:
    editing_patient = data_manager.get_patient(st.session_state['edit_patient'])
    st.info(f"Editing patient: {editing_patient.client_name} ({editing_patient.client_number})")

# Form sections in tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📋 Basic Information", 
    "👨‍👩‍👧‍👦 Family & Personal", 
    "🎓 Education & Work", 
    "🏥 Health Information", 
    "💊 Substance Use History"
])

with tab1:
    st.subheader("Basic Patient Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        date_of_contact = st.date_input(
            "Date of Contact *",
            value=editing_patient.date_of_contact.date() if editing_patient and editing_patient.date_of_contact else date.today(),
            key="date_of_contact"
        )
        
        client_name = st.text_input(
            "Client's Name *",
            value=editing_patient.client_name if editing_patient else "",
            key="client_name"
        )
        
        # ✅ NEW: Client ID Number field
        client_id = st.text_input(
            "Client's ID Number",
            value=editing_patient.client_id if editing_patient and hasattr(editing_patient, "client_id") else "",
            key="client_id"
        )
        
        gender = st.selectbox(
            "Gender *",
            options=["", "Male", "Female"],
            index=0 if not editing_patient else (["", "Male", "Female"].index(editing_patient.gender) if editing_patient.gender in ["", "Male", "Female"] else 0),
            key="gender"
        )
        
        age_in_years = st.number_input(
            "Age in Years *",
            min_value=0,
            max_value=120,
            value=editing_patient.age_in_years if editing_patient else 0,
            key="age_in_years"
        )
    
    with col2:
        min_date = date(1930, 1, 1)  # Allow births from 1930
        max_date = date.today()
        
        date_of_birth = st.date_input(
            "Date of Birth",
            value=editing_patient.date_of_birth.date() if editing_patient and editing_patient.date_of_birth else None,
            min_value=min_date,
            max_value=max_date,
            key="date_of_birth"
        )
        
        # Auto-calculate and display age if DOB is provided
        if st.session_state.date_of_birth:
            calculated_age = calculate_age(st.session_state.date_of_birth)
            st.info(f"Calculated age from DOB: {calculated_age} years")
        
        client_phone = st.text_input(
            "Client's Phone Number",
            value=editing_patient.client_phone if editing_patient else "",
            key="client_phone"
        )
        
        if client_phone and not validate_phone_number(client_phone):
            st.warning("Please enter a valid phone number")

    st.subheader("Address Information")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        county = st.text_input(
            "County *",
            value=editing_patient.county if editing_patient else "",
            key="county"
        )
    
    with col2:
        sub_county = st.text_input(
            "Sub County *",
            value=editing_patient.sub_county if editing_patient else "",
            key="sub_county"
        )
    
    with col3:
        location = st.text_input(
            "Location",
            value=editing_patient.location if editing_patient else "",
            key="location"
        )
    
    with col4:
        village = st.text_input(
            "Village",
            value=editing_patient.village if editing_patient else "",
            key="village"
        )
    
    postal_address = st.text_area(
        "Postal Address",
        value=editing_patient.postal_address if editing_patient else "",
        key="postal_address"
    )

with tab2:
    st.subheader("Family Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        father_name = st.text_input(
            "Father's Name",
            value=editing_patient.father_name if editing_patient else "",
            key="father_name"
        )
        
        father_status = st.selectbox(
            "Father's Status",
            options=["", "Living", "Deceased"],
            index=0 if not editing_patient else (["", "Living", "Deceased"].index(editing_patient.father_status) if editing_patient.father_status in ["", "Living", "Deceased"] else 0),
            key="father_status"
        )
        
        siblings_count = st.number_input(
            "How many siblings do you have?",
            min_value=0,
            value=editing_patient.siblings_count if editing_patient else 0,
            key="siblings_count"
        )
    
    with col2:
        mother_name = st.text_input(
            "Mother's Name",
            value=editing_patient.mother_name if editing_patient else "",
            key="mother_name"
        )
        
        mother_status = st.selectbox(
            "Mother's Status",
            options=["", "Living", "Deceased"],
            index=0 if not editing_patient else (["", "Living", "Deceased"].index(editing_patient.mother_status) if editing_patient.mother_status in ["", "Living", "Deceased"] else 0),
            key="mother_status"
        )
        
        birth_order_position = st.number_input(
            "Position in birth order",
            min_value=0,
            value=editing_patient.birth_order_position if editing_patient else 0,
            key="birth_order_position"
        )

    st.subheader("Marital Status")
    
    col1, col2 = st.columns(2)
    
    with col1:
        marital_status = st.selectbox(
            "Marital Status",
            options=["", "Married", "Single", "Divorced", "Separated", "Other"],
            index=0 if not editing_patient else (["", "Married", "Single", "Divorced", "Separated", "Other"].index(editing_patient.marital_status) if editing_patient.marital_status in ["", "Married", "Single", "Divorced", "Separated", "Other"] else 0),
            key="marital_status"
        )
        
        if marital_status == "Married":
            spouse_name = st.text_input(
                "Name of Spouse",
                value=editing_patient.spouse_name if editing_patient else "",
                key="spouse_name"
            )
    
    with col2:
        children_count = st.selectbox(
            "Number of Children",
            options=["", "None", "1-3", "4-6", "7-9", "10 or more"],
            index=0 if not editing_patient else (["", "None", "1-3", "4-6", "7-9", "10 or more"].index(editing_patient.children_count) if editing_patient.children_count in ["", "None", "1-3", "4-6", "7-9", "10 or more"] else 0),
            key="children_count"
        )

with tab3:
    st.subheader("Education and Employment")
    
    col1, col2 = st.columns(2)
    
    with col1:
        education_level = st.selectbox(
            "Highest Level of Education Attained *",
            options=["", "None", "Primary", "Secondary", "College", "under-graduate", "Post-graduate"],
            index=0 if not editing_patient else (["", "None", "Primary", "Secondary", "College", "under-graduate", "Post-graduate"].index(editing_patient.education_level) if editing_patient.education_level in ["", "None", "Primary", "Secondary", "College", "under-graduate", "Post-graduate"] else 0),
            key="education_level"
        )
        
    with col2:
        occupation = st.text_input(
            "Occupation/Previous Occupation",
            value=editing_patient.occupation if editing_patient else "",
            key="occupation"
        )

with tab4:
    st.subheader("Health Information")
    
    has_health_issues = st.checkbox(
        "Do you have any health issues?",
        value=editing_patient.has_health_issues if editing_patient else False,
        key="has_health_issues"
    )
    
    if has_health_issues:
        col1, col2 = st.columns(2)
        
        with col1:
            health_issues_description = st.text_area(
                "Which health issues? (Please specify)",
                value=editing_patient.health_issues_description if editing_patient else "",
                key="health_issues_description"
            )
        
        with col2:
            health_issues_duration = st.text_input(
                "How long have you had these issues?",
                value=editing_patient.health_issues_duration if editing_patient else "",
                key="health_issues_duration"
            )
        
        contact_personal_doctor = st.checkbox(
            "Would you like us to contact your personal doctor?",
            value=editing_patient.contact_personal_doctor if editing_patient else False,
            key="contact_personal_doctor"
        )
        
        if contact_personal_doctor:
            col1, col2 = st.columns(2)
            with col1:
                doctor_name = st.text_input(
                    "Doctor's Name",
                    value=editing_patient.doctor_name if editing_patient else "",
                    key="doctor_name"
                )
            with col2:
                doctor_phone = st.text_input(
                    "Doctor's Phone Number",
                    value=editing_patient.doctor_phone if editing_patient else "",
                    key="doctor_phone"
                )

with tab5:
    st.subheader("Substance Use History")
    
    st.write("**Main Drug Problem** (tick only one)")
    
    # Drug options from the form
    drug_options = [
        "Cannabis", "Heroin", "Other opioids (e.g. pain killers)", "Cocaine",
        "Amphetamine type stimulants except ecstasy", "Ecstasy", "Alcohol",
        "Tobacco product", "Khat (miraa/muguka)", "Other"
    ]
    
    main_drug = st.selectbox(
        "Main Drug Problem",
        options=[""] + drug_options,
        index=0 if not editing_patient or not hasattr(editing_patient.main_drug_problem, 'drug_name') else (
            (drug_options.index(editing_patient.main_drug_problem.drug_name) + 1) 
            if editing_patient.main_drug_problem.drug_name in drug_options else 0
        ),
        key="main_drug"
    )
    
    if main_drug == "Other":
        main_drug_other = st.text_input(
            "Please specify other drug",
            key="main_drug_other"
        )
    
    main_drug_duration = st.text_input(
        "How long have you been using this substance?",
        value=editing_patient.main_drug_problem.duration if editing_patient and hasattr(editing_patient.main_drug_problem, 'duration') else "",
        key="main_drug_duration"
    )
    
    st.write("**Secondary Drug Problems** (tick all that apply)")
    
    # Allow multiple selection for secondary drugs
    secondary_drugs = st.multiselect(
        "Secondary Drug Problems",
        options=drug_options,
        default=[],  # Would need to parse from editing_patient if implemented
        key="secondary_drugs"
    )
    
    # Additional substance use questions
    col1, col2 = st.columns(2)
    
    with col1:
        injecting_drug_use = st.checkbox(
            "Injecting drug use?",
            value=editing_patient.injecting_drug_use if editing_patient else False,
            key="injecting_drug_use"
        )
        
        previous_treatment = st.checkbox(
            "Ever been to drug treatment or rehabilitation before?",
            value=editing_patient.previous_treatment if editing_patient else False,
            key="previous_treatment"
        )
    
    with col2:
        decided_to_quit_before = st.checkbox(
            "Have you ever made the decision to quit?",
            value=editing_patient.decided_to_quit_before if editing_patient else False,
            key="decided_to_quit_before"
        )
    
    if previous_treatment:
        treatment_types = ["", "Psychiatric", "Rehabilitation Centre", "Half Way House", "Detox Centre", "Other"]
        previous_treatment_type = st.selectbox(
            "Type of previous treatment",
            options=treatment_types,
            index=0 if not editing_patient else (treatment_types.index(editing_patient.previous_treatment_type) if editing_patient.previous_treatment_type in treatment_types else 0),
            key="previous_treatment_type"
        )
        
        if previous_treatment_type == "Rehabilitation Centre":
            previous_rehabilitation_center = st.text_input(
                "Which rehabilitation center?",
                value=editing_patient.previous_rehabilitation_center if editing_patient else "",
                key="previous_rehabilitation_center"
            )
    
    if decided_to_quit_before:
        sobriety_periods = ["", "Never", "1-7 Days", "2-4 Weeks", "1-3 Months", "3-6 Months"]
        longest_sobriety_period = st.selectbox(
            "How long did you stay sober?",
            options=sobriety_periods,
            index=0 if not editing_patient else (sobriety_periods.index(editing_patient.longest_sobriety_period) if editing_patient.longest_sobriety_period in sobriety_periods else 0),
            key="longest_sobriety_period"
        )
    
    drug_use_comments = st.text_area(
        "Additional Comments about substance use",
        value=editing_patient.drug_use_comments if editing_patient else "",
        key="drug_use_comments"
    )

    # Emergency Contacts section
    st.subheader("📞 Emergency Contacts")
    st.write("People to contact for official matters e.g. fee payment, health, etc.")
    
    # Initialize emergency contacts in session state
    if 'emergency_contacts' not in st.session_state:
        if editing_patient and editing_patient.emergency_contacts:
            st.session_state.emergency_contacts = [
                {"relationship": contact.relationship, "name": contact.name, "phone": contact.phone}
                for contact in editing_patient.emergency_contacts
            ]
        else:
            st.session_state.emergency_contacts = [{"relationship": "", "name": "", "phone": ""} for _ in range(3)]

    # Display emergency contacts
    for i in range(3):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            relationship = st.text_input(
                f"Relationship {i+1}",
                value=st.session_state.emergency_contacts[i]["relationship"],
                key=f"relationship_{i}"
            )
            st.session_state.emergency_contacts[i]["relationship"] = relationship
        
        with col2:
            name = st.text_input(
                f"Name {i+1}",
                value=st.session_state.emergency_contacts[i]["name"],
                key=f"contact_name_{i}"
            )
            st.session_state.emergency_contacts[i]["name"] = name
        
        with col3:
            phone = st.text_input(
                f"Phone Number {i+1}",
                value=st.session_state.emergency_contacts[i]["phone"],
                key=f"contact_phone_{i}"
            )
            st.session_state.emergency_contacts[i]["phone"] = phone

# Treatment Duration and Financial Information
st.markdown("---")
st.subheader("💰 Treatment Duration & Financial Information")

col1, col2 = st.columns(2)

with col1:
    expected_duration_days = st.number_input(
        "Expected Treatment Duration (days)",
        min_value=1,
        value=editing_patient.expected_duration_days if editing_patient and hasattr(editing_patient, 'expected_duration_days') else 30,
        key="expected_duration_days"
    )
    
    treatment_cost = st.number_input(
        "Total Treatment Cost (KES)",
        min_value=0.0,
        value=editing_patient.treatment_cost if editing_patient and hasattr(editing_patient, 'treatment_cost') else 0.0,
        key="treatment_cost",
        format="%.2f"
    )

with col2:
    amount_paid = st.number_input(
        "Amount Paid (KES)",
        min_value=0.0,
        value=editing_patient.amount_paid if editing_patient and hasattr(editing_patient, 'amount_paid') else 0.0,
        key="amount_paid",
        format="%.2f"
    )
    
    payment_mode = st.selectbox(
        "Payment Mode",
        options=["", "Cash", "Bank Transfer", "Mobile Money", "Cheque", "Credit Card", "Insurance"],
        index=0 if not editing_patient or not hasattr(editing_patient, 'payment_mode') else (["", "Cash", "Bank Transfer", "Mobile Money", "Cheque", "Credit Card", "Insurance"].index(editing_patient.payment_mode) if hasattr(editing_patient, 'payment_mode') and editing_patient.payment_mode in ["", "Cash", "Bank Transfer", "Mobile Money", "Cheque", "Credit Card", "Insurance"] else 0),
        key="payment_mode"
    )

# Calculate balance
if st.session_state.treatment_cost > 0 and st.session_state.amount_paid >= 0:
    balance = st.session_state.treatment_cost - st.session_state.amount_paid
    if balance > 0:
        st.warning(f"Amount Owing: KES {balance:,.2f}")
    elif balance < 0:
        st.success(f"Overpaid by: KES {abs(balance):,.2f}")
    else:
        st.success("Payment Complete")

pocket_money_deposit = st.number_input(
    "Initial Pocket Money Deposit (KES)",
    min_value=0.0,
    value=editing_patient.pocket_money_balance if editing_patient and hasattr(editing_patient, 'pocket_money_balance') else 0.0,
    key="pocket_money_deposit",
    format="%.2f"
)

# Form submission
st.markdown("---")
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    if st.button("💾 Save Patient Information", type="primary", use_container_width=True):
        # Validation
        errors = []
        
        if not st.session_state.client_name.strip():
            errors.append("Client name is required")
        
        if not st.session_state.gender:
            errors.append("Gender is required")
        
        if not st.session_state.county.strip():
            errors.append("County is required")
        
        if not st.session_state.sub_county.strip():
            errors.append("Sub county is required")
        
        if not st.session_state.education_level:
            errors.append("Education level is required")
        
        if st.session_state.client_phone and not validate_phone_number(st.session_state.client_phone):
            errors.append("Invalid phone number format")
        
        if errors:
            st.error("Please fix the following errors:")
            for error in errors:
                st.write(f"• {error}")
        else:
            # Create or update patient
            if editing_patient:
                patient = editing_patient
            else:
                patient = Patient()
            
            # Basic information
            patient.date_of_contact = datetime.combine(st.session_state.date_of_contact, datetime.min.time())
            patient.client_name = st.session_state.client_name.strip()
            patient.gender = st.session_state.gender
            patient.age_in_years = st.session_state.age_in_years
            
            if st.session_state.date_of_birth:
                patient.date_of_birth = datetime.combine(st.session_state.date_of_birth, datetime.min.time())
            
            # Address information
            patient.county = st.session_state.county.strip()
            patient.sub_county = st.session_state.sub_county.strip()
            patient.location = st.session_state.location.strip()
            patient.village = st.session_state.village.strip()
            patient.postal_address = st.session_state.postal_address.strip()
            patient.client_phone = st.session_state.client_phone.strip()
            
            # Family information
            patient.father_name = st.session_state.father_name.strip()
            patient.father_status = st.session_state.father_status
            patient.mother_name = st.session_state.mother_name.strip()
            patient.mother_status = st.session_state.mother_status
            patient.siblings_count = st.session_state.siblings_count
            patient.birth_order_position = st.session_state.birth_order_position
            
            # Marital status
            patient.marital_status = st.session_state.marital_status
            if st.session_state.marital_status == "Married":
                patient.spouse_name = st.session_state.get("spouse_name", "").strip()
            patient.children_count = st.session_state.children_count
            
            # Education and employment
            patient.education_level = st.session_state.education_level
            patient.occupation = st.session_state.occupation.strip()
            
            # Health information
            patient.has_health_issues = st.session_state.has_health_issues
            if st.session_state.has_health_issues:
                patient.health_issues_description = st.session_state.get("health_issues_description", "").strip()
                patient.health_issues_duration = st.session_state.get("health_issues_duration", "").strip()
                patient.contact_personal_doctor = st.session_state.get("contact_personal_doctor", False)
                if st.session_state.get("contact_personal_doctor", False):
                    patient.doctor_name = st.session_state.get("doctor_name", "").strip()
                    patient.doctor_phone = st.session_state.get("doctor_phone", "").strip()
            
            # Substance use history
            main_drug_name = st.session_state.main_drug
            if main_drug_name == "Other" and st.session_state.get("main_drug_other"):
                main_drug_name = st.session_state.main_drug_other.strip()
            
            patient.main_drug_problem = DrugUsageHistory(
                drug_name=main_drug_name,
                response=bool(main_drug_name),
                duration=st.session_state.main_drug_duration.strip()
            )
            
            patient.injecting_drug_use = st.session_state.injecting_drug_use
            patient.previous_treatment = st.session_state.previous_treatment
            if st.session_state.previous_treatment:
                patient.previous_treatment_type = st.session_state.get("previous_treatment_type", "")
                if st.session_state.get("previous_treatment_type") == "Rehabilitation Centre":
                    patient.previous_rehabilitation_center = st.session_state.get("previous_rehabilitation_center", "").strip()
            
            patient.decided_to_quit_before = st.session_state.decided_to_quit_before
            if st.session_state.decided_to_quit_before:
                patient.longest_sobriety_period = st.session_state.get("longest_sobriety_period", "")
            
            patient.drug_use_comments = st.session_state.drug_use_comments.strip()
            
            # Emergency contacts
            patient.emergency_contacts = []
            for contact_data in st.session_state.emergency_contacts:
                if contact_data["relationship"].strip() or contact_data["name"].strip() or contact_data["phone"].strip():
                    patient.emergency_contacts.append(EmergencyContact(
                        relationship=contact_data["relationship"].strip(),
                        name=contact_data["name"].strip(),
                        phone=contact_data["phone"].strip()
                    ))
            
            # Set admission date if new patient
            if not editing_patient:
                patient.admission_date = datetime.now()
            
            # Save patient
            if data_manager.save_patient(patient):
                if editing_patient:
                    st.success(f"Patient information updated successfully!")
                    if 'edit_patient' in st.session_state:
                        del st.session_state['edit_patient']
                else:
                    st.success(f"New patient admitted successfully! Client Number: {patient.client_number}")
                
                st.info("You can now proceed to create an ASI assessment for this patient.")
                
                if st.button("➡️ Create ASI Assessment"):
                    st.session_state['create_assessment_for'] = patient.client_number
                    st.switch_page("pages/03_asi_assessment.py")
                
            else:
                st.error("Failed to save patient information. Please try again.")

# Clear form button
col1, col2 = st.columns(2)
with col1:
    if st.button("🔄 Clear Form"):
        # Clear all session state related to the form
        keys_to_clear = [key for key in st.session_state.keys() if not key.startswith('_')]
        for key in keys_to_clear:
            if key not in ['authentication_status', 'username', 'name']:  # Keep authentication state
                del st.session_state[key]
        st.rerun()

with col2:
    if st.button("📋 Back to Patient Management"):
        if 'edit_patient' in st.session_state:
            del st.session_state['edit_patient']
        st.switch_page("pages/01_patient_management.py")

