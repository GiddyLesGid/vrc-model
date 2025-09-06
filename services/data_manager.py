import json
import os
import csv
from datetime import datetime, timedelta, date
from typing import List, Dict, Any, Optional

# Optional MySQL/MariaDB support
try:
    import mysql.connector  # type: ignore
    _HAS_MYSQL = True
except Exception:
    _HAS_MYSQL = False

from models.patient import Patient, PatientSession
from models.assessment import ASIAssessment
from models.clinical import SOAPNote, IndividualTreatmentPlan, ProgressNote, DischargeNote
from models.staff import Staff, StaffLeave, StaffQualification
from models.inventory import InventoryItem, InventoryTransaction, StockOrder
from models.financial import PaymentRecord, ExpenseRecord, IncomeRecord, PocketMoneyTransaction
from models.user import User


class DataManager:
    """
    Central data management class.
    Primary storage: JSON files (unchanged).
    Optional: sync Patients to MariaDB when use_db=True and mysql-connector is available.
    """

    def __init__(
        self,
        data_dir: str = "data",
        use_db: bool = False,
        db_config: Optional[Dict[str, Any]] = None,
    ):
        # JSON file paths (unchanged)
        self.data_dir = data_dir
        self.patients_file = os.path.join(data_dir, "patients.json")
        self.assessments_file = os.path.join(data_dir, "assessments.json")
        self.sessions_file = os.path.join(data_dir, "sessions.json")
        self.soap_notes_file = os.path.join(data_dir, "soap_notes.json")
        self.treatment_plans_file = os.path.join(data_dir, "treatment_plans.json")
        self.progress_notes_file = os.path.join(data_dir, "progress_notes.json")
        self.discharge_notes_file = os.path.join(data_dir, "discharge_notes.json")
        self.activities_file = os.path.join(data_dir, "activities.json")

        # New data files
        self.staff_file = os.path.join(data_dir, "staff.json")
        self.inventory_file = os.path.join(data_dir, "inventory.json")
        self.payment_records_file = os.path.join(data_dir, "payment_records.json")
        self.expense_records_file = os.path.join(data_dir, "expense_records.json")
        self.income_records_file = os.path.join(data_dir, "income_records.json")
        self.pocket_money_file = os.path.join(data_dir, "pocket_money_transactions.json")
        self.users_file = os.path.join(data_dir, "users.json")

        # Ensure data directory exists
        os.makedirs(data_dir, exist_ok=True)

        # DB config
        self.use_db = bool(use_db) and _HAS_MYSQL
        self.db_config = db_config or {
            "host": os.getenv("VRC_DB_HOST", "localhost"),
            "user": os.getenv("VRC_DB_USER", "vrc_user"),
            "password": os.getenv("VRC_DB_PASS", "your_password"),
            "database": os.getenv("VRC_DB_NAME", "vrc_db"),
        }

        # If DB requested but driver missing, disable gracefully
        if use_db and not _HAS_MYSQL:
            print("mysql-connector not installed; continuing with JSON only.")
            self.use_db = False

        # Create tables if DB enabled
        if self.use_db:
            self._ensure_db_schema()

    # --------------------------
    # JSON helpers
    # --------------------------
    def _load_json_file(self, filepath: str) -> List[Dict[str, Any]]:
        """Load data from JSON file"""
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        return []

    def _save_json_file(self, filepath: str, data: List[Dict[str, Any]]) -> bool:
        """Save data to JSON file"""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except IOError:
            return False

    def _log_activity(self, activity: str):
        """Log system activity"""
        activities = self._load_json_file(self.activities_file)
        activities.append({
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "activity": activity
        })
        # Keep only last 100 activities
        activities = activities[-100:]
        self._save_json_file(self.activities_file, activities)

    # --------------------------
    # DB helpers (patients only for now)
    # --------------------------
    def _get_db_connection(self):
        if not self.use_db:
            return None
        try:
            return mysql.connector.connect(**self.db_config)
        except Exception as e:
            print(f"DB connection error: {e}")
            return None

    def _ensure_db_schema(self):
        """Create minimal patients table if it doesn't exist."""
        conn = self._get_db_connection()
        if not conn:
            return
        try:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS patients (
                    client_number VARCHAR(64) PRIMARY KEY,
                    client_name    VARCHAR(255),
                    gender         VARCHAR(32),
                    age_in_years   INT,
                    status         VARCHAR(64),
                    admission_date DATETIME NULL,
                    date_created   DATETIME NULL,
                    last_updated   DATETIME NULL
                )
            """)
            conn.commit()
        except Exception as e:
            print(f"DB schema error: {e}")
        finally:
            try:
                cur.close()
                conn.close()
            except Exception:
                pass

    def _upsert_patient_db(self, patient: Patient) -> bool:
        """Insert or update a patient in DB (minimal columns)."""
        conn = self._get_db_connection()
        if not conn:
            return False
        try:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO patients (client_number, client_name, gender, age_in_years, status, admission_date, date_created, last_updated)
                VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
                ON DUPLICATE KEY UPDATE
                    client_name=VALUES(client_name),
                    gender=VALUES(gender),
                    age_in_years=VALUES(age_in_years),
                    status=VALUES(status),
                    admission_date=VALUES(admission_date),
                    last_updated=NOW()
            """, (
                getattr(patient, "client_number", None),
                getattr(patient, "client_name", None),
                getattr(patient, "gender", None),
                getattr(patient, "age_in_years", None),
                getattr(patient, "status", None),
                patient.admission_date.strftime("%Y-%m-%d %H:%M:%S") if getattr(patient, "admission_date", None) else None,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ))
            conn.commit()
            return True
        except Exception as e:
            print(f"DB upsert patient error: {e}")
            return False
        finally:
            try:
                cur.close()
                conn.close()
            except Exception:
                pass

    def _load_patients_from_db(self) -> List[Patient]:
        """Load patients from DB (minimal fields)."""
        conn = self._get_db_connection()
        if not conn:
            return []
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT client_number, client_name, gender, age_in_years, status, admission_date FROM patients")
            rows = cur.fetchall()
            patients: List[Patient] = []
            for r in rows:
                # Build a minimal dict Patient.from_dict can accept
                d: Dict[str, Any] = {
                    "client_number": r.get("client_number"),
                    "client_name": r.get("client_name"),
                    "gender": r.get("gender"),
                    "age_in_years": r.get("age_in_years"),
                    "status": r.get("status"),
                }
                adm = r.get("admission_date")
                if adm:
                    # keep as ISO to match your JSON style
                    if isinstance(adm, datetime):
                        d["admission_date"] = adm.isoformat()
                    else:
                        # string/date -> best effort
                        d["admission_date"] = str(adm)
                patients.append(Patient.from_dict(d))
            return patients
        except Exception as e:
            print(f"DB load patients error: {e}")
            return []
        finally:
            try:
                cur.close()
                conn.close()
            except Exception:
                pass

    # --------------------------
    # Patient Management
    # --------------------------
    def save_patient(self, patient: Patient) -> bool:
        """Save patient to JSON; if DB enabled, also upsert to DB."""
        patients = self._load_json_file(self.patients_file)
        patient_dict = patient.to_dict()

        # Update existing patient or add new one
        updated = False
        for i, existing_patient in enumerate(patients):
            if existing_patient.get('client_number') == patient.client_number:
                patients[i] = patient_dict
                updated = True
                break

        if not updated:
            patients.append(patient_dict)

        success = self._save_json_file(self.patients_file, patients)
        if success:
            action = "Updated" if updated else "Added"
            self._log_activity(f"{action} patient: {patient.client_name} ({patient.client_number})")

            # DB sync (best-effort, won't fail the JSON save)
            if self.use_db:
                self._upsert_patient_db(patient)

        return success

    def get_patient(self, client_number: str) -> Optional[Patient]:
        """Get patient by client number (JSON primary; DB fallback if enabled)."""
        # JSON first
        patients = self._load_json_file(self.patients_file)
        for patient_data in patients:
            if patient_data.get('client_number') == client_number:
                return Patient.from_dict(patient_data)

        # Fallback to DB if enabled
        if self.use_db:
            db_patients = self._load_patients_from_db()
            for p in db_patients:
                if p.client_number == client_number:
                    return p
        return None

    def get_all_patients(self) -> List[Patient]:
        """Get all patients (JSON primary; DB fallback if JSON empty)."""
        patients_json = self._load_json_file(self.patients_file)
        if patients_json:
            return [Patient.from_dict(patient_data) for patient_data in patients_json]

        if self.use_db:
            return self._load_patients_from_db()

        return []

    # Compatibility shim for code calling `load_patients()`
    def load_patients(self) -> List[Patient]:
        """Alias to keep pages expecting data_manager.load_patients() working."""
        return self.get_all_patients()

    def search_patients(self, search_term: str) -> List[Patient]:
        """Search patients by name or client number"""
        patients = self.get_all_patients()
        search_term = (search_term or "").lower()
        return [
            patient for patient in patients
            if (patient.client_name and search_term in patient.client_name.lower()) or
               (patient.client_number and search_term in patient.client_number.lower())
        ]

    def delete_patient(self, client_number: str) -> bool:
        """Soft-delete patient in JSON (mark as Deleted)."""
        patients = self._load_json_file(self.patients_file)
        for patient_data in patients:
            if patient_data.get('client_number') == client_number:
                patient_data['status'] = 'Deleted'
                success = self._save_json_file(self.patients_file, patients)
                if success:
                    self._log_activity(f"Deleted patient: {client_number}")
                return success
        return False

    # --------------------------
    # Assessment Management
    # --------------------------
    def save_assessment(self, assessment: ASIAssessment) -> bool:
        """Save ASI assessment"""
        assessments = self._load_json_file(self.assessments_file)
        assessment_dict = assessment.to_dict()

        # Update existing assessment or add new one
        updated = False
        for i, existing_assessment in enumerate(assessments):
            if existing_assessment.get('assessment_id') == assessment.assessment_id:
                assessments[i] = assessment_dict
                updated = True
                break

        if not updated:
            assessments.append(assessment_dict)

        success = self._save_json_file(self.assessments_file, assessments)
        if success:
            action = "Updated" if updated else "Created"
            self._log_activity(f"{action} ASI assessment: {assessment.assessment_id}")
        return success

    def get_assessment(self, assessment_id: str) -> Optional[ASIAssessment]:
        """Get assessment by ID"""
        assessments = self._load_json_file(self.assessments_file)
        for assessment_data in assessments:
            if assessment_data.get('assessment_id') == assessment_id:
                return ASIAssessment.from_dict(assessment_data)
        return None

    def get_patient_assessments(self, client_number: str) -> List[ASIAssessment]:
        """Get all assessments for a patient"""
        assessments = self._load_json_file(self.assessments_file)
        patient_assessments = []
        for assessment_data in assessments:
            if assessment_data.get('client_number') == client_number:
                patient_assessments.append(ASIAssessment.from_dict(assessment_data))
        return sorted(patient_assessments, key=lambda x: x.assessment_date, reverse=True)

    # --------------------------
    # Session Management
    # --------------------------
    def save_session(self, session: PatientSession) -> bool:
        """Save patient session"""
        sessions = self._load_json_file(self.sessions_file)
        session_dict = session.to_dict()

        # Update existing session or add new one
        updated = False
        for i, existing_session in enumerate(sessions):
            if existing_session.get('session_id') == session.session_id:
                sessions[i] = session_dict
                updated = True
                break

        if not updated:
            sessions.append(session_dict)

        success = self._save_json_file(self.sessions_file, sessions)
        if success:
            action = "Updated" if updated else "Created"
            self._log_activity(f"{action} session: {session.session_id}")
        return success

    def get_patient_sessions(self, client_number: str) -> List[PatientSession]:
        """Get all sessions for a patient"""
        sessions = self._load_json_file(self.sessions_file)
        patient_sessions = []
        for session_data in sessions:
            if session_data.get('client_number') == client_number:
                patient_sessions.append(PatientSession.from_dict(session_data))
        return sorted(patient_sessions, key=lambda x: x.session_date, reverse=True)

    # --------------------------
    # Clinical Notes Management
    # --------------------------
    def save_soap_note(self, soap_note: SOAPNote) -> bool:
        """Save SOAP note"""
        notes = self._load_json_file(self.soap_notes_file)
        note_dict = soap_note.to_dict()

        # Update existing note or add new one
        updated = False
        for i, existing_note in enumerate(notes):
            if existing_note.get('note_id') == soap_note.note_id:
                notes[i] = note_dict
                updated = True
                break

        if not updated:
            notes.append(note_dict)

        success = self._save_json_file(self.soap_notes_file, notes)
        if success:
            action = "Updated" if updated else "Created"
            self._log_activity(f"{action} SOAP note: {soap_note.note_id}")
        return success

    def get_patient_soap_notes(self, client_number: str) -> List[SOAPNote]:
        """Get all SOAP notes for a patient"""
        notes = self._load_json_file(self.soap_notes_file)
        patient_notes = []
        for note_data in notes:
            if note_data.get('client_number') == client_number:
                patient_notes.append(SOAPNote.from_dict(note_data))
        return sorted(patient_notes, key=lambda x: x.session_date, reverse=True)

    def save_treatment_plan(self, plan: IndividualTreatmentPlan) -> bool:
        """Save treatment plan"""
        plans = self._load_json_file(self.treatment_plans_file)
        plan_dict = plan.to_dict()

        # Update existing plan or add new one
        updated = False
        for i, existing_plan in enumerate(plans):
            if existing_plan.get('plan_id') == plan.plan_id:
                plans[i] = plan_dict
                updated = True
                break

        if not updated:
            plans.append(plan_dict)

        success = self._save_json_file(self.treatment_plans_file, plans)
        if success:
            action = "Updated" if updated else "Created"
            self._log_activity(f"{action} treatment plan: {plan.plan_id}")
        return success

    def get_patient_treatment_plans(self, client_number: str) -> List[IndividualTreatmentPlan]:
        """Get all treatment plans for a patient"""
        plans = self._load_json_file(self.treatment_plans_file)
        patient_plans = []
        for plan_data in plans:
            if plan_data.get('client_number') == client_number:
                patient_plans.append(IndividualTreatmentPlan.from_dict(plan_data))
        return sorted(patient_plans, key=lambda x: x.created_date, reverse=True)

    # --------------------------
    # Statistics and Reporting
    # --------------------------
    def get_statistics(self) -> Dict[str, Any]:
        """Get system statistics"""
        patients = self.get_all_patients()
        active_patients = [p for p in patients if p.status == "Active"]

        assessments = self._load_json_file(self.assessments_file)
        completed_assessments = [a for a in assessments if a.get('is_complete', False)]

        # Monthly admissions (current month)
        current_month = datetime.now().replace(day=1)
        monthly_admissions = [
            p for p in patients
            if getattr(p, "admission_date", None) and getattr(p, "admission_date") >= current_month
        ]

        return {
            "total_patients": len(patients),
            "active_patients": len(active_patients),
            "completed_assessments": len(completed_assessments),
            "monthly_admissions": len(monthly_admissions)
        }

    def get_recent_activities(self, limit: int = 10) -> List[Dict[str, str]]:
        """Get recent system activities"""
        activities = self._load_json_file(self.activities_file)
        return activities[-limit:] if activities else []

    def get_last_backup_date(self) -> str:
        """Get last backup date (placeholder for future implementation)"""
        return datetime.now().strftime("%Y-%m-%d")
    def load_activities(self) -> List[Dict[str, str]]:
        """Load recent activities from activities.json"""
        return self._load_json_file(self.activities_file)

    # --------------------------
    # Data Export
    # --------------------------
    def export_patients_to_csv(self, filepath: str) -> bool:
        """Export patients to CSV"""
        try:
            patients = self.get_all_patients()
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                if not patients:
                    return True

                fieldnames = list(patients[0].to_dict().keys())
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                writer.writeheader()
                for patient in patients:
                    writer.writerow(patient.to_dict())

            self._log_activity(f"Exported {len(patients)} patients to CSV")
            return True
        except Exception:
            return False

    def backup_data(self, backup_dir: str) -> bool:
        """Create a backup of all data files"""
        try:
            os.makedirs(backup_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            # Copy all JSON files to backup directory
            for filename in os.listdir(self.data_dir):
                if filename.endswith('.json'):
                    src = os.path.join(self.data_dir, filename)
                    dst = os.path.join(backup_dir, f"{timestamp}_{filename}")
                    with open(src, 'r', encoding='utf-8') as src_file:
                        with open(dst, 'w', encoding='utf-8') as dst_file:
                            dst_file.write(src_file.read())

            self._log_activity(f"Data backup created: {timestamp}")
            return True
        except Exception:
            return False

    # --------------------------
    # Staff Management (JSON only for now)
    # --------------------------
    def load_staff(self) -> List[Staff]:
        """Load all staff members"""
        data = self._load_json_file(self.staff_file)
        staff_list = []
        for item in data:
            try:
                # Convert date strings back to date objects
                if item.get('date_of_birth'):
                    item['date_of_birth'] = datetime.strptime(item['date_of_birth'], '%Y-%m-%d').date()
                if item.get('hire_date'):
                    item['hire_date'] = datetime.strptime(item['hire_date'], '%Y-%m-%d').date()
                if item.get('contract_end_date'):
                    item['contract_end_date'] = datetime.strptime(item['contract_end_date'], '%Y-%m-%d').date()
                if item.get('termination_date'):
                    item['termination_date'] = datetime.strptime(item['termination_date'], '%Y-%m-%d').date()
                if item.get('created_date'):
                    item['created_date'] = datetime.strptime(item['created_date'], '%Y-%m-%d %H:%M:%S')
                if item.get('last_updated'):
                    item['last_updated'] = datetime.strptime(item['last_updated'], '%Y-%m-%d %H:%M:%S')

                staff = Staff(**item)
                staff_list.append(staff)
            except (ValueError, TypeError):
                continue
        return staff_list

    def save_staff(self, staff: Staff) -> bool:
        """Save a staff member"""
        staff_list = self.load_staff()

        # Check if staff already exists (update) or new (add)
        existing_index = -1
        for i, existing_staff in enumerate(staff_list):
            if existing_staff.staff_id == staff.staff_id:
                existing_index = i
                break

        # Convert dates to strings for JSON serialization
        staff_dict = staff.__dict__.copy()
        date_fields = ['date_of_birth', 'hire_date', 'contract_end_date', 'termination_date']
        datetime_fields = ['created_date', 'last_updated']

        for field in date_fields:
            if staff_dict.get(field) and isinstance(staff_dict[field], (date, datetime)):
                staff_dict[field] = staff_dict[field].strftime('%Y-%m-%d')

        for field in datetime_fields:
            if staff_dict.get(field) and isinstance(staff_dict[field], datetime):
                staff_dict[field] = staff_dict[field].strftime('%Y-%m-%d %H:%M:%S')

        if existing_index >= 0:
            # Update existing staff
            staff_list[existing_index] = staff
            data = [s.__dict__ for s in staff_list]
            # Convert dates in the list
            for item in data:
                for field in date_fields:
                    if item.get(field) and hasattr(item[field], 'strftime'):
                        item[field] = item[field].strftime('%Y-%m-%d')
                for field in datetime_fields:
                    if item.get(field) and hasattr(item[field], 'strftime'):
                        item[field] = item[field].strftime('%Y-%m-%d %H:%M:%S')
        else:
            # Add new staff
            data = self._load_json_file(self.staff_file)
            data.append(staff_dict)

        return self._save_json_file(self.staff_file, data)

    # --------------------------
    # Inventory Management (JSON only for now)
    # --------------------------
    def load_inventory(self) -> List[InventoryItem]:
        """Load all inventory items"""
        data = self._load_json_file(self.inventory_file)
        inventory_list = []
        for item in data:
            try:
                # Convert date strings back to datetime objects
                if item.get('last_stock_in'):
                    item['last_stock_in'] = datetime.strptime(item['last_stock_in'], '%Y-%m-%d %H:%M:%S')
                if item.get('last_stock_out'):
                    item['last_stock_out'] = datetime.strptime(item['last_stock_out'], '%Y-%m-%d %H:%M:%S')
                if item.get('last_updated'):
                    item['last_updated'] = datetime.strptime(item['last_updated'], '%Y-%m-%d %H:%M:%S')
                if item.get('created_date'):
                    item['created_date'] = datetime.strptime(item['created_date'], '%Y-%m-%d %H:%M:%S')

                inventory_item = InventoryItem(**item)
                inventory_list.append(inventory_item)
            except (ValueError, TypeError):
                continue
        return inventory_list

    def save_inventory_item(self, item: InventoryItem) -> bool:
        """Save an inventory item"""
        inventory_list = self.load_inventory()

        # Check if item already exists
        existing_index = -1
        for i, existing_item in enumerate(inventory_list):
            if existing_item.item_id == item.item_id:
                existing_index = i
                break

        # Convert dates to strings for JSON serialization
        item_dict = item.__dict__.copy()
        datetime_fields = ['last_stock_in', 'last_stock_out', 'last_updated', 'created_date']

        for field in datetime_fields:
            if item_dict.get(field) and isinstance(item_dict[field], datetime):
                item_dict[field] = item_dict[field].strftime('%Y-%m-%d %H:%M:%S')

        if existing_index >= 0:
            # Update existing item
            inventory_list[existing_index] = item
            data = [i.__dict__ for i in inventory_list]
            # Convert dates in the list
            for data_item in data:
                for field in datetime_fields:
                    if data_item.get(field) and hasattr(data_item[field], 'strftime'):
                        data_item[field] = data_item[field].strftime('%Y-%m-%d %H:%M:%S')
        else:
            # Add new item
            data = self._load_json_file(self.inventory_file)
            data.append(item_dict)

        return self._save_json_file(self.inventory_file, data)

    def delete_inventory_item(self, item_id: str) -> bool:
        """Soft-delete an inventory item by setting a flag."""
        inventory_list_dicts = self._load_json_file(self.inventory_file)
        
        found = False
        for item_data in inventory_list_dicts:
            if item_data.get('item_id') == item_id:
                item_data['is_deleted'] = True
                found = True
                break

        if found:
            success = self._save_json_file(self.inventory_file, inventory_list_dicts)
            if success:
                self._log_activity(f"Soft-deleted inventory item: {item_id}")
            return success
        return False

    # --------------------------
    # Financial Management (JSON only for now)
    # --------------------------
    def load_payment_records(self) -> List[PaymentRecord]:
        """Load all payment records"""
        data = self._load_json_file(self.payment_records_file)
        payment_list = []
        for item in data:
            try:
                # Convert date strings back to date/datetime objects
                if item.get('payment_date'):
                    item['payment_date'] = datetime.strptime(item['payment_date'], '%Y-%m-%d').date()
                if item.get('created_date'):
                    item['created_date'] = datetime.strptime(item['created_date'], '%Y-%m-%d %H:%M:%S')

                payment = PaymentRecord(**item)
                payment_list.append(payment)
            except (ValueError, TypeError):
                continue
        return payment_list

    def save_payment_record(self, payment: PaymentRecord) -> bool:
        """Save a payment record"""
        data = self._load_json_file(self.payment_records_file)

        # Convert dates to strings for JSON serialization
        payment_dict = payment.__dict__.copy()
        if payment_dict.get('payment_date'):
            payment_dict['payment_date'] = payment_dict['payment_date'].strftime('%Y-%m-%d')
        if payment_dict.get('created_date'):
            payment_dict['created_date'] = payment_dict['created_date'].strftime('%Y-%m-%d %H:%M:%S')

        data.append(payment_dict)
        return self._save_json_file(self.payment_records_file, data)

    def load_expense_records(self) -> List[ExpenseRecord]:
        """Load all expense records"""
        data = self._load_json_file(self.expense_records_file)
        expense_list = []
        for item in data:
            try:
                # Convert date strings back to date/datetime objects
                if item.get('expense_date'):
                    item['expense_date'] = datetime.strptime(item['expense_date'], '%Y-%m-%d').date()
                if item.get('created_date'):
                    item['created_date'] = datetime.strptime(item['created_date'], '%Y-%m-%d %H:%M:%S')

                expense = ExpenseRecord(**item)
                expense_list.append(expense)
            except (ValueError, TypeError):
                continue
        return expense_list

    def save_expense_record(self, expense: ExpenseRecord) -> bool:
        """Save an expense record"""
        data = self._load_json_file(self.expense_records_file)

        # Convert dates to strings for JSON serialization
        expense_dict = expense.__dict__.copy()
        if expense_dict.get('expense_date'):
            expense_dict['expense_date'] = expense_dict['expense_date'].strftime('%Y-%m-%d')
        if expense_dict.get('created_date'):
            expense_dict['created_date'] = expense_dict['created_date'].strftime('%Y-%m-%d %H:%M:%S')

        data.append(expense_dict)
        return self._save_json_file(self.expense_records_file, data)

    def load_income_records(self) -> List[IncomeRecord]:
        """Load all income records"""
        data = self._load_json_file(self.income_records_file)
        income_list = []
        for item in data:
            try:
                # Convert date strings back to date/datetime objects
                if item.get('income_date'):
                    item['income_date'] = datetime.strptime(item['income_date'], '%Y-%m-%d').date()
                if item.get('created_date'):
                    item['created_date'] = datetime.strptime(item['created_date'], '%Y-%m-%d %H:%M:%S')

                income = IncomeRecord(**item)
                income_list.append(income)
            except (ValueError, TypeError):
                continue
        return income_list

    def save_income_record(self, income: IncomeRecord) -> bool:
        """Save an income record"""
        data = self._load_json_file(self.income_records_file)

        # Convert dates to strings for JSON serialization
        income_dict = income.__dict__.copy()
        if income_dict.get('income_date'):
            income_dict['income_date'] = income_dict['income_date'].strftime('%Y-%m-%d')
        if income_dict.get('created_date'):
            income_dict['created_date'] = income_dict['created_date'].strftime('%Y-%m-%d %H:%M:%S')

        data.append(income_dict)
        return self._save_json_file(self.income_records_file, data)

    def load_pocket_money_transactions(self) -> List[PocketMoneyTransaction]:
        """Load all pocket money transactions"""
        data = self._load_json_file(self.pocket_money_file)
        transaction_list = []
        for item in data:
            try:
                # Convert date strings back to datetime objects
                if item.get('transaction_date'):
                    item['transaction_date'] = datetime.strptime(item['transaction_date'], '%Y-%m-%d %H:%M:%S')

                transaction = PocketMoneyTransaction(**item)
                transaction_list.append(transaction)
            except (ValueError, TypeError):
                continue
        return transaction_list

    def save_pocket_money_transaction(self, transaction: PocketMoneyTransaction) -> bool:
        """Save a pocket money transaction"""
        data = self._load_json_file(self.pocket_money_file)

        # Convert dates to strings for JSON serialization
        transaction_dict = transaction.__dict__.copy()
        if transaction_dict.get('transaction_date'):
            transaction_dict['transaction_date'] = transaction_dict['transaction_date'].strftime('%Y-%m-%d %H:%M:%S')

        data.append(transaction_dict)
        return self._save_json_file(self.pocket_money_file, data)

    # --------------------------
    # User Management (JSON only for now)
    # --------------------------
    def load_users(self) -> List[User]:
        """Load all users"""
        data = self._load_json_file(self.users_file)
        user_list = []
        for item in data:
            try:
                # Convert date strings back to datetime objects
                if item.get('last_login'):
                    item['last_login'] = datetime.strptime(item['last_login'], '%Y-%m-%d %H:%M:%S')
                if item.get('created_date'):
                    item['created_date'] = datetime.strptime(item['created_date'], '%Y-%m-%d %H:%M:%S')
                if item.get('last_updated'):
                    item['last_updated'] = datetime.strptime(item['last_updated'], '%Y-%m-%d %H:%M:%S')

                user = User(**item)
                user_list.append(user)
            except (ValueError, TypeError):
                continue
        return user_list

    def save_user(self, user: User) -> bool:
        """Save a user"""
        user_list = self.load_users()
    
        # Check if user already exists
        existing_index = -1
        for i, existing_user in enumerate(user_list):
            if existing_user.user_id == user.user_id:
                existing_index = i
                break

        # Convert dates to strings for JSON serialization
        user_dict = user.__dict__.copy()
        datetime_fields = ['last_login', 'created_date', 'last_updated']

        for field in datetime_fields:
            if user_dict.get(field):
                user_dict[field] = user_dict[field].strftime('%Y-%m-%d %H:%M:%S')

        if existing_index >= 0:
            # Update existing user
            user_list[existing_index] = user
            data = [u.__dict__ for u in user_list]
            # Convert dates in the list
            for data_item in data:
                for field in datetime_fields:
                    if data_item.get(field) and hasattr(data_item[field], 'strftime'):
                        data_item[field] = data_item[field].strftime('%Y-%m-%d %H:%M:%S')
        else:
            # Add new user
            data = self._load_json_file(self.users_file)
            data.append(user_dict)

        return self._save_json_file(self.users_file, data)

    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """Authenticate user login"""
        users = self.load_users()
        for user in users:
            if user.username == username and user.is_active:
                if user.verify_password(password):
                    user.update_login_info()
                    self.save_user(user)
                    return user
        return None

