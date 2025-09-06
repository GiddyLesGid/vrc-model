# Victory Rehabilitation Centre Management System

## Overview

This is a comprehensive rehabilitation center management system built to digitize and streamline all operations for Victory Rehabilitation Centre. The application uses Streamlit for the web interface and implements a file-based JSON storage system for data persistence. The system provides complete management capabilities including patient care, staff administration, inventory tracking, financial management, and pocket money tracking. Features role-based access control with comprehensive user management and desktop application conversion capability. The motto "Every Life Matters" reflects the center's commitment to patient care.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application with multi-page navigation
- **UI Theme**: Custom CSS styling with Victory Rehabilitation Centre branding (Green #228B22, Deep Blue #003366, Indigo #4B0082)
- **Page Structure**: Modular page-based architecture with separate files for each major function
- **Components**: Form-based interfaces for data entry, tabbed layouts for organized information display

### Backend Architecture
- **Data Models**: Python dataclasses for type-safe data structures (Patient, ASIAssessment, SOAPNote, TreatmentPlan)
- **Storage**: File-based JSON storage system managed through DataManager service
- **Business Logic**: Service layer pattern with DataManager and ReportGenerator classes
- **Validation**: Helper utilities for data validation (phone numbers, age calculation)

### Data Storage Solutions
- **Primary Storage**: JSON files in local filesystem under `/data` directory
- **File Structure**: Separate JSON files for different data types (patients.json, assessments.json, staff.json, inventory.json, payment_records.json, etc.)
- **Data Models**: Comprehensive dataclass models covering:
  - Patient management with full admission form digitization
  - ASI (Addiction Severity Index) assessment tool
  - Clinical documentation (SOAP notes, treatment plans, progress notes)
  - Session tracking and discharge documentation
  - Staff management with qualifications, roles, salary, and leave tracking
  - Inventory tracking with categorized items and stock management
  - Financial records including payments, expenses, and income tracking
  - Pocket money transactions for client fund management
  - User authentication and role-based access control

### Key Features Implementation
- **Patient Management**: Complete admission form digitization matching VRC/Admn/01 format
- **Clinical Assessment**: Digital ASI tool with structured assessment sections
- **Documentation**: SOAP notes, individual treatment plans, and progress tracking
- **Reporting**: Comprehensive analytics and data export capabilities
- **Search & Filter**: Patient lookup and filtering by various criteria

### File Organization
- **Models**: Data structures in `/models` directory (patient.py, assessment.py, clinical.py)
- **Pages**: UI components in `/pages` directory with numbered naming convention
- **Services**: Business logic in `/services` directory (data_manager.py, report_generator.py)
- **Utils**: Helper functions in `/utils` directory (helpers.py)

## External Dependencies

### Core Framework Dependencies
- **Streamlit**: Web application framework for rapid UI development
- **Pandas**: Data manipulation and analysis for reporting features
- **Python Standard Library**: JSON, datetime, uuid, os for core functionality

### Data Validation & Processing
- **Regular Expressions**: Phone number validation and formatting
- **UUID**: Unique identifier generation for records
- **Datetime**: Date/time handling and age calculations

### Future Conversion Dependencies (Desktop)
- **PyQt5/PySide6**: Target desktop framework for Ubuntu conversion
- **MariaDB**: Planned database migration from JSON file storage
- **System Requirements**: Ubuntu 18.04+ with Python 3.8+ runtime

### File System Integration
- **Local Storage**: JSON-based persistence in `/data` directory
- **CSV Export**: Data export functionality for reports
- **Asset Management**: Form templates and documentation in `/attached_assets`

The system is designed for easy conversion to a desktop application while maintaining the comprehensive feature set for rehabilitation center management.