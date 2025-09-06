# Victory Rehabilitation Centre - Desktop Application Conversion Guide

## Overview
This guide provides detailed instructions for converting the Victory Rehabilitation Centre Management System from a Streamlit web application to a standalone desktop application using PyQt5/PySide6.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Installation Instructions](#installation-instructions)
3. [Conversion Process](#conversion-process)
4. [Database Migration](#database-migration)
5. [GUI Framework Setup](#gui-framework-setup)
6. [Application Structure](#application-structure)
7. [Deployment](#deployment)
8. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements
- **Operating System**: Ubuntu 18.04+ (recommended), Windows 10+, or macOS 10.14+
- **Python**: 3.8 or higher
- **RAM**: Minimum 4GB, recommended 8GB
- **Storage**: 2GB free space
- **Database**: MariaDB 10.4+ (for production deployment)

### Required Skills
- Basic Python programming knowledge
- Familiarity with desktop application concepts
- Understanding of database operations
- Command line interface usage

## Installation Instructions

### 1. Python Environment Setup

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip python3-venv

# Create virtual environment
python3 -m venv vrc_desktop
source vrc_desktop/bin/activate

# Windows
python -m venv vrc_desktop
vrc_desktop\Scripts\activate
```

### 2. Install Required Packages

```bash
# Core GUI Framework (choose one)
pip install PyQt5 PyQt5-tools
# OR
pip install PySide6

# Additional dependencies
pip install pandas sqlite3 python-dateutil
pip install mariadb-connector-python  # For MariaDB integration
pip install pillow  # For image handling
pip install cryptography  # For secure authentication
```

### 3. Download and Extract System Files

1. Download all files from this project
2. Extract to a directory (e.g., `/home/user/vrc_desktop/`)
3. Ensure all Python files and the `data/` directory are present

## Conversion Process

### Phase 1: Data Layer Migration

#### 1.1 Database Schema Setup (MariaDB)

```sql
-- Create database
CREATE DATABASE vrc_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Create user
CREATE USER 'vrc_user'@'localhost' IDENTIFIED BY 'secure_password';
GRANT ALL PRIVILEGES ON vrc_management.* TO 'vrc_user'@'localhost';
FLUSH PRIVILEGES;

-- Use database
USE vrc_management;

-- Create tables (execute these in order)
```

#### 1.2 Create Table Schemas

```sql
-- Users table
CREATE TABLE users (
    user_id VARCHAR(36) PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100),
    password_hash VARCHAR(255) NOT NULL,
    salt VARCHAR(8) NOT NULL,
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    role VARCHAR(20) DEFAULT 'Staff',
    permissions TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    is_admin BOOLEAN DEFAULT FALSE,
    last_login DATETIME,
    login_count INT DEFAULT 0,
    created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(36),
    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Patients table
CREATE TABLE patients (
    patient_id VARCHAR(36) PRIMARY KEY,
    registration_number VARCHAR(20) UNIQUE,
    first_name VARCHAR(50) NOT NULL,
    middle_name VARCHAR(50),
    last_name VARCHAR(50) NOT NULL,
    date_of_birth DATE,
    age INT,
    gender VARCHAR(10),
    phone_number VARCHAR(20),
    email VARCHAR(100),
    address TEXT,
    next_of_kin_name VARCHAR(100),
    next_of_kin_phone VARCHAR(20),
    next_of_kin_relationship VARCHAR(50),
    emergency_contact_name VARCHAR(100),
    emergency_contact_phone VARCHAR(20),
    admission_date DATE,
    admission_time TIME,
    source_of_referral VARCHAR(100),
    primary_substance VARCHAR(50),
    secondary_substance VARCHAR(50),
    treatment_history TEXT,
    medical_history TEXT,
    mental_health_history TEXT,
    legal_issues TEXT,
    employment_status VARCHAR(50),
    education_level VARCHAR(50),
    marital_status VARCHAR(20),
    children_count INT DEFAULT 0,
    housing_situation VARCHAR(100),
    financial_situation VARCHAR(100),
    insurance_provider VARCHAR(100),
    insurance_policy_number VARCHAR(50),
    status VARCHAR(20) DEFAULT 'Active',
    notes TEXT,
    created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Staff table
CREATE TABLE staff (
    staff_id VARCHAR(36) PRIMARY KEY,
    employee_number VARCHAR(20) UNIQUE,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    date_of_birth DATE,
    phone_number VARCHAR(20),
    email VARCHAR(100),
    address TEXT,
    position VARCHAR(100),
    department VARCHAR(100),
    hire_date DATE,
    salary DECIMAL(10,2),
    employment_type VARCHAR(20),
    status VARCHAR(20) DEFAULT 'Active',
    supervisor_id VARCHAR(36),
    qualifications TEXT,
    certifications TEXT,
    emergency_contact_name VARCHAR(100),
    emergency_contact_phone VARCHAR(20),
    created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (supervisor_id) REFERENCES staff(staff_id)
);

-- Continue with other tables as needed...
```

#### 1.3 Data Migration Script

Create `migrate_data.py`:

```python
#!/usr/bin/env python3
"""
Data migration script from JSON files to MariaDB
"""

import json
import mariadb
import sys
from datetime import datetime
from pathlib import Path

class DataMigrator:
    def __init__(self, db_config):
        self.db_config = db_config
        self.connection = None
    
    def connect(self):
        try:
            self.connection = mariadb.connect(**self.db_config)
            print("Connected to MariaDB successfully")
        except mariadb.Error as e:
            print(f"Error connecting to MariaDB: {e}")
            sys.exit(1)
    
    def migrate_json_to_db(self):
        """Migrate all JSON data to database"""
        data_dir = Path("data")
        
        # Migrate users
        self.migrate_users(data_dir / "users.json")
        
        # Migrate patients
        self.migrate_patients(data_dir / "patients.json")
        
        # Migrate staff
        self.migrate_staff(data_dir / "staff.json")
        
        # Continue with other tables...
    
    def migrate_users(self, file_path):
        if not file_path.exists():
            print(f"File {file_path} not found")
            return
        
        with open(file_path, 'r') as f:
            users = json.load(f)
        
        cursor = self.connection.cursor()
        
        for user in users:
            try:
                cursor.execute("""
                    INSERT INTO users (user_id, username, email, password_hash, salt,
                                     first_name, last_name, role, permissions, is_active,
                                     is_admin, last_login, login_count, created_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    user.get('user_id'),
                    user.get('username'),
                    user.get('email'),
                    user.get('password_hash'),
                    user.get('salt'),
                    user.get('first_name'),
                    user.get('last_name'),
                    user.get('role'),
                    json.dumps(user.get('permissions', [])),
                    user.get('is_active', True),
                    user.get('is_admin', False),
                    user.get('last_login'),
                    user.get('login_count', 0),
                    user.get('created_date')
                ))
                
                print(f"Migrated user: {user.get('username')}")
                
            except mariadb.Error as e:
                print(f"Error migrating user {user.get('username')}: {e}")
        
        self.connection.commit()
        cursor.close()

# Usage
if __name__ == "__main__":
    db_config = {
        'user': 'vrc_user',
        'password': 'secure_password',
        'host': 'localhost',
        'database': 'vrc_management'
    }
    
    migrator = DataMigrator(db_config)
    migrator.connect()
    migrator.migrate_json_to_db()
```

### Phase 2: GUI Framework Implementation

#### 2.1 Main Application Structure

Create `desktop_app.py`:

```python
#!/usr/bin/env python3
"""
Victory Rehabilitation Centre - Desktop Application
Main application entry point
"""

import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QStackedWidget
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon

from gui.login_window import LoginWindow
from gui.main_window import MainWindow
from database.db_manager import DatabaseManager

class VRCApplication(QApplication):
    def __init__(self, argv):
        super().__init__(argv)
        
        # Set application properties
        self.setApplicationName("Victory Rehabilitation Centre")
        self.setApplicationVersion("1.0")
        self.setOrganizationName("Victory Rehabilitation Centre")
        
        # Initialize database
        self.db_manager = DatabaseManager()
        
        # Create main widget stack
        self.widget_stack = QStackedWidget()
        
        # Create windows
        self.login_window = LoginWindow(self.db_manager)
        self.main_window = None
        
        # Setup connections
        self.login_window.login_successful.connect(self.show_main_window)
        
        # Show login window
        self.widget_stack.addWidget(self.login_window)
        self.widget_stack.show()
    
    def show_main_window(self, user):
        """Show main application window after successful login"""
        if self.main_window:
            self.widget_stack.removeWidget(self.main_window)
        
        self.main_window = MainWindow(self.db_manager, user)
        self.main_window.logout_requested.connect(self.show_login_window)
        
        self.widget_stack.addWidget(self.main_window)
        self.widget_stack.setCurrentWidget(self.main_window)
    
    def show_login_window(self):
        """Return to login window"""
        self.widget_stack.setCurrentWidget(self.login_window)
        self.login_window.clear_form()

def main():
    app = VRCApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    # Apply custom stylesheet
    with open('styles/application.qss', 'r') as f:
        app.setStyleSheet(f.read())
    
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
```

#### 2.2 Database Manager for Desktop

Create `database/db_manager.py`:

```python
"""
Database manager for desktop application
"""

import mariadb
from typing import List, Optional
from models.user import User
from models.patient import Patient

class DatabaseManager:
    def __init__(self):
        self.config = {
            'user': 'vrc_user',
            'password': 'secure_password',
            'host': 'localhost',
            'database': 'vrc_management'
        }
        self.connection = None
    
    def connect(self):
        """Establish database connection"""
        try:
            self.connection = mariadb.connect(**self.config)
            return True
        except mariadb.Error as e:
            print(f"Database connection error: {e}")
            return False
    
    def disconnect(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
    
    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """Authenticate user login"""
        if not self.connection:
            self.connect()
        
        cursor = self.connection.cursor()
        
        try:
            cursor.execute("""
                SELECT user_id, username, email, password_hash, salt, first_name,
                       last_name, role, permissions, is_active, is_admin
                FROM users 
                WHERE username = ? AND is_active = TRUE
            """, (username,))
            
            result = cursor.fetchone()
            
            if result:
                user = User(
                    user_id=result[0],
                    username=result[1],
                    email=result[2],
                    password_hash=result[3],
                    salt=result[4],
                    first_name=result[5],
                    last_name=result[6],
                    role=result[7],
                    permissions=json.loads(result[8]) if result[8] else [],
                    is_active=result[9],
                    is_admin=result[10]
                )
                
                if user.verify_password(password):
                    # Update login info
                    cursor.execute("""
                        UPDATE users 
                        SET last_login = NOW(), login_count = login_count + 1
                        WHERE user_id = ?
                    """, (user.user_id,))
                    self.connection.commit()
                    
                    return user
            
            return None
            
        except mariadb.Error as e:
            print(f"Authentication error: {e}")
            return None
        finally:
            cursor.close()
    
    def get_all_patients(self) -> List[Patient]:
        """Get all patients from database"""
        # Implementation here
        pass

    # Add more methods as needed...
```

#### 2.3 GUI Components

Create the GUI directory structure:

```
gui/
├── __init__.py
├── login_window.py
├── main_window.py
├── patient/
│   ├── __init__.py
│   ├── patient_list_widget.py
│   ├── patient_form_widget.py
│   └── patient_detail_widget.py
├── staff/
│   ├── __init__.py
│   ├── staff_list_widget.py
│   └── staff_form_widget.py
├── financial/
│   ├── __init__.py
│   ├── payment_widget.py
│   └── expense_widget.py
└── common/
    ├── __init__.py
    ├── base_widget.py
    └── dialogs.py
```

### Phase 3: Application Styling

#### 3.1 Create Stylesheet

Create `styles/application.qss`:

```css
/* Victory Rehabilitation Centre Application Stylesheet */

/* Main colors: Green #228B22, Deep Blue #003366, Indigo #4B0082 */

QMainWindow {
    background-color: #f5f5f5;
    color: #333;
}

/* Header styling */
QLabel#header {
    background-color: #003366;
    color: white;
    font-size: 24px;
    font-weight: bold;
    padding: 15px;
    border-radius: 5px;
}

/* Button styling */
QPushButton {
    background-color: #228B22;
    color: white;
    border: none;
    padding: 10px 20px;
    border-radius: 5px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #1F7A1F;
}

QPushButton:pressed {
    background-color: #1A6B1A;
}

QPushButton:disabled {
    background-color: #cccccc;
    color: #666666;
}

/* Form styling */
QLineEdit, QTextEdit, QComboBox {
    border: 2px solid #ddd;
    border-radius: 5px;
    padding: 8px;
    font-size: 14px;
}

QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
    border-color: #228B22;
}

/* Table styling */
QTableWidget {
    gridline-color: #ddd;
    background-color: white;
    alternate-background-color: #f9f9f9;
}

QTableWidget::item {
    padding: 8px;
}

QTableWidget::item:selected {
    background-color: #228B22;
    color: white;
}

/* Tab styling */
QTabWidget::pane {
    border: 1px solid #ddd;
    background-color: white;
}

QTabBar::tab {
    background-color: #f0f0f0;
    padding: 8px 16px;
    margin-right: 2px;
}

QTabBar::tab:selected {
    background-color: #228B22;
    color: white;
}

/* Status bar */
QStatusBar {
    background-color: #003366;
    color: white;
    padding: 5px;
}
```

### Phase 4: Application Building and Deployment

#### 4.1 Create Build Script

Create `build_desktop.py`:

```python
#!/usr/bin/env python3
"""
Build script for desktop application
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def build_application():
    """Build the desktop application"""
    
    print("Building Victory Rehabilitation Centre Desktop Application...")
    
    # Clean previous builds
    if os.path.exists("dist"):
        shutil.rmtree("dist")
    if os.path.exists("build"):
        shutil.rmtree("build")
    
    # PyInstaller command
    cmd = [
        "pyinstaller",
        "--onedir",
        "--windowed",
        "--name", "VRC_Management",
        "--icon", "assets/icon.ico",
        "--add-data", "styles:styles",
        "--add-data", "assets:assets",
        "--hidden-import", "mariadb",
        "desktop_app.py"
    ]
    
    try:
        subprocess.run(cmd, check=True)
        print("Build completed successfully!")
        print("Application available in: dist/VRC_Management/")
        
    except subprocess.CalledProcessError as e:
        print(f"Build failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    build_application()
```

#### 4.2 Installation Script

Create `install.sh` (Linux) or `install.bat` (Windows):

```bash
#!/bin/bash
# install.sh - Linux installation script

echo "Installing Victory Rehabilitation Centre Management System..."

# Check Python version
python3 --version || { echo "Python 3.8+ required"; exit 1; }

# Install system dependencies
sudo apt update
sudo apt install python3-pip python3-venv mariadb-server

# Create application directory
sudo mkdir -p /opt/vrc_management
sudo cp -r . /opt/vrc_management/
sudo chown -R $USER:$USER /opt/vrc_management

# Setup database
sudo mysql -e "CREATE DATABASE IF NOT EXISTS vrc_management;"
sudo mysql -e "CREATE USER IF NOT EXISTS 'vrc_user'@'localhost' IDENTIFIED BY 'secure_password';"
sudo mysql -e "GRANT ALL PRIVILEGES ON vrc_management.* TO 'vrc_user'@'localhost';"

# Create desktop shortcut
cat > ~/Desktop/VRC_Management.desktop << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Victory Rehabilitation Centre
Comment=Rehabilitation Centre Management System
Exec=/opt/vrc_management/dist/VRC_Management/VRC_Management
Icon=/opt/vrc_management/assets/icon.png
Terminal=false
Categories=Office;
EOF

chmod +x ~/Desktop/VRC_Management.desktop

echo "Installation completed!"
echo "Launch from desktop or run: /opt/vrc_management/dist/VRC_Management/VRC_Management"
```

## Database Migration

### Complete Migration Process

1. **Backup Current Data**:
   ```bash
   # Create backup of JSON files
   tar -czf vrc_backup_$(date +%Y%m%d).tar.gz data/
   ```

2. **Run Migration Script**:
   ```bash
   python3 migrate_data.py
   ```

3. **Verify Migration**:
   ```sql
   -- Check record counts
   SELECT 'users' as table_name, COUNT(*) as count FROM users
   UNION ALL
   SELECT 'patients', COUNT(*) FROM patients
   UNION ALL
   SELECT 'staff', COUNT(*) FROM staff;
   ```

## GUI Framework Setup

### PyQt5 Implementation Example

```python
# Example patient management widget
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *

class PatientListWidget(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Search bar
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search patients...")
        search_button = QPushButton("Search")
        search_button.clicked.connect(self.search_patients)
        
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(search_button)
        
        # Patient table
        self.patient_table = QTableWidget()
        self.patient_table.setColumnCount(6)
        self.patient_table.setHorizontalHeaderLabels([
            "ID", "Name", "Age", "Gender", "Status", "Admission Date"
        ])
        
        # Buttons
        button_layout = QHBoxLayout()
        add_button = QPushButton("Add Patient")
        edit_button = QPushButton("Edit")
        view_button = QPushButton("View Details")
        
        add_button.clicked.connect(self.add_patient)
        edit_button.clicked.connect(self.edit_patient)
        view_button.clicked.connect(self.view_patient)
        
        button_layout.addWidget(add_button)
        button_layout.addWidget(edit_button)
        button_layout.addWidget(view_button)
        
        # Layout assembly
        layout.addLayout(search_layout)
        layout.addWidget(self.patient_table)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
        # Load initial data
        self.load_patients()
    
    def load_patients(self):
        """Load patients into table"""
        patients = self.db_manager.get_all_patients()
        
        self.patient_table.setRowCount(len(patients))
        
        for row, patient in enumerate(patients):
            self.patient_table.setItem(row, 0, QTableWidgetItem(patient.patient_id))
            self.patient_table.setItem(row, 1, QTableWidgetItem(patient.get_full_name()))
            self.patient_table.setItem(row, 2, QTableWidgetItem(str(patient.age)))
            self.patient_table.setItem(row, 3, QTableWidgetItem(patient.gender))
            self.patient_table.setItem(row, 4, QTableWidgetItem(patient.status))
            self.patient_table.setItem(row, 5, QTableWidgetItem(
                patient.admission_date.strftime('%Y-%m-%d') if patient.admission_date else ''
            ))
```

## Deployment

### Creating Installer Package

#### For Ubuntu (Debian Package)

Create `debian/` directory structure:

```
debian/
├── control
├── postinst
├── prerm
└── postrm
```

`debian/control`:
```
Package: vrc-management
Version: 1.0
Section: office
Priority: optional
Architecture: amd64
Depends: python3 (>= 3.8), mariadb-server
Maintainer: Victory Rehabilitation Centre <admin@vrc.com>
Description: Victory Rehabilitation Centre Management System
 Comprehensive management system for rehabilitation centers
 including patient management, staff administration, and
 financial tracking capabilities.
```

Build package:
```bash
dpkg-deb --build . vrc-management-1.0.deb
```

#### For Windows (NSIS Installer)

Create `installer.nsi`:
```nsis
!define APPNAME "Victory Rehabilitation Centre"
!define COMPANYNAME "Victory Rehabilitation Centre"
!define DESCRIPTION "Rehabilitation Centre Management System"
!define VERSIONMAJOR 1
!define VERSIONMINOR 0

Name "${APPNAME}"
OutFile "VRC_Management_Setup.exe"
InstallDir "$PROGRAMFILES\${APPNAME}"

Page directory
Page instfiles

Section ""
    SetOutPath $INSTDIR
    File /r "dist\VRC_Management\*"
    
    # Create shortcuts
    CreateDirectory "$SMPROGRAMS\${APPNAME}"
    CreateShortCut "$SMPROGRAMS\${APPNAME}\${APPNAME}.lnk" "$INSTDIR\VRC_Management.exe"
    CreateShortCut "$DESKTOP\${APPNAME}.lnk" "$INSTDIR\VRC_Management.exe"
    
    # Registry entries
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}" "DisplayName" "${APPNAME}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}" "UninstallString" "$INSTDIR\uninstall.exe"
    
    WriteUninstaller "$INSTDIR\uninstall.exe"
SectionEnd

Section "Uninstall"
    Delete "$INSTDIR\*.*"
    RMDir /r "$INSTDIR"
    Delete "$SMPROGRAMS\${APPNAME}\*.*"
    RMDir "$SMPROGRAMS\${APPNAME}"
    Delete "$DESKTOP\${APPNAME}.lnk"
    DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}"
SectionEnd
```

## Troubleshooting

### Common Issues and Solutions

#### 1. Database Connection Issues
```python
# Test database connection
import mariadb

try:
    conn = mariadb.connect(
        user='vrc_user',
        password='secure_password',
        host='localhost',
        database='vrc_management'
    )
    print("Database connection successful!")
    conn.close()
except mariadb.Error as e:
    print(f"Error: {e}")
```

#### 2. PyQt5 Import Errors
```bash
# Ubuntu
sudo apt install python3-pyqt5 python3-pyqt5-dev

# Or via pip
pip install PyQt5 PyQt5-tools
```

#### 3. Missing Dependencies
```bash
# Install all required packages
pip install -r requirements.txt
```

#### 4. Permission Issues
```bash
# Fix file permissions
chmod +x desktop_app.py
chmod +x install.sh
```

### Performance Optimization

1. **Database Indexing**:
   ```sql
   CREATE INDEX idx_patients_status ON patients(status);
   CREATE INDEX idx_patients_admission_date ON patients(admission_date);
   CREATE INDEX idx_staff_department ON staff(department);
   ```

2. **Memory Management**:
   - Implement pagination for large datasets
   - Use database cursors for large queries
   - Cache frequently accessed data

3. **GUI Optimization**:
   - Use lazy loading for widgets
   - Implement virtual tables for large datasets
   - Optimize image loading and caching

## Support and Maintenance

### Regular Maintenance Tasks

1. **Database Backup**:
   ```bash
   # Daily backup script
   #!/bin/bash
   mysqldump -u vrc_user -p vrc_management > backup_$(date +%Y%m%d).sql
   ```

2. **Log Rotation**:
   ```bash
   # Setup logrotate for application logs
   /var/log/vrc_management/*.log {
       daily
       rotate 30
       compress
       missingok
   }
   ```

3. **Update Procedures**:
   - Regular security updates
   - Database schema migrations
   - Feature updates and bug fixes

### Contact Information

For technical support and assistance:
- Email: support@vrc.com
- Phone: +123-456-7890
- Documentation: https://docs.vrc.com

---

**Victory Rehabilitation Centre Management System**  
*"Every Life Matters"*  
Version 1.0 - Desktop Application Guide