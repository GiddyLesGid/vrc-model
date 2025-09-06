import streamlit as st
import os
import json
from datetime import datetime
from services.data_manager import DataManager
from utils.helpers import initialize_directories
from auth import AuthManager
from models.user import Permissions

# Initialize directories and data manager
initialize_directories()
data_manager = DataManager()
auth_manager = AuthManager()

# Page configuration
st.set_page_config(
    page_title="Victory Rehabilitation Centre Management",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Victory Rehabilitation Centre theme
st.markdown("""
    <style>
    .main-header {
        text-align: center;
        color: #003366;
        font-size: 2.5em;
        font-weight: bold;
        margin-bottom: 0.5em;
    }
    .motto {
        text-align: center;
        color: #228B22;
        font-size: 1.2em;
        font-style: italic;
        margin-bottom: 2em;
    }
    .section-header {
        color: #003366;
        border-bottom: 2px solid #228B22;
        padding-bottom: 5px;
        margin-top: 20px;
        margin-bottom: 15px;
    }
    .stat-card {
        background-color: #f0f8ff;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #228B22;
    }
    .nav-section {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 5px;
        margin: 0.5rem 0;
    }
    .nav-item {
        color: #003366;
        text-decoration: none;
        padding: 0.5rem;
        display: block;
        border-radius: 3px;
    }
    .nav-item:hover {
        background-color: #e9ecef;
    }
    .permission-denied {
        color: #888;
        font-style: italic;
    }
    </style>
""", unsafe_allow_html=True)

# Authentication check
if not auth_manager.is_authenticated():
    auth_manager.show_login_form()
    st.stop()

# Main header for authenticated users
st.markdown('<div class="main-header">🏥 VICTORY REHABILITATION CENTRE</div>', unsafe_allow_html=True)
st.markdown('<div class="motto">"Every Life Matters"</div>', unsafe_allow_html=True)

# Sidebar navigation for authenticated users
current_user = auth_manager.get_current_user()

# Display user info in sidebar
auth_manager.show_user_info()

# Navigation menu structure
st.sidebar.title("Navigation")
st.sidebar.markdown("---")

nav_structure = {
    "📊 Dashboard": {
        "page": "dashboard",
        "permission": None,
        "description": "Main dashboard overview"
    },
    "🏥 Patient Management": {
        "👤 Patient Registry": {
            "page": "pages/01_patient_registration.py",
            "permission": Permissions.PATIENT_VIEW,
            "description": "View and register patients"
        },
        "📋 ASI Assessment": {
            "page": "pages/02_asi_assessment.py",
            "permission": Permissions.ASI_ASSESSMENT,
            "description": "Addiction Severity Index assessment"
        },
        "🩺 Clinical Documentation": {
            "page": "pages/03_clinical_documentation.py",
            "permission": Permissions.CLINICAL_VIEW,
            "description": "SOAP notes and treatment plans"
        },
        "📈 Patient Progress": {
            "page": "pages/04_patient_progress.py",
            "permission": Permissions.CLINICAL_VIEW,
            "description": "Track patient progress"
        },
        "🎯 Activities & Sessions": {
            "page": "pages/05_activities_sessions.py",
            "permission": Permissions.CLINICAL_VIEW,
            "description": "Session tracking and activities"
        }
    },
    "👨‍💼 Administration": {
        "👥 Staff Management": {
            "page": "pages/06_staff_management.py",
            "permission": Permissions.STAFF_VIEW,
            "description": "Manage staff records"
        },
        "📦 Inventory Management": {
            "page": "pages/07_inventory_management.py",
            "permission": Permissions.INVENTORY_VIEW,
            "description": "Track inventory and supplies"
        },
        "💰 Financial Management": {
            "page": "pages/08_financial_management.py",
            "permission": Permissions.FINANCIAL_VIEW,
            "description": "Payment and expense tracking"
        },
        "💳 Pocket Money": {
            "page": "pages/09_pocket_money.py",
            "permission": Permissions.POCKET_MONEY_VIEW,
            "description": "Client pocket money management"
        }
    },
    "⚙️ System": {
        "👤 User Management": {
            "page": "pages/10_user_management.py",
            "permission": Permissions.USER_MANAGEMENT,
            "description": "Manage system users and roles"
        },
        "📊 Reports": {
            "page": "reports",
            "permission": Permissions.REPORTS_VIEW,
            "description": "Generate reports and analytics"
        }
    }
}

def render_nav_item(name, config, level=0):
    indent = "  " * level
    if isinstance(config, dict) and "page" in config:
        # Page item
        permission = config.get("permission")
        if permission and not auth_manager.has_permission(permission):
            st.sidebar.markdown(f"{indent}🔒 {name}", help="Access denied")
            return False
        else:
            if st.sidebar.button(f"{indent}{name}", key=f"nav_{config['page']}"):
                st.session_state.current_page = config["page"]
                st.experimental_rerun()
            return True
    else:
        # Section with sub-items
        st.sidebar.markdown(f"**{name}**")
        accessible_items = 0
        for sub_name, sub_config in config.items():
            if render_nav_item(sub_name, sub_config, level + 1):
                accessible_items += 1
        if accessible_items == 0:
            st.sidebar.markdown(f"{indent}  🔒 No accessible items")
        st.sidebar.markdown("---")
        return accessible_items > 0

# Render navigation
for section_name, section_config in nav_structure.items():
    render_nav_item(section_name, section_config)

# Quick actions
st.sidebar.markdown("**⚡ Quick Actions**")
if auth_manager.has_permission(Permissions.PATIENT_CREATE):
    if st.sidebar.button("➕ New Patient"):
        st.session_state.current_page = "pages/01_patient_registration.py"
        st.experimental_rerun()

if auth_manager.has_permission(Permissions.CLINICAL_CREATE):
    if st.sidebar.button("📝 Add SOAP Note"):
        st.session_state.current_page = "pages/03_clinical_documentation.py"
        st.experimental_rerun()

if auth_manager.has_permission(Permissions.REPORTS_VIEW):
    if st.sidebar.button("📊 View Reports"):
        st.session_state.current_page = "reports"
        st.experimental_rerun()

# Main content
current_page = st.session_state.get("current_page", "dashboard")

if current_page == "dashboard":
    # Dashboard overview
    st.markdown('<h2 class="section-header">Dashboard Overview</h2>', unsafe_allow_html=True)
    # Welcome message
    st.info(f"Welcome back, {current_user.get_full_name()}! Your role: {current_user.role}")
    # Stats columns
    col1, col2, col3, col4 = st.columns(4)
    stats = data_manager.get_statistics()
    with col1:
        st.markdown('<div class="stat-card">', unsafe_allow_html=True)
        st.metric("Total Patients", stats.get('total_patients', 0))
        st.markdown('</div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="stat-card">', unsafe_allow_html=True)
        st.metric("Active Cases", stats.get('active_patients', 0))
        st.markdown('</div>', unsafe_allow_html=True)
    with col3:
        st.markdown('<div class="stat-card">', unsafe_allow_html=True)
        st.metric("Staff Members", len(data_manager.load_staff()))
        st.markdown('</div>', unsafe_allow_html=True)
    with col4:
        st.markdown('<div class="stat-card">', unsafe_allow_html=True)
        st.metric("System Users", len(data_manager.load_users()))
        st.markdown('</div>', unsafe_allow_html=True)
    # Recent activity
    st.markdown('<h3 class="section-header">Recent Activity</h3>', unsafe_allow_html=True)
    activities = data_manager.load_activities()
    # Safely sort activities by timestamp if present
    try:
        recent_activities = sorted(
            activities,
            key=lambda x: x.get('timestamp', datetime.min) if isinstance(x.get('timestamp'), datetime) else datetime.min,
            reverse=True
        )[:10]
    except Exception:
        recent_activities = activities[:10]
    if recent_activities:
        for activity in recent_activities:
            timestamp = activity.get('timestamp')
            if isinstance(timestamp, datetime):
                timestamp_str = timestamp.strftime('%Y-%m-%d %H:%M')
            else:
                timestamp_str = 'N/A'
            activity_type = activity.get('activity_type', 'Activity')
            with st.expander(f"{activity_type} - {timestamp_str}"):
                st.write(f"**User:** {activity.get('user', 'N/A')}")
                st.write(f"**Description:** {activity.get('description', '')}")
                if activity.get('patient_id'):
                    st.write(f"**Patient ID:** {activity.get('patient_id')}")
    else:
        st.info("No recent activities to display.")
    # System status
    st.markdown('<h3 class="section-header">System Status</h3>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        st.success("✅ System Online")
        st.info("📂 File-based storage active")
        st.info(f"👤 {len(data_manager.load_users())} registered users")
    with col2:
        st.info("🗄️ Data backup available")
        st.info("🔐 Role-based access active")
        st.info("📊 Analytics ready")

elif current_page == "reports":
    st.markdown('<h2 class="section-header">Reports & Analytics</h2>', unsafe_allow_html=True)
    if not auth_manager.has_permission(Permissions.REPORTS_VIEW):
        st.error("Access denied: You don't have permission to view reports")
        st.stop()
    report_type = st.selectbox("Select Report Type", [
        "Patient Statistics",
        "Staff Summary",
        "Financial Overview",
        "Inventory Status",
        "User Activity"
    ])
    if st.button("Generate Report"):
        st.success(f"Generating {report_type} report...")
        # Future report logic
        st.info("Report generation feature coming soon.")

elif current_page.startswith("pages/"):
    try:
        # Import page module dynamically
        page_path = current_page.replace(".py", "").replace("/", ".")
        __import__(page_path)
        # The page module should handle its own display
    except ImportError:
        st.error(f"Page {current_page} not found or cannot be loaded.")
    except Exception as e:
        st.error(f"Error loading page: {str(e)}")
else:
    st.error("Page not found.")

# Footer
st.markdown("---")
st.markdown(
    '<p style="text-align: center; color: #666;">Victory Rehabilitation Centre Management System v1.0 - "Every Life Matters"</p>',
    unsafe_allow_html=True
)
