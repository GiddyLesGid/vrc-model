from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, Optional, List
import uuid

@dataclass
class SOAPNote:
    """SOAP (Subjective, Objective, Assessment, Plan) Note"""
    note_id: str = field(default_factory=lambda: f"SOAP-{uuid.uuid4().hex[:8].upper()}")
    client_number: str = ""
    date_created: datetime = field(default_factory=datetime.now)
    session_date: datetime = field(default_factory=datetime.now)
    
    # SOAP Components
    subjective: str = ""  # Patient's subjective report
    objective: str = ""   # Objective observations
    assessment: str = ""  # Clinical assessment
    plan: str = ""        # Treatment plan
    
    # Additional information
    clinician_name: str = ""
    session_duration_minutes: int = 0
    next_appointment: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert SOAP note to dictionary"""
        data = self.__dict__.copy()
        data['date_created'] = data['date_created'].isoformat()
        data['session_date'] = data['session_date'].isoformat()
        if data['next_appointment']:
            data['next_appointment'] = data['next_appointment'].isoformat()
        else:
            data['next_appointment'] = None
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SOAPNote':
        """Create SOAP note from dictionary"""
        data['date_created'] = datetime.fromisoformat(data['date_created'])
        data['session_date'] = datetime.fromisoformat(data['session_date'])
        if data['next_appointment']:
            data['next_appointment'] = datetime.fromisoformat(data['next_appointment'])
        return cls(**data)

@dataclass
class TreatmentGoal:
    """Individual treatment goal"""
    goal_id: str = field(default_factory=lambda: f"GOAL-{uuid.uuid4().hex[:8].upper()}")
    goal_text: str = ""
    target_date: Optional[datetime] = None
    status: str = "Active"  # "Active", "Achieved", "Modified", "Discontinued"
    progress_notes: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert goal to dictionary"""
        data = self.__dict__.copy()
        if data['target_date']:
            data['target_date'] = data['target_date'].isoformat()
        else:
            data['target_date'] = None
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TreatmentGoal':
        """Create goal from dictionary"""
        if data['target_date']:
            data['target_date'] = datetime.fromisoformat(data['target_date'])
        return cls(**data)

@dataclass
class IndividualTreatmentPlan:
    """Individual Treatment Plan (ITP)"""
    plan_id: str = field(default_factory=lambda: f"ITP-{uuid.uuid4().hex[:8].upper()}")
    client_number: str = ""
    created_date: datetime = field(default_factory=datetime.now)
    effective_date: datetime = field(default_factory=datetime.now)
    review_date: Optional[datetime] = None
    
    # Plan details
    primary_diagnosis: str = ""
    secondary_diagnosis: str = ""
    presenting_problems: List[str] = field(default_factory=list)
    
    # Treatment goals
    short_term_goals: List[TreatmentGoal] = field(default_factory=list)
    long_term_goals: List[TreatmentGoal] = field(default_factory=list)
    
    # Treatment modalities
    individual_therapy_frequency: str = ""
    group_therapy_frequency: str = ""
    family_therapy_needed: bool = False
    medical_management_needed: bool = False
    other_interventions: List[str] = field(default_factory=list)
    
    # Plan status
    status: str = "Active"  # "Active", "Completed", "Modified", "Discontinued"
    clinician_name: str = ""
    supervisor_approval: bool = False
    supervisor_name: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert treatment plan to dictionary"""
        data = {}
        for key, value in self.__dict__.items():
            if isinstance(value, datetime):
                data[key] = value.isoformat() if value else None
            elif isinstance(value, list):
                if key in ['short_term_goals', 'long_term_goals']:
                    data[key] = [goal.to_dict() for goal in value]
                else:
                    data[key] = value
            else:
                data[key] = value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'IndividualTreatmentPlan':
        """Create treatment plan from dictionary"""
        # Handle datetime fields
        datetime_fields = ['created_date', 'effective_date', 'review_date']
        for field in datetime_fields:
            if field in data and data[field]:
                data[field] = datetime.fromisoformat(data[field])
        
        # Handle goals
        if 'short_term_goals' in data:
            data['short_term_goals'] = [TreatmentGoal.from_dict(goal) for goal in data['short_term_goals']]
        
        if 'long_term_goals' in data:
            data['long_term_goals'] = [TreatmentGoal.from_dict(goal) for goal in data['long_term_goals']]
        
        return cls(**data)

@dataclass
class ProgressNote:
    """Clinical progress note"""
    note_id: str = field(default_factory=lambda: f"PROG-{uuid.uuid4().hex[:8].upper()}")
    client_number: str = ""
    date_created: datetime = field(default_factory=datetime.now)
    
    # Progress details
    session_type: str = ""  # "Individual", "Group", "Family", "Medical", "Other"
    progress_summary: str = ""
    goals_addressed: List[str] = field(default_factory=list)
    interventions_used: List[str] = field(default_factory=list)
    client_response: str = ""
    homework_assigned: str = ""
    
    # Clinical ratings (1-10 scale)
    motivation_level: int = 0
    participation_level: int = 0
    insight_level: int = 0
    
    clinician_name: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert progress note to dictionary"""
        data = self.__dict__.copy()
        data['date_created'] = data['date_created'].isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ProgressNote':
        """Create progress note from dictionary"""
        data['date_created'] = datetime.fromisoformat(data['date_created'])
        return cls(**data)

@dataclass
class DischargeNote:
    """Discharge planning and summary note"""
    discharge_id: str = field(default_factory=lambda: f"DISC-{uuid.uuid4().hex[:8].upper()}")
    client_number: str = ""
    discharge_date: datetime = field(default_factory=datetime.now)
    
    # Discharge details
    discharge_type: str = ""  # "Completed Treatment", "Against Medical Advice", "Administrative", "Transfer"
    discharge_reason: str = ""
    treatment_completion_status: str = ""
    
    # Treatment summary
    length_of_stay_days: int = 0
    goals_achieved: List[str] = field(default_factory=list)
    goals_partially_achieved: List[str] = field(default_factory=list)
    goals_not_achieved: List[str] = field(default_factory=list)
    
    # Aftercare planning
    aftercare_recommendations: List[str] = field(default_factory=list)
    referrals_made: List[str] = field(default_factory=list)
    follow_up_scheduled: bool = False
    follow_up_date: Optional[datetime] = None
    
    # Final assessment
    prognosis: str = ""
    risk_factors: List[str] = field(default_factory=list)
    protective_factors: List[str] = field(default_factory=list)
    
    clinician_name: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert discharge note to dictionary"""
        data = self.__dict__.copy()
        data['discharge_date'] = data['discharge_date'].isoformat()
        if data['follow_up_date']:
            data['follow_up_date'] = data['follow_up_date'].isoformat()
        else:
            data['follow_up_date'] = None
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DischargeNote':
        """Create discharge note from dictionary"""
        data['discharge_date'] = datetime.fromisoformat(data['discharge_date'])
        if data['follow_up_date']:
            data['follow_up_date'] = datetime.fromisoformat(data['follow_up_date'])
        return cls(**data)
