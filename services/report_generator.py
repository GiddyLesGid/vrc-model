import json
import csv
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from models.patient import Patient
from models.assessment import ASIAssessment
from services.data_manager import DataManager

class ReportGenerator:
    """Generate various reports from the system data"""
    
    def __init__(self, data_manager: DataManager):
        self.data_manager = data_manager
    
    def generate_patient_summary_report(self) -> Dict[str, Any]:
        """Generate comprehensive patient summary report"""
        patients = self.data_manager.get_all_patients()
        active_patients = [p for p in patients if p.status == "Active"]
        
        # Basic statistics
        total_patients = len(patients)
        active_count = len(active_patients)
        
        # Gender distribution
        male_count = len([p for p in patients if p.gender == "Male"])
        female_count = len([p for p in patients if p.gender == "Female"])
        
        # Age groups
        age_groups = {"18-25": 0, "26-35": 0, "36-45": 0, "46-55": 0, "56+": 0}
        for patient in patients:
            age = patient.get_age_from_dob() or patient.age_in_years
            if 18 <= age <= 25:
                age_groups["18-25"] += 1
            elif 26 <= age <= 35:
                age_groups["26-35"] += 1
            elif 36 <= age <= 45:
                age_groups["36-45"] += 1
            elif 46 <= age <= 55:
                age_groups["46-55"] += 1
            else:
                age_groups["56+"] += 1
        
        # Primary substances
        substances = {}
        for patient in patients:
            if hasattr(patient.main_drug_problem, 'drug_name') and patient.main_drug_problem.drug_name:
                substance = patient.main_drug_problem.drug_name
                substances[substance] = substances.get(substance, 0) + 1
        
        # Education levels
        education_levels = {}
        for patient in patients:
            if patient.education_level:
                education_levels[patient.education_level] = education_levels.get(patient.education_level, 0) + 1
        
        return {
            "report_date": datetime.now().isoformat(),
            "report_type": "Patient Summary",
            "basic_statistics": {
                "total_patients": total_patients,
                "active_patients": active_count,
                "discharged_patients": total_patients - active_count,
                "male_patients": male_count,
                "female_patients": female_count
            },
            "age_distribution": age_groups,
            "substance_abuse_patterns": substances,
            "education_levels": education_levels
        }
    
    def generate_admission_trends_report(self, months: int = 12) -> Dict[str, Any]:
        """Generate admission trends report for specified months"""
        patients = self.data_manager.get_all_patients()
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=months * 30)
        
        # Monthly admissions
        monthly_data = {}
        for i in range(months):
            month_start = start_date + timedelta(days=i * 30)
            month_end = month_start + timedelta(days=30)
            month_key = month_start.strftime("%Y-%m")
            
            monthly_admissions = [
                p for p in patients 
                if p.admission_date and month_start <= p.admission_date < month_end
            ]
            
            monthly_data[month_key] = {
                "admissions": len(monthly_admissions),
                "male_admissions": len([p for p in monthly_admissions if p.gender == "Male"]),
                "female_admissions": len([p for p in monthly_admissions if p.gender == "Female"])
            }
        
        return {
            "report_date": datetime.now().isoformat(),
            "report_type": "Admission Trends",
            "period_months": months,
            "monthly_data": monthly_data
        }
    
    def generate_treatment_outcomes_report(self) -> Dict[str, Any]:
        """Generate treatment outcomes report"""
        patients = self.data_manager.get_all_patients()
        assessments_data = self.data_manager._load_json_file(self.data_manager.assessments_file)
        
        # Treatment completion rates
        completed_treatment = len([p for p in patients if p.status == "Discharged"])
        ongoing_treatment = len([p for p in patients if p.status == "Active"])
        
        # Assessment completion rates
        total_assessments = len(assessments_data)
        completed_assessments = len([a for a in assessments_data if a.get('is_complete', False)])
        
        # Average length of stay
        discharged_patients = [p for p in patients if p.status == "Discharged" and p.admission_date and p.discharge_date]
        if discharged_patients:
            total_days = sum([
                (p.discharge_date - p.admission_date).days 
                for p in discharged_patients
            ])
            average_stay = total_days / len(discharged_patients)
        else:
            average_stay = 0
        
        return {
            "report_date": datetime.now().isoformat(),
            "report_type": "Treatment Outcomes",
            "treatment_status": {
                "completed_treatment": completed_treatment,
                "ongoing_treatment": ongoing_treatment,
                "completion_rate_percent": (completed_treatment / len(patients) * 100) if patients else 0
            },
            "assessment_completion": {
                "total_assessments": total_assessments,
                "completed_assessments": completed_assessments,
                "completion_rate_percent": (completed_assessments / total_assessments * 100) if total_assessments else 0
            },
            "average_length_of_stay_days": round(average_stay, 1)
        }
    
    def generate_financial_summary_report(self) -> Dict[str, Any]:
        """Generate basic financial summary (placeholder for future implementation)"""
        patients = self.data_manager.get_all_patients()
        active_patients = [p for p in patients if p.status == "Active"]
        
        # This is a basic structure - would need payment tracking implementation
        return {
            "report_date": datetime.now().isoformat(),
            "report_type": "Financial Summary",
            "active_patients": len(active_patients),
            "note": "Full financial tracking requires payment system implementation"
        }
    
    def export_report_to_csv(self, report_data: Dict[str, Any], filepath: str) -> bool:
        """Export report to CSV format"""
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Write report header
                writer.writerow([f"Report: {report_data['report_type']}"])
                writer.writerow([f"Generated: {report_data['report_date']}"])
                writer.writerow([])
                
                # Write report content based on type
                if report_data['report_type'] == 'Patient Summary':
                    self._write_patient_summary_csv(writer, report_data)
                elif report_data['report_type'] == 'Admission Trends':
                    self._write_admission_trends_csv(writer, report_data)
                elif report_data['report_type'] == 'Treatment Outcomes':
                    self._write_treatment_outcomes_csv(writer, report_data)
                
            return True
        except Exception:
            return False
    
    def _write_patient_summary_csv(self, writer, data):
        """Write patient summary data to CSV"""
        writer.writerow(["Basic Statistics"])
        for key, value in data['basic_statistics'].items():
            writer.writerow([key.replace('_', ' ').title(), value])
        
        writer.writerow([])
        writer.writerow(["Age Distribution"])
        for age_group, count in data['age_distribution'].items():
            writer.writerow([age_group, count])
        
        writer.writerow([])
        writer.writerow(["Substance Abuse Patterns"])
        for substance, count in data['substance_abuse_patterns'].items():
            writer.writerow([substance, count])
    
    def _write_admission_trends_csv(self, writer, data):
        """Write admission trends data to CSV"""
        writer.writerow(["Month", "Total Admissions", "Male Admissions", "Female Admissions"])
        for month, month_data in data['monthly_data'].items():
            writer.writerow([
                month, 
                month_data['admissions'], 
                month_data['male_admissions'], 
                month_data['female_admissions']
            ])
    
    def _write_treatment_outcomes_csv(self, writer, data):
        """Write treatment outcomes data to CSV"""
        writer.writerow(["Treatment Status"])
        for key, value in data['treatment_status'].items():
            writer.writerow([key.replace('_', ' ').title(), value])
        
        writer.writerow([])
        writer.writerow(["Assessment Completion"])
        for key, value in data['assessment_completion'].items():
            writer.writerow([key.replace('_', ' ').title(), value])
        
        writer.writerow([])
        writer.writerow(["Average Length of Stay (Days)", data['average_length_of_stay_days']])
    
    def get_patient_detailed_report(self, client_number: str) -> Optional[Dict[str, Any]]:
        """Generate detailed report for a specific patient"""
        patient = self.data_manager.get_patient(client_number)
        if not patient:
            return None
        
        assessments = self.data_manager.get_patient_assessments(client_number)
        sessions = self.data_manager.get_patient_sessions(client_number)
        soap_notes = self.data_manager.get_patient_soap_notes(client_number)
        treatment_plans = self.data_manager.get_patient_treatment_plans(client_number)
        
        return {
            "report_date": datetime.now().isoformat(),
            "report_type": "Patient Detailed Report",
            "patient_info": patient.to_dict(),
            "assessments_count": len(assessments),
            "sessions_count": len(sessions),
            "soap_notes_count": len(soap_notes),
            "treatment_plans_count": len(treatment_plans),
            "latest_assessment": assessments[0].to_dict() if assessments else None,
            "latest_session": sessions[0].to_dict() if sessions else None
        }
