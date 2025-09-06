from dataclasses import dataclass, field, fields
from datetime import datetime
from typing import Dict, Optional
import uuid

# ===============================
# Helper: Filter valid fields
# ===============================
def filter_valid_fields(data_class, data_dict):
    """Return only keys that exist in the dataclass."""
    valid_keys = {f.name for f in fields(data_class)}
    return {k: v for k, v in data_dict.items() if k in valid_keys}


# ===============================
# Section Models
# ===============================

@dataclass
class GeneralInformation:
    """General Information section of ASI"""
    admission_number: str = ""
    date_of_admission: Optional[datetime] = None
    date_of_birth: Optional[datetime] = None
    date_of_interview: Optional[datetime] = None
    time_begun: str = ""
    time_ended: str = ""
    interviewer_name: str = ""
    living_with: str = ""
    living_with_other: str = ""
    living_duration: str = ""
    religious_preference: str = ""
    religious_other: str = ""
    controlled_environment_past_30_days: bool = False
    controlled_environment_type: str = ""
    controlled_environment_duration: str = ""
    comments: str = ""


@dataclass
class MedicalStatus:
    """Medical Status section of ASI"""
    hospitalizations_lifetime: int = 0
    last_hospitalization_when: str = ""
    chronic_medical_problems: bool = False
    chronic_problems_description: str = ""
    taking_prescribed_medication: bool = False
    prescribed_medications: str = ""
    medical_problems_past_30_days: bool = False
    medical_problems_description: str = ""
    medical_problems_troubled_rating: int = 0
    medical_treatment_importance_rating: int = 0
    interviewer_medical_treatment_need_rating: int = 0
    client_misrepresentation: bool = False
    patient_resistance: bool = False
    comments: str = ""


@dataclass
class OccupationalStatus:
    """Occupational/Support Status section of ASI"""
    education_level: str = ""
    technical_training: str = ""
    technical_training_description: str = ""
    currently_employed: bool = False
    employer_organization: str = ""
    employment_leave_status: str = ""
    employment_problems_past_30_days: int = 0
    current_status: str = ""
    school_contact_needed: bool = False
    previously_employed: bool = False
    former_work_termination_cause: str = ""
    reinstatement_help_needed: str = ""
    current_support_source: str = ""
    support_majority: bool = False
    dependents_count: int = 0
    occupational_problems_troubled_rating: int = 0
    interviewer_occupational_therapy_need_rating: int = 0
    client_misrepresentation: bool = False
    client_inability_understand: bool = False
    patient_resistance: bool = False
    comments: str = ""


@dataclass
class DrugAlcoholUsage:
    """Individual drug/alcohol usage record"""
    substance_name: str = ""
    times_used_past_30_days: int = 0
    lifetime_years_used: int = 0
    route_of_administration: int = 0


@dataclass
class AlcoholDrugStatus:
    """Alcohol/Drug section of ASI"""
    substances: Dict[str, DrugAlcoholUsage] = field(default_factory=lambda: {
        "Alcohol": DrugAlcoholUsage("Alcohol"),
        "Khat": DrugAlcoholUsage("Khat"),
        "Kuber": DrugAlcoholUsage("Kuber"),
        "Nicotine": DrugAlcoholUsage("Nicotine"),
        "Snuff": DrugAlcoholUsage("Snuff"),
        "Cannabis": DrugAlcoholUsage("Cannabis"),
        "Inhalants": DrugAlcoholUsage("Inhalants"),
        "Heroin": DrugAlcoholUsage("Heroin"),
        "Cocaine": DrugAlcoholUsage("Cocaine"),
        "Methadone": DrugAlcoholUsage("Methadone"),
        "Other_Opiates": DrugAlcoholUsage("Other Opiates"),
        "Barbiturates": DrugAlcoholUsage("Barbiturates"),
        "Other_Sedatives": DrugAlcoholUsage("Other Sedatives"),
        "Amphetamines": DrugAlcoholUsage("Amphetamines"),
        "Hallucinogens": DrugAlcoholUsage("Hallucinogens"),
        "Other": DrugAlcoholUsage("Other")
    })
    major_problem_substance: str = ""
    last_voluntary_abstinence_period: str = ""
    abstinence_ended_months_ago: int = 0
    alcohol_dts_count: int = 0
    drug_overdose_count: int = 0
    alcohol_treatment_count: int = 0
    drug_treatment_count: int = 0
    alcohol_problems_days: int = 0
    drug_problems_days: int = 0
    alcohol_problems_troubled_rating: int = 0
    drug_problems_troubled_rating: int = 0
    alcohol_treatment_importance_rating: int = 0
    drug_treatment_importance_rating: int = 0
    interviewer_alcohol_treatment_need_rating: int = 0
    interviewer_drug_treatment_need_rating: int = 0
    patient_misrepresentation: bool = False
    patient_inability_understand: bool = False
    patient_resistance: bool = False
    comments: str = ""


@dataclass
class LegalStatus:
    """Legal Status section of ASI"""
    prompted_by_criminal_justice_system: str = ""
    on_probation: str = ""
    number_of_arrests: int = 0
    last_incarceration_duration: str = ""
    incarceration_reason: str = ""
    awaiting_charges: str = ""
    reason_awaiting_charges: str = ""
    days_detained_past_30: int = 0
    illegal_activities_past_30_days: int = 0
    criminal_problem_severity: int = 0
    importance_of_legal_counsel: int = 0
    need_for_legal_services: int = 0
    client_misrepresented: bool = False
    client_does_not_understand: bool = False
    patient_resistant: bool = False
    comments: str = ""


@dataclass
class FamilySocialRelationships:
    """Family/Social Relationships section of ASI"""
    marital_status: str = ""
    marital_duration: str = ""
    satisfaction_marital: str = ""
    living_arrangements: str = ""
    living_duration: str = ""
    satisfaction_arrangements: str = ""
    live_with_alcohol: str = ""
    live_with_drugs: str = ""
    most_time_free_with: str = ""
    satisfaction_free_time: str = ""
    close_friends: int = 0
    mother_reciprocal: str = ""
    father_reciprocal: str = ""
    siblings_reciprocal: str = ""
    spouse_reciprocal: str = ""
    children_reciprocal: str = ""
    friends_reciprocal: str = ""
    conflict_mother: bool = False
    conflict_father: bool = False
    conflict_siblings: bool = False
    conflict_spouse: bool = False
    conflict_children: bool = False
    conflict_friends: bool = False
    conflict_neighbors: bool = False
    conflict_coworkers: bool = False
    emotional_abuse: bool = False
    physical_abuse: bool = False
    sexual_abuse: bool = False
    family_conflict_days: int = 0
    other_conflict_days: int = 0
    family_problems_troubled: int = 0
    social_problems_troubled: int = 0
    family_support_importance: int = 0
    social_support_importance: int = 0
    need_family_social_counseling: int = 0
    confidence_misrepresentation: bool = False
    confidence_understanding: bool = False
    confidence_resistance: bool = False
    comments: str = ""


@dataclass
class PsychiatricStatus:
    """Psychiatric Status of ASI"""
    treated_in_hospital: int = 0
    treated_outpatient: int = 0
    serious_depression: bool = False
    serious_anxiety: bool = False
    hallucinations: bool = False
    trouble_concentrating: bool = False
    serious_suicidal_thoughts: bool = False
    attempted_suicide: bool = False
    prescribed_medication: bool = False
    days_experienced: int = 0
    bothered_rating: int = 0
    treatment_importance: int = 0
    need_psychiatric_treatment: int = 0
    client_misrepresented: bool = False
    client_does_not_understand: bool = False
    patient_resistant: bool = False
    comments: str = ""


@dataclass
class FamilyHistory:
    """Family History of psychiatric/drinking/drug problems"""
    relative_drinking: str = ""
    relative_drug_use: str = ""
    relative_psych: str = ""
    mother_alc: str = ""
    mother_drug: str = ""
    mother_psych: str = ""
    father_alc: str = ""
    father_drug: str = ""
    father_psych: str = ""
    grandmother_alc: str = ""
    grandmother_drug: str = ""
    grandmother_psych: str = ""
    grandfather_alc: str = ""
    grandfather_drug: str = ""
    grandfather_psych: str = ""
    aunt_alc: str = ""
    aunt_drug: str = ""
    aunt_psych: str = ""
    uncle_alc: str = ""
    uncle_drug: str = ""
    uncle_psych: str = ""
    brothers_alc: str = ""
    brothers_drug: str = ""
    brothers_psych: str = ""
    sisters_alc: str = ""
    sisters_drug: str = ""
    sisters_psych: str = ""


# ===============================
# Master ASI Assessment
# ===============================

@dataclass
class ASIAssessment:
    """Complete ASI Assessment"""
    assessment_id: str = field(default_factory=lambda: f"ASI-{uuid.uuid4().hex[:8].upper()}")
    client_number: str = ""
    assessment_date: datetime = field(default_factory=datetime.now)

    general_information: GeneralInformation = field(default_factory=GeneralInformation)
    medical_status: MedicalStatus = field(default_factory=MedicalStatus)
    occupational_status: OccupationalStatus = field(default_factory=OccupationalStatus)
    alcohol_drug_status: AlcoholDrugStatus = field(default_factory=AlcoholDrugStatus)
    legal_status: LegalStatus = field(default_factory=LegalStatus)
    family_social: FamilySocialRelationships = field(default_factory=FamilySocialRelationships)
    psychiatric_status: PsychiatricStatus = field(default_factory=PsychiatricStatus)
    family_history: FamilyHistory = field(default_factory=FamilyHistory)

    is_complete: bool = False
    completed_sections: Dict[str, bool] = field(default_factory=lambda: {
        "general_information": False,
        "medical_status": False,
        "occupational_status": False,
        "alcohol_drug_status": False,
        "legal_status": False,
        "family_social": False,
        "psychiatric_status": False,
        "family_history": False
    })

    def to_dict(self):
        """Convert to dict, ignoring unexpected keys for backward compatibility."""
        def safe_dict(obj):
            return {f.name: getattr(obj, f.name) for f in fields(obj)}

        return {
            'assessment_id': self.assessment_id,
            'client_number': self.client_number,
            'assessment_date': self.assessment_date.isoformat() if self.assessment_date else None,
            'general_information': safe_dict(self.general_information),
            'medical_status': safe_dict(self.medical_status),
            'occupational_status': safe_dict(self.occupational_status),
            'alcohol_drug_status': safe_dict(self.alcohol_drug_status),
            'legal_status': safe_dict(self.legal_status),
            'family_social': safe_dict(self.family_social),
            'psychiatric_status': safe_dict(self.psychiatric_status),
            'family_history': safe_dict(self.family_history),
            'is_complete': self.is_complete,
            'completed_sections': self.completed_sections
        }

    @classmethod
    def from_dict(cls, data):
        """Load assessment safely, filtering unknown fields."""
        return cls(
            assessment_id=data.get('assessment_id', f"ASI-{uuid.uuid4().hex[:8].upper()}"),
            client_number=data.get('client_number', ''),
            assessment_date=datetime.fromisoformat(data['assessment_date']) if data.get('assessment_date') else datetime.now(),
            general_information=GeneralInformation(**filter_valid_fields(GeneralInformation, data.get('general_information', {}))),
            medical_status=MedicalStatus(**filter_valid_fields(MedicalStatus, data.get('medical_status', {}))),
            occupational_status=OccupationalStatus(**filter_valid_fields(OccupationalStatus, data.get('occupational_status', {}))),
            alcohol_drug_status=AlcoholDrugStatus(**filter_valid_fields(AlcoholDrugStatus, data.get('alcohol_drug_status', {}))),
            legal_status=LegalStatus(**filter_valid_fields(LegalStatus, data.get('legal_status', {}))),
            family_social=FamilySocialRelationships(**filter_valid_fields(FamilySocialRelationships, data.get('family_social', {}))),
            psychiatric_status=PsychiatricStatus(**filter_valid_fields(PsychiatricStatus, data.get('psychiatric_status', {}))),
            family_history=FamilyHistory(**filter_valid_fields(FamilyHistory, data.get('family_history', {}))),
            is_complete=data.get('is_complete', False),
            completed_sections=data.get('completed_sections', {})
        )

    def calculate_completion_percentage(self):
        total = len(self.completed_sections)
        completed = sum(1 for v in self.completed_sections.values() if v)
        return (completed / total) * 100

    def get_completion_status(self):
        percentage = self.calculate_completion_percentage()
        return f"{percentage:.2f}% completed"

