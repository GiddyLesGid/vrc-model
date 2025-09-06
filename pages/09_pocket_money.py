import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
from models.financial import PocketMoneyTransaction
from models.patient import Patient
from services.data_manager import DataManager
import uuid

# --- Page Setup ---
st.set_page_config(page_title="Pocket Money Management", page_icon="🪙", layout="wide")

# --- Custom CSS ---
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #228B22;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .section-header {
        color: #003366;
        border-bottom: 2px solid #228B22;
        padding-bottom: 0.5rem;
        margin-top: 2rem;
    }
    .metric-card {
        background-color: #f0f8ff;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .transaction-card {
        border: 1px solid #ddd;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        background-color: #f9f9f9;
    }
    .deposit {
        border-left: 4px solid #228B22;
        background-color: #f0fff0;
    }
    .purchase {
        border-left: 4px solid #FFA500;
        background-color: #fffaf0;
    }
    .withdrawal {
        border-left: 4px solid #DC143C;
        background-color: #fff0f0;
    }
    .edit-btn {
        background-color: #007BFF;
        color: white;
        padding: 5px 10px;
        border-radius: 5px;
        text-decoration: none;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">🪙 Pocket Money Management</h1>', unsafe_allow_html=True)

# --- Initialize Data Manager and Session State ---
data_manager = DataManager()
if "edit_mode" not in st.session_state:
    st.session_state.edit_mode = False
if "edit_txn_id" not in st.session_state:
    st.session_state.edit_txn_id = None
if "selected_page" not in st.session_state:
    st.session_state.selected_page = "Overview"
if "form_key" not in st.session_state:
    st.session_state.form_key = "new_transaction_form"

# --- Load Data ---
patients = data_manager.load_patients()
pocket_transactions = data_manager.load_pocket_money_transactions()
active_patients = [p for p in patients if getattr(p, "status", "").lower() == "active"]

# --- Helper Functions ---
def get_patient_name(patient: Patient):
    return patient.get_display_name() if patient else "Unknown"

def get_patient_id(patient: Patient):
    return getattr(patient, "client_number", "")

def get_transaction_by_id(txn_id):
    return next((t for t in pocket_transactions if t.transaction_id == txn_id), None)

def update_patient_balance_on_edit(old_txn, new_txn):
    patient = next((p for p in patients if get_patient_id(p) == old_txn.patient_id), None)
    if not patient:
        return
    
    # Reverse old transaction impact
    if old_txn.transaction_type in ["Deposit", "Refund"]:
        patient.pocket_money_balance -= old_txn.amount
    else:  # "Purchase", "Withdrawal"
        patient.pocket_money_balance += old_txn.amount
    
    # Apply new transaction impact
    if new_txn.transaction_type in ["Deposit", "Refund"]:
        patient.pocket_money_balance += new_txn.amount
    else:  # "Purchase", "Withdrawal"
        patient.pocket_money_balance -= new_txn.amount
    
    data_manager.save_patient(patient)

def handle_clear_form():
    st.session_state.edit_mode = False
    st.session_state.edit_txn_id = None
    st.session_state.form_key = str(uuid.uuid4())
    st.rerun()

# --- Sidebar Navigation ---
with st.sidebar:
    st.header("Pocket Money Management")
    page = st.radio(
        "Select Section",
        ["Overview", "New Transaction", "Transaction History", "Patient Balances", "Reports"],
        index=["Overview", "New Transaction", "Transaction History", "Patient Balances", "Reports"].index(st.session_state.selected_page)
    )
    # Update the selected page in session state
    st.session_state.selected_page = page

# --- Page: Overview ---
if page == "Overview":
    st.markdown('<h2 class="section-header">Pocket Money Overview</h2>', unsafe_allow_html=True)
    patients_with_balance = [p for p in active_patients if getattr(p, "pocket_money_balance", 0) > 0]
    total_pocket_money = sum(getattr(p, "pocket_money_balance", 0) for p in active_patients)
    today = date.today()
    today_transactions = [t for t in pocket_transactions if t.transaction_date and t.transaction_date.date() == today]
    today_total = sum(t.amount for t in today_transactions if t.transaction_type in ["Deposit", "Refund"])
    today_spent = sum(t.amount for t in today_transactions if t.transaction_type in ["Purchase", "Withdrawal"])
    col1, col2, col3, col4 = st.columns(4)
    col1.markdown(f"<div class='metric-card'><h3>{len(patients_with_balance)}</h3><p>Patients with Balance</p></div>", unsafe_allow_html=True)
    col2.markdown(f"<div class='metric-card'><h3>KES {total_pocket_money:,.2f}</h3><p>Total Pocket Money</p></div>", unsafe_allow_html=True)
    col3.markdown(f"<div class='metric-card'><h3>KES {today_total:,.2f}</h3><p>Today's Deposits</p></div>", unsafe_allow_html=True)
    col4.markdown(f"<div class='metric-card'><h3>KES {today_spent:,.2f}</h3><p>Today's Spending</p></div>", unsafe_allow_html=True)
    st.subheader("💰 Patient Pocket Money Balances")
    if patients_with_balance:
        balance_data = []
        for patient in patients_with_balance:
            patient_transactions = [t for t in pocket_transactions if t.patient_id == get_patient_id(patient)]
            total_deposits = sum(t.amount for t in patient_transactions if t.transaction_type in ["Deposit", "Refund"])
            total_spent = sum(t.amount for t in patient_transactions if t.transaction_type in ["Purchase", "Withdrawal"])
            last_txn = max([t.transaction_date for t in patient_transactions], default=None)
            balance_data.append({
                "Patient": get_patient_name(patient),
                "Current Balance": f"KES {patient.pocket_money_balance:,.2f}",
                "Total Deposits": f"KES {total_deposits:,.2f}",
                "Total Spent": f"KES {total_spent:,.2f}",
                "Last Transaction": last_txn.strftime('%Y-%m-%d') if last_txn else "None"
            })
        st.dataframe(pd.DataFrame(balance_data), use_container_width=True)
    else:
        st.info("No patients currently have pocket money balances")
    st.subheader("🕒 Recent Transactions (Last 7 Days)")
    week_ago = date.today() - timedelta(days=7)
    recent_transactions = [t for t in pocket_transactions if t.transaction_date and t.transaction_date.date() >= week_ago]
    recent_transactions.sort(key=lambda x: x.transaction_date, reverse=True)
    if recent_transactions:
        for transaction in recent_transactions[:10]:
            patient = next((p for p in patients if get_patient_id(p) == transaction.patient_id), None)
            patient_name = get_patient_name(patient)
            card_class = "deposit" if transaction.transaction_type in ["Deposit", "Refund"] else "purchase" if transaction.transaction_type == "Purchase" else "withdrawal"
            symbol = "+" if transaction.transaction_type in ["Deposit", "Refund"] else "-"
            txn_date = transaction.transaction_date.strftime('%Y-%m-%d %H:%M') if transaction.transaction_date else "Unknown"
            st.markdown(f"""
            <div class="transaction-card {card_class}">
                <strong>{patient_name}</strong> - {transaction.transaction_type}<br>
                {symbol}KES {transaction.amount:,.2f} | {txn_date}<br>
                {transaction.description or ""}
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No transactions in the last 7 days")

# --- Page: New Transaction ---
elif page == "New Transaction":
    st.markdown('<h2 class="section-header">New Transaction</h2>', unsafe_allow_html=True)

    if active_patients:
        txn_to_edit = None
        if st.session_state.edit_mode and st.session_state.edit_txn_id:
            txn_to_edit = get_transaction_by_id(st.session_state.edit_txn_id)
            if not txn_to_edit:
                st.warning("Could not find transaction to edit. Starting new transaction.")
                st.session_state.edit_mode = False
                st.session_state.edit_txn_id = None
        
        patient_names = [get_patient_name(p) for p in active_patients]
        patient_display_name_map = {get_patient_name(p): p for p in active_patients}

        if txn_to_edit:
            default_patient_name = get_patient_name(next((p for p in active_patients if get_patient_id(p) == txn_to_edit.patient_id), None))
            default_txn_type = txn_to_edit.transaction_type
            default_amount = txn_to_edit.amount
            default_description = txn_to_edit.description
            default_txn_date = txn_to_edit.transaction_date.date()
        else:
            default_patient_name = patient_names[0] if patient_names else ""
            default_txn_type = "Deposit"
            default_amount = 0.0
            default_description = ""
            default_txn_date = date.today()

        with st.form(st.session_state.form_key, clear_on_submit=True):
            selected_patient_name = st.selectbox("Select Patient", patient_names, index=patient_names.index(default_patient_name) if default_patient_name in patient_names else 0)
            selected_patient = patient_display_name_map.get(selected_patient_name)
            transaction_type = st.selectbox("Transaction Type", ["Deposit", "Withdrawal", "Purchase", "Refund"], index=["Deposit", "Withdrawal", "Purchase", "Refund"].index(default_txn_type))
            amount = st.number_input("Amount (KES)", min_value=0.0, step=50.0, value=default_amount)
            description = st.text_input("Description", value=default_description)
            txn_date = st.date_input("Transaction Date", value=default_txn_date)
            
            col1, col2 = st.columns([1, 1])
            with col1:
                if st.form_submit_button("💾 Save Transaction"):
                    if amount > 0:
                        if (transaction_type in ["Withdrawal", "Purchase"]) and amount > getattr(selected_patient, "pocket_money_balance", 0):
                            st.error("⚠️ The amount exceeds the current balance. Cannot record this transaction.")
                        else:
                            if st.session_state.edit_mode and txn_to_edit:
                                old_txn = txn_to_edit
                                txn_to_edit.transaction_type = transaction_type
                                txn_to_edit.amount = amount
                                txn_to_edit.description = description
                                txn_to_edit.transaction_date = datetime.combine(txn_date, datetime.now().time())
                                update_patient_balance_on_edit(old_txn, txn_to_edit)
                                data_manager.save_pocket_money_transaction(txn_to_edit)
                                st.success("✅ Transaction updated successfully!")
                                st.session_state.edit_mode = False
                                st.session_state.edit_txn_id = None
                                st.session_state.form_key = str(uuid.uuid4())
                            else:
                                new_txn = PocketMoneyTransaction(
                                    transaction_id=str(uuid.uuid4()),
                                    patient_id=get_patient_id(selected_patient),
                                    transaction_type=transaction_type,
                                    amount=amount,
                                    description=description,
                                    transaction_date=datetime.combine(txn_date, datetime.now().time())
                                )
                                if transaction_type in ["Deposit", "Refund"]:
                                    selected_patient.pocket_money_balance += amount
                                else:
                                    selected_patient.pocket_money_balance -= amount
                                data_manager.save_pocket_money_transaction(new_txn)
                                data_manager.save_patient(selected_patient)
                                st.success("✅ Transaction recorded successfully!")
                    else:
                        st.error("⚠️ Please enter a valid amount.")
            with col2:
                if st.form_submit_button("Clear Form"):
                    handle_clear_form()
    else:
        st.warning("No active patients available.")
# --- Page: Transaction History ---
elif page == "Transaction History":
    st.markdown('<h2 class="section-header">Transaction History</h2>', unsafe_allow_html=True)
    if pocket_transactions:
        sorted_transactions = sorted(pocket_transactions, key=lambda t: t.transaction_date, reverse=True)
        for t in sorted_transactions:
            patient = next((p for p in patients if get_patient_id(p) == t.patient_id), None)
            patient_name = get_patient_name(patient)
            card_class = "deposit" if t.transaction_type in ["Deposit", "Refund"] else "purchase" if t.transaction_type == "Purchase" else "withdrawal"
            symbol = "+" if t.transaction_type in ["Deposit", "Refund"] else "-"
            txn_date_str = t.transaction_date.strftime('%Y-%m-%d %H:%M') if t.transaction_date else "Unknown"
            
            col1, col2 = st.columns([4, 1])
            with col1:
                st.markdown(f"""
                <div class="transaction-card {card_class}">
                    <strong>{patient_name}</strong> - {t.transaction_type}<br>
                    {symbol}KES {t.amount:,.2f} | {txn_date_str}<br>
                    {t.description or ""}
                </div>
                """, unsafe_allow_html=True)
            with col2:
                if st.button("✏️ Edit", key=f"edit_{t.transaction_id}"):
                    st.session_state.edit_mode = True
                    st.session_state.edit_txn_id = t.transaction_id
                    st.session_state.selected_page = "New Transaction"
                    st.rerun()
    else:
        st.info("No transactions recorded yet.")

# --- Page: Patient Balances ---
elif page == "Patient Balances":
    st.markdown('<h2 class="section-header">Patient Balances</h2>', unsafe_allow_html=True)
    if active_patients:
        balance_data = [{
            "Patient": get_patient_name(p),
            "Balance": getattr(p, "pocket_money_balance", 0)
        } for p in active_patients]
        st.dataframe(pd.DataFrame(balance_data), use_container_width=True)
    else:
        st.info("No active patients found.")

# --- Page: Reports ---
elif page == "Reports":
    st.markdown('<h2 class="section-header">Reports</h2>', unsafe_allow_html=True)
    st.info("Reports section under construction.")

# Footer
st.markdown("---")
st.markdown('<p style=\"text-align: center; color: #666;\">Victory Rehabilitation Centre - Pocket Money Management System</p>', unsafe_allow_html=True)
