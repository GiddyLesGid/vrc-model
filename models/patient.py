from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, Any
import uuid

@dataclass
class EmergencyContact:
    """Emergency contact information"""
    relationship: str
    name: str = ""
    phone: str = ""

@dataclass
class DrugUsageHistory:
    """Drug usage history for admission form"""
    drug_name: str
    response: bool = False
    duration: str = ""
    
@dataclass
class Patient:
    """Complete patient model matching VRC admission form"""
    # Auto-generated fields
    client_number: str = field(default_factory=lambda: f"VRC-{uuid.uuid4().hex[:8].upper()}")
    date_created: datetime = field(default_factory=datetime.now)
    
    # Basic Information (Form fields)
    date_of_contact: Optional[datetime] = None
    client_name: str = ""
    gender: str = ""  # "Male" or "Female"
    age_in_years: int = 0
    date_of_birth: Optional[datetime] = None
    
    # Address Information
    county: str = ""
    sub_county: str = ""
    location: str = ""
    village: str = ""
    postal_address: str = ""
    client_phone: str = ""
    
    # Family Information
    father_name: str = ""
    father_status: str = ""  # "Living" or "Deceased"
    mother_name: str = ""
    mother_status: str = ""  # "Living" or "Deceased"
    siblings_count: int = 0
    birth_order_position: int = 0
    
    # Marital Status
    marital_status: str = ""  # "Married", "Single", "Divorced", "Separated", "Other"
    spouse_name: str = ""
    children_count: str = ""  # "None", "1-3", "4-6", "7-9", "10 or more"
    
    # Education and Employment
    education_level: str = ""  # "None", "Primary", "Secondary", "College", "under-graduate", "Post-graduate"
    occupation: str = ""
    is_driver: bool = False
    
    # Health Information
    has_health_issues: bool = False
    health_issues_description: str = ""
    health_issues_duration: str = ""
    contact_personal_doctor: bool = False
    doctor_name: str = ""
    doctor_phone: str = ""
    
    # Drug Use History
    main_drug_problem: DrugUsageHistory = field(default_factory=lambda: DrugUsageHistory(""))
    secondary_drug_problems: List[DrugUsageHistory] = field(default_factory=list)
    injecting_drug_use: bool = False
    drug_use_comments: str = ""
    
    # Treatment History
    previous_treatment: bool = False
    previous_treatment_type: str = ""  # "Psychiatric", "Rehabilitation Centre", "Half Way House", "Detox Centre", "Other"
    previous_rehabilitation_center: str = ""
    decided_to_quit_before: bool = False
    longest_sobriety_period: str = ""  # "Never", "1-7 Days", "2-4 Weeks", "1-3 Months", "3-6 Months"
    
    # Emergency Contacts
    emergency_contacts: List[EmergencyContact] = field(default_factory=list)
    
    # Financial and Treatment Information
    expected_duration_days: int = 30
    treatment_cost: float = 0.0
    amount_paid: float = 0.0
    payment_mode: str = ""  # "Cash", "Bank Transfer", "Mobile Money", "Cheque", "Credit Card", "Insurance"
    pocket_money_balance: float = 0.0
    
    # System fields
    status: str = "Active"  # "Active", "Discharged", "Transferred", "On Leave"
    admission_date: Optional[datetime] = None
    discharge_date: Optional[datetime] = None
    notes: str = ""
    
    def get_balance_owed(self) -> float:
        """Calculate balance owed"""
        return max(0, self.treatment_cost - self.amount_paid)
    
    def get_overpayment(self) -> float:
        """Calculate overpayment amount"""
        return max(0, self.amount_paid - self.treatment_cost)
    
    def is_payment_complete(self) -> bool:
        """Check if payment is complete"""
        return self.amount_paid >= self.treatment_cost
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert patient to dictionary for JSON serialization"""
        data = {}
        for key, value in self.__dict__.items():
            if isinstance(value, datetime):
                data[key] = value.isoformat() if value else None
            elif isinstance(value, list):
                if key == "emergency_contacts":
                    data[key] = [contact.__dict__ for contact in value]
                elif key == "secondary_drug_problems":
                    data[key] = [drug.__dict__ for drug in value]
                else:
                    data[key] = value
            elif hasattr(value, '__dict__'):
                data[key] = value.__dict__
            else:
                data[key] = value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Patient':
        """Create patient from dictionary"""
        # Handle datetime fields
        datetime_fields = ['date_created', 'date_of_contact', 'date_of_birth', 'admission_date', 'discharge_date']
        for field_name in datetime_fields:
            if field_name in data and data[field_name]:
                data[field_name] = datetime.fromisoformat(data[field_name])
        
        # Handle emergency contacts
        if 'emergency_contacts' in data:
            data['emergency_contacts'] = [EmergencyContact(**contact) for contact in data['emergency_contacts']]
        
        # Handle drug usage history
        if 'main_drug_problem' in data and isinstance(data['main_drug_problem'], dict):
            data['main_drug_problem'] = DrugUsageHistory(**data['main_drug_problem'])
        
        if 'secondary_drug_problems' in data:
            data['secondary_drug_problems'] = [DrugUsageHistory(**drug) for drug in data['secondary_drug_problems']]
        
        return cls(**data)
    
    def get_display_name(self) -> str:
        """Get formatted display name"""
        return f"{self.client_name} ({self.client_number})"
    
    def get_age_from_dob(self) -> int:
        """Calculate age from date of birth"""
        if self.date_of_birth:
            today = datetime.now()
            age = today.year - self.date_of_birth.year
            if today.month < self.date_of_birth.month or \
               (today.month == self.date_of_birth.month and today.day < self.date_of_birth.day):
                age -= 1
            return age
        return self.age_in_years

@dataclass
class PatientSession:
    """Patient session/visit record"""
    session_id: str = field(default_factory=lambda: f"SES-{uuid.uuid4().hex[:8].upper()}")
    client_number: str = ""
    session_date: datetime = field(default_factory=datetime.now)
    session_type: str = ""  # "Individual Therapy", "Group Therapy", "Medical Check", "Assessment", "Other"
    therapist_name: str = ""
    duration_minutes: int = 0
    notes: str = ""
    next_appointment: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert session to dictionary"""
        data = self.__dict__.copy()
        data['session_date'] = data['session_date'].isoformat()
        if data['next_appointment']:
            data['next_appointment'] = data['next_appointment'].isoformat()
        else:
            data['next_appointment'] = None
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PatientSession':
        """Create session from dictionary"""
        if 'session_date' in data:
            data['session_date'] = datetime.fromisoformat(data['session_date'])
        if 'next_appointment' in data and data['next_appointment']:
            data['next_appointment'] = datetime.fromisoformat(data['next_appointment'])
        return cls(**data)
