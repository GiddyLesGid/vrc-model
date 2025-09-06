from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
import uuid
import hashlib

@dataclass
class User:
    """User model for authentication and role management"""
    # Identifiers
    user_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    username: str = ""
    email: str = ""
    
    # Authentication
    password_hash: str = ""
    salt: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    
    # Personal Information
    first_name: str = ""
    last_name: str = ""
    
    # Role and Permissions
    role: str = "Staff"  # "Admin", "Manager", "Clinical", "Staff", "Viewer"
    permissions: List[str] = field(default_factory=list)
    
    # Status
    is_active: bool = True
    is_admin: bool = False
    
    # Session Management
    last_login: Optional[datetime] = None
    login_count: int = 0
    
    # System fields
    created_date: Optional[datetime] = None
    created_by: str = ""
    last_updated: Optional[datetime] = None
    
    def set_password(self, password: str):
        """Set user password with salt and hash"""
        self.password_hash = hashlib.sha256((password + self.salt).encode()).hexdigest()
    
    def verify_password(self, password: str) -> bool:
        """Verify user password"""
        return hashlib.sha256((password + self.salt).encode()).hexdigest() == self.password_hash
    
    def get_full_name(self) -> str:
        """Get user's full name"""
        return f"{self.first_name} {self.last_name}".strip()
    
    def has_permission(self, permission: str) -> bool:
        """Check if user has specific permission"""
        if self.is_admin or self.role == "Admin":
            return True
        return permission in self.permissions
    
    def add_permission(self, permission: str):
        """Add permission to user"""
        if permission not in self.permissions:
            self.permissions.append(permission)
    
    def remove_permission(self, permission: str):
        """Remove permission from user"""
        if permission in self.permissions:
            self.permissions.remove(permission)
    
    def update_login_info(self):
        """Update login information"""
        self.last_login = datetime.now()
        self.login_count += 1

# Permission constants
class Permissions:
    # Patient Management
    PATIENT_VIEW = "patient_view"
    PATIENT_CREATE = "patient_create"
    PATIENT_EDIT = "patient_edit"
    PATIENT_DELETE = "patient_delete"
    
    # Clinical Operations
    CLINICAL_VIEW = "clinical_view"
    CLINICAL_CREATE = "clinical_create"
    CLINICAL_EDIT = "clinical_edit"
    ASI_ASSESSMENT = "asi_assessment"
    
    # Staff Management
    STAFF_VIEW = "staff_view"
    STAFF_CREATE = "staff_create"
    STAFF_EDIT = "staff_edit"
    STAFF_DELETE = "staff_delete"
    
    # Inventory Management
    INVENTORY_VIEW = "inventory_view"
    INVENTORY_CREATE = "inventory_create"
    INVENTORY_EDIT = "inventory_edit"
    INVENTORY_STOCK = "inventory_stock"
    
    # Financial Management
    FINANCIAL_VIEW = "financial_view"
    FINANCIAL_CREATE = "financial_create"
    FINANCIAL_EDIT = "financial_edit"
    PAYMENT_RECORD = "payment_record"
    EXPENSE_RECORD = "expense_record"
    
    # Pocket Money Management
    POCKET_MONEY_VIEW = "pocket_money_view"
    POCKET_MONEY_MANAGE = "pocket_money_manage"
    
    # Reports and Analytics
    REPORTS_VIEW = "reports_view"
    REPORTS_EXPORT = "reports_export"
    
    # System Administration
    USER_MANAGEMENT = "user_management"
    SYSTEM_SETTINGS = "system_settings"
    BACKUP_RESTORE = "backup_restore"

# Role templates with default permissions
ROLE_PERMISSIONS = {
    "Admin": [
        # All permissions
        Permissions.PATIENT_VIEW, Permissions.PATIENT_CREATE, Permissions.PATIENT_EDIT, Permissions.PATIENT_DELETE,
        Permissions.CLINICAL_VIEW, Permissions.CLINICAL_CREATE, Permissions.CLINICAL_EDIT, Permissions.ASI_ASSESSMENT,
        Permissions.STAFF_VIEW, Permissions.STAFF_CREATE, Permissions.STAFF_EDIT, Permissions.STAFF_DELETE,
        Permissions.INVENTORY_VIEW, Permissions.INVENTORY_CREATE, Permissions.INVENTORY_EDIT, Permissions.INVENTORY_STOCK,
        Permissions.FINANCIAL_VIEW, Permissions.FINANCIAL_CREATE, Permissions.FINANCIAL_EDIT, 
        Permissions.PAYMENT_RECORD, Permissions.EXPENSE_RECORD,
        Permissions.POCKET_MONEY_VIEW, Permissions.POCKET_MONEY_MANAGE,
        Permissions.REPORTS_VIEW, Permissions.REPORTS_EXPORT,
        Permissions.USER_MANAGEMENT, Permissions.SYSTEM_SETTINGS, Permissions.BACKUP_RESTORE
    ],
    
    "Manager": [
        Permissions.PATIENT_VIEW, Permissions.PATIENT_CREATE, Permissions.PATIENT_EDIT,
        Permissions.CLINICAL_VIEW, Permissions.CLINICAL_CREATE, Permissions.CLINICAL_EDIT, Permissions.ASI_ASSESSMENT,
        Permissions.STAFF_VIEW, Permissions.STAFF_CREATE, Permissions.STAFF_EDIT,
        Permissions.INVENTORY_VIEW, Permissions.INVENTORY_CREATE, Permissions.INVENTORY_EDIT, Permissions.INVENTORY_STOCK,
        Permissions.FINANCIAL_VIEW, Permissions.FINANCIAL_CREATE, Permissions.FINANCIAL_EDIT,
        Permissions.PAYMENT_RECORD, Permissions.EXPENSE_RECORD,
        Permissions.POCKET_MONEY_VIEW, Permissions.POCKET_MONEY_MANAGE,
        Permissions.REPORTS_VIEW, Permissions.REPORTS_EXPORT
    ],
    
    "Clinical": [
        Permissions.PATIENT_VIEW, Permissions.PATIENT_CREATE, Permissions.PATIENT_EDIT,
        Permissions.CLINICAL_VIEW, Permissions.CLINICAL_CREATE, Permissions.CLINICAL_EDIT, Permissions.ASI_ASSESSMENT,
        Permissions.INVENTORY_VIEW,
        Permissions.POCKET_MONEY_VIEW,
        Permissions.REPORTS_VIEW
    ],
    
    "Staff": [
        Permissions.PATIENT_VIEW,
        Permissions.CLINICAL_VIEW,
        Permissions.INVENTORY_VIEW,
        Permissions.POCKET_MONEY_VIEW,
        Permissions.REPORTS_VIEW
    ],
    
    "Viewer": [
        Permissions.PATIENT_VIEW,
        Permissions.CLINICAL_VIEW,
        Permissions.REPORTS_VIEW
    ]
}

def create_user_with_role(username: str, password: str, role: str, first_name: str = "", last_name: str = "", email: str = "") -> User:
    """Create a new user with specified role and default permissions"""
    user = User(
        username=username,
        email=email,
        first_name=first_name,
        last_name=last_name,
        role=role,
        permissions=ROLE_PERMISSIONS.get(role, []),
        is_admin=(role == "Admin"),
        created_date=datetime.now()
    )
    user.set_password(password)
    return user