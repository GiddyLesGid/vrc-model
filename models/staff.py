from dataclasses import dataclass, field
from datetime import datetime, date
from typing import List, Optional
import uuid

@dataclass
class StaffLeave:
    """Staff leave record"""
    leave_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    leave_type: str = ""  # "Annual", "Sick", "Maternity", "Compassionate", "Study", "Other"
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    days_requested: int = 0
    reason: str = ""
    status: str = "Pending"  # "Pending", "Approved", "Rejected"
    approved_by: str = ""
    created_date: Optional[datetime] = None

@dataclass
class StaffQualification:
    """Staff qualification/certification record"""
    qualification_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    qualification_type: str = ""  # "Degree", "Diploma", "Certificate", "License", "Training"
    institution: str = ""
    qualification_name: str = ""
    year_obtained: int = 0
    expiry_date: Optional[date] = None  # For licenses/certifications
    document_path: str = ""  # Path to uploaded document

@dataclass
class Staff:
    """Staff member model"""
    # Identifiers
    staff_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    employee_number: str = ""
    
    # Personal Information
    first_name: str = ""
    last_name: str = ""
    middle_name: str = ""
    date_of_birth: Optional[date] = None
    gender: str = ""  # "Male", "Female", "Other"
    phone_number: str = ""
    email_address: str = ""
    national_id: str = ""
    
    # Address Information
    physical_address: str = ""
    postal_address: str = ""
    next_of_kin_name: str = ""
    next_of_kin_phone: str = ""
    next_of_kin_relationship: str = ""
    
    # Employment Information
    position: str = ""
    department: str = ""  # "Clinical", "Administration", "Support", "Management", "Security", "Kitchen"
    employment_type: str = ""  # "Full-time", "Part-time", "Contract", "Casual", "Volunteer"
    hire_date: Optional[date] = None
    contract_end_date: Optional[date] = None
    
    # Salary and Benefits
    basic_salary: float = 0.0
    allowances: float = 0.0  # Total allowances (transport, house, etc.)
    total_salary: float = 0.0
    pay_frequency: str = "Monthly"  # "Weekly", "Bi-weekly", "Monthly"
    bank_name: str = ""
    bank_account: str = ""
    
    # Role and Permissions
    role: str = "Staff"  # "Admin", "Manager", "Supervisor", "Staff", "Volunteer"
    permissions: List[str] = field(default_factory=list)  # List of permission codes
    access_level: str = "Basic"  # "Full", "Limited", "Basic", "Read-only"
    
    # Work Schedule
    work_schedule: str = ""  # "Monday-Friday 8-5", "Shifts", "On-call", etc.
    shift_pattern: str = ""  # "Day", "Night", "Rotating"
    
    # Leave Information
    annual_leave_entitlement: int = 21  # Days per year
    annual_leave_taken: int = 0
    annual_leave_balance: int = 21
    sick_leave_taken: int = 0
    leave_records: List[StaffLeave] = field(default_factory=list)
    
    # Qualifications and Training
    qualifications: List[StaffQualification] = field(default_factory=list)
    training_records: List[str] = field(default_factory=list)  # Training completed
    
    # Employment Status
    status: str = "Active"  # "Active", "Inactive", "Suspended", "Terminated", "Resigned"
    termination_date: Optional[date] = None
    termination_reason: str = ""
    
    # System fields
    created_date: Optional[datetime] = None
    last_updated: Optional[datetime] = None
    notes: str = ""
    
    def get_full_name(self) -> str:
        """Get full name"""
        middle = f" {self.middle_name}" if self.middle_name else ""
        return f"{self.first_name}{middle} {self.last_name}".strip()
    
    def get_annual_leave_balance(self) -> int:
        """Calculate annual leave balance"""
        return max(0, self.annual_leave_entitlement - self.annual_leave_taken)
    
    def calculate_gross_salary(self) -> float:
        """Calculate gross salary including allowances"""
        return self.basic_salary + self.allowances
    
    def has_permission(self, permission: str) -> bool:
        """Check if staff has specific permission"""
        return permission in self.permissions or self.role == "Admin"
    
    def is_active(self) -> bool:
        """Check if staff is active"""
        return self.status == "Active"