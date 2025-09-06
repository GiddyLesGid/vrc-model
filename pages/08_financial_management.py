import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
from models.financial import PaymentRecord, ExpenseRecord, IncomeRecord, FinancialSummary, PatientAccount
from models.patient import Patient
from services.data_manager import DataManager

st.set_page_config(page_title="Financial Management", page_icon="💰", layout="wide")

# Apply custom CSS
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
    .positive {
        color: #228B22;
        font-weight: bold;
    }
    .negative {
        color: #DC143C;
        font-weight: bold;
    }
    .warning {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">💰 Financial Management</h1>', unsafe_allow_html=True)

# Initialize data manager
data_manager = DataManager()

# Sidebar for navigation
with st.sidebar:
    st.header("Financial Management")
    page = st.radio(
        "Select Section",
        ["Financial Dashboard", "Patient Payments", "Expenses", "Income", "Reports", "Budget Management"]
    )

if page == "Financial Dashboard":
    st.markdown('<h2 class="section-header">Financial Dashboard</h2>', unsafe_allow_html=True)
    
    # Load data
    patients = data_manager.load_patients()
    payment_records = data_manager.load_payment_records()
    expense_records = data_manager.load_expense_records()
    income_records = data_manager.load_income_records()
    
    # Calculate key metrics
    current_month = date.today().replace(day=1)
    
    # Monthly financial summary
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # Total revenue this month
        monthly_revenue = sum(p.amount for p in payment_records if p.payment_date and p.payment_date >= current_month)
        st.markdown(f"""
        <div class="metric-card">
            <h3 class="positive">KES {monthly_revenue:,.0f}</h3>
            <p>Monthly Revenue</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        # Total expenses this month
        monthly_expenses = sum(e.amount for e in expense_records if e.expense_date and e.expense_date >= current_month)
        st.markdown(f"""
        <div class="metric-card">
            <h3 class="negative">KES {monthly_expenses:,.0f}</h3>
            <p>Monthly Expenses</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        # Net income this month
        net_income = monthly_revenue - monthly_expenses
        color_class = "positive" if net_income >= 0 else "negative"
        st.markdown(f"""
        <div class="metric-card">
            <h3 class="{color_class}">KES {net_income:,.0f}</h3>
            <p>Net Income</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        # Outstanding patient balances
        total_outstanding = sum(p.get_balance_owed() for p in patients if p.get_balance_owed() > 0)
        st.markdown(f"""
        <div class="metric-card">
            <h3>KES {total_outstanding:,.0f}</h3>
            <p>Outstanding Balances</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Financial alerts
    st.subheader("🚨 Financial Alerts")
    
    alerts_col1, alerts_col2 = st.columns(2)
    
    with alerts_col1:
        st.write("**Outstanding Patient Payments**")
        outstanding_patients = [p for p in patients if p.get_balance_owed() > 0]
        if outstanding_patients:
            for patient in outstanding_patients[:5]:  # Show top 5
                balance = patient.get_balance_owed()
                st.markdown(f"""
                <div class="warning">
                    <strong>{patient.first_name} {patient.last_name}</strong><br>
                    Outstanding: KES {balance:,.2f}<br>
                    Admission: {patient.admission_date.strftime('%Y-%m-%d') if patient.admission_date else 'N/A'}
                </div>
                """, unsafe_allow_html=True)
            
            if len(outstanding_patients) > 5:
                st.info(f"+ {len(outstanding_patients) - 5} more patients with outstanding balances")
        else:
            st.success("No outstanding patient payments!")
    
    with alerts_col2:
        st.write("**Recent Large Expenses**")
        large_expenses = [e for e in expense_records if e.amount > 50000 and e.expense_date and e.expense_date >= current_month]
        if large_expenses:
            for expense in large_expenses[:5]:
                st.markdown(f"""
                <div class="warning">
                    <strong>{expense.description}</strong><br>
                    Amount: KES {expense.amount:,.2f}<br>
                    Category: {expense.category}
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("No large expenses this month")
    
    # Charts and trends
    st.subheader("📊 Financial Trends")
    
    # Create monthly trend data (last 6 months)
    months = []
    revenues = []
    expenses_list = []
    
    for i in range(6):
        month_start = (current_month - timedelta(days=30*i)).replace(day=1)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        
        month_revenue = sum(p.amount for p in payment_records 
                          if p.payment_date and month_start <= p.payment_date <= month_end)
        month_expense = sum(e.amount for e in expense_records 
                          if e.expense_date and month_start <= e.expense_date <= month_end)
        
        months.append(month_start.strftime('%b %Y'))
        revenues.append(month_revenue)
        expenses_list.append(month_expense)
    
    # Reverse lists to show chronological order
    months.reverse()
    revenues.reverse()
    expenses_list.reverse()
    
    if any(revenues) or any(expenses_list):
        trend_df = pd.DataFrame({
            'Month': months,
            'Revenue': revenues,
            'Expenses': expenses_list
        })
        
        st.line_chart(trend_df.set_index('Month'))
    else:
        st.info("No financial data available for trend analysis")

elif page == "Patient Payments":
    st.markdown('<h2 class="section-header">Patient Payments</h2>', unsafe_allow_html=True)
    
    # Tab selection
    tab1, tab2, tab3 = st.tabs(["Record Payment", "Payment History", "Outstanding Balances"])
    
    with tab1:
        st.subheader("💳 Record New Payment")
        
        patients = data_manager.load_patients()
        active_patients = [p for p in patients if p.status == "Active"]
        
        if not active_patients:
            st.warning("No active patients found.")
        else:
            with st.form("payment_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    patient_options = [f"{p.first_name} {p.last_name} - Balance: KES {p.get_balance_owed():,.2f}" for p in active_patients]
                    selected_patient = st.selectbox("Select Patient", patient_options)
                    
                    amount = st.number_input("Payment Amount (KES)", min_value=0.0, format="%.2f")
                    
                    payment_mode = st.selectbox("Payment Mode", 
                                              ["Cash", "Bank Transfer", "Mobile Money", "Cheque", "Credit Card", "Insurance"])
                    
                    payment_date = st.date_input("Payment Date", value=date.today())
                
                with col2:
                    reference_number = st.text_input("Reference Number")
                    
                    description = st.text_area("Description/Purpose")
                    
                    received_by = st.text_input("Received By (Staff Member)")
                    
                    receipt_number = st.text_input("Receipt Number")
                
                # Bank/Mobile money details
                if payment_mode in ["Bank Transfer", "Mobile Money"]:
                    col1, col2 = st.columns(2)
                    with col1:
                        bank_name = st.text_input("Bank/Service Name")
                    with col2:
                        account_number = st.text_input("Account Number")
                
                if st.form_submit_button("💾 Record Payment"):
                    if selected_patient and amount and payment_mode and received_by:
                        # Get patient info
                        patient_name = selected_patient.split(' - ')[0]
                        patient = next(p for p in active_patients if f"{p.first_name} {p.last_name}" == patient_name)
                        
                        # Create payment record
                        payment = PaymentRecord(
                            patient_id=patient.patient_id,
                            payment_date=payment_date,
                            amount=amount,
                            payment_mode=payment_mode,
                            reference_number=reference_number,
                            description=description,
                            received_by=received_by,
                            receipt_number=receipt_number,
                            created_date=datetime.now()
                        )
                        
                        # Update patient payment amount
                        patient.amount_paid += amount
                        
                        # Save records
                        if data_manager.save_payment_record(payment) and data_manager.save_patient(patient):
                            st.success(f"✅ Payment of KES {amount:,.2f} recorded for {patient_name}")
                            
                            # Show updated balance
                            remaining_balance = patient.get_balance_owed()
                            if remaining_balance > 0:
                                st.info(f"Remaining balance: KES {remaining_balance:,.2f}")
                            else:
                                st.success("Payment complete! No balance remaining.")
                            
                            st.rerun()
                        else:
                            st.error("❌ Failed to record payment")
                    else:
                        st.error("Please fill in all required fields")
    
    with tab2:
        st.subheader("📋 Payment History")
        
        # Date range filter
        col1, col2, col3 = st.columns(3)
        
        with col1:
            start_date = st.date_input("From Date", value=date.today() - timedelta(days=30))
        
        with col2:
            end_date = st.date_input("To Date", value=date.today())
        
        with col3:
            payment_mode_filter = st.selectbox("Payment Mode", 
                                             ["All", "Cash", "Bank Transfer", "Mobile Money", "Cheque", "Credit Card", "Insurance"])
        
        # Load and filter payment records
        payment_records = data_manager.load_payment_records()
        filtered_payments = [p for p in payment_records 
                           if p.payment_date and start_date <= p.payment_date <= end_date]
        
        if payment_mode_filter != "All":
            filtered_payments = [p for p in filtered_payments if p.payment_mode == payment_mode_filter]
        
        if filtered_payments:
            # Create payment history table
            payment_data = []
            for payment in filtered_payments:
                # Get patient name
                patient = next((p for p in patients if p.patient_id == payment.patient_id), None)
                patient_name = f"{patient.first_name} {patient.last_name}" if patient else "Unknown"
                
                payment_data.append({
                    "Date": payment.payment_date,
                    "Patient": patient_name,
                    "Amount": f"KES {payment.amount:,.2f}",
                    "Mode": payment.payment_mode,
                    "Reference": payment.reference_number,
                    "Received By": payment.received_by,
                    "Receipt #": payment.receipt_number
                })
            
            df = pd.DataFrame(payment_data)
            st.dataframe(df, use_container_width=True)
            
            # Summary
            total_payments = sum(p.amount for p in filtered_payments)
            st.metric("Total Payments in Period", f"KES {total_payments:,.2f}")
            
            # Download button
            csv = df.to_csv(index=False)
            st.download_button("📥 Download Payment History", csv, "payment_history.csv", "text/csv")
        else:
            st.info("No payments found for the selected period")
    
    with tab3:
        st.subheader("⚠️ Outstanding Balances")
        
        outstanding_patients = [p for p in patients if p.get_balance_owed() > 0]
        
        if not outstanding_patients:
            st.success("🎉 No outstanding patient balances!")
        else:
            # Create outstanding balances table
            balance_data = []
            for patient in outstanding_patients:
                days_since_admission = (date.today() - patient.admission_date.date()).days if patient.admission_date else 0
                
                balance_data.append({
                    "Patient": f"{patient.first_name} {patient.last_name}",
                    "Admission Date": patient.admission_date.strftime('%Y-%m-%d') if patient.admission_date else 'N/A',
                    "Total Cost": f"KES {patient.treatment_cost:,.2f}",
                    "Amount Paid": f"KES {patient.amount_paid:,.2f}",
                    "Balance Owed": f"KES {patient.get_balance_owed():,.2f}",
                    "Days Since Admission": days_since_admission,
                    "Payment Mode": patient.payment_mode
                })
            
            df = pd.DataFrame(balance_data)
            st.dataframe(df, use_container_width=True)
            
            # Summary
            total_outstanding = sum(p.get_balance_owed() for p in outstanding_patients)
            average_outstanding = total_outstanding / len(outstanding_patients)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Outstanding", f"KES {total_outstanding:,.2f}")
            with col2:
                st.metric("Average Outstanding", f"KES {average_outstanding:,.2f}")
            with col3:
                st.metric("Patients with Balances", len(outstanding_patients))
            
            # Download button
            csv = df.to_csv(index=False)
            st.download_button("📥 Download Outstanding Balances", csv, "outstanding_balances.csv", "text/csv")

elif page == "Expenses":
    st.markdown('<h2 class="section-header">Expense Management</h2>', unsafe_allow_html=True)
    
    # Tab selection
    tab1, tab2 = st.tabs(["Record Expense", "Expense History"])
    
    with tab1:
        st.subheader("📝 Record New Expense")
        
        with st.form("expense_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                expense_date = st.date_input("Expense Date", value=date.today())
                
                category = st.selectbox("Category", 
                                      ["Staff Salaries", "Utilities", "Food", "Medical", "Maintenance", "Transport", "Office Supplies", "Other"])
                
                sub_category = st.text_input("Sub Category")
                
                amount = st.number_input("Amount (KES)", min_value=0.0, format="%.2f")
            
            with col2:
                vendor_name = st.text_input("Vendor/Payee Name")
                
                payment_method = st.selectbox("Payment Method", 
                                            ["Cash", "Bank Transfer", "Cheque", "Credit Card"])
                
                invoice_number = st.text_input("Invoice Number")
                
                receipt_number = st.text_input("Receipt Number")
            
            description = st.text_area("Description")
            
            col1, col2 = st.columns(2)
            with col1:
                requested_by = st.text_input("Requested By")
            with col2:
                approved_by = st.text_input("Approved By")
            
            if st.form_submit_button("💾 Record Expense"):
                if expense_date and category and amount and vendor_name:
                    expense = ExpenseRecord(
                        expense_date=expense_date,
                        category=category,
                        sub_category=sub_category,
                        description=description,
                        amount=amount,
                        payment_method=payment_method,
                        vendor_name=vendor_name,
                        invoice_number=invoice_number,
                        receipt_number=receipt_number,
                        requested_by=requested_by,
                        approved_by=approved_by,
                        status="Paid",
                        created_date=datetime.now()
                    )
                    
                    if data_manager.save_expense_record(expense):
                        st.success(f"✅ Expense of KES {amount:,.2f} recorded successfully!")
                        st.rerun()
                    else:
                        st.error("❌ Failed to record expense")
                else:
                    st.error("Please fill in all required fields")
    
    with tab2:
        st.subheader("📊 Expense History")
        
        # Date range and filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            start_date = st.date_input("From Date", value=date.today() - timedelta(days=30), key="exp_start")
        
        with col2:
            end_date = st.date_input("To Date", value=date.today(), key="exp_end")
        
        with col3:
            category_filter = st.selectbox("Category Filter", 
                                         ["All", "Staff Salaries", "Utilities", "Food", "Medical", "Maintenance", "Transport", "Other"])
        
        # Load and display expense records
        expense_records = data_manager.load_expense_records()
        filtered_expenses = [e for e in expense_records 
                           if e.expense_date and start_date <= e.expense_date <= end_date]
        
        if category_filter != "All":
            filtered_expenses = [e for e in filtered_expenses if e.category == category_filter]
        
        if filtered_expenses:
            # Create expense table
            expense_data = []
            for expense in filtered_expenses:
                expense_data.append({
                    "Date": expense.expense_date,
                    "Category": expense.category,
                    "Description": expense.description,
                    "Amount": f"KES {expense.amount:,.2f}",
                    "Vendor": expense.vendor_name,
                    "Payment Method": expense.payment_method,
                    "Invoice #": expense.invoice_number,
                    "Approved By": expense.approved_by
                })
            
            df = pd.DataFrame(expense_data)
            st.dataframe(df, use_container_width=True)
            
            # Summary
            total_expenses = sum(e.amount for e in filtered_expenses)
            st.metric("Total Expenses in Period", f"KES {total_expenses:,.2f}")
            
            # Category breakdown
            if len(filtered_expenses) > 1:
                category_totals = {}
                for expense in filtered_expenses:
                    category = expense.category
                    category_totals[category] = category_totals.get(category, 0) + expense.amount
                
                st.subheader("Category Breakdown")
                category_df = pd.DataFrame(list(category_totals.items()), columns=['Category', 'Amount'])
                st.bar_chart(category_df.set_index('Category'))
            
            # Download button
            csv = df.to_csv(index=False)
            st.download_button("📥 Download Expense Report", csv, "expense_report.csv", "text/csv")
        else:
            st.info("No expenses found for the selected period")

elif page == "Reports":
    st.markdown('<h2 class="section-header">Financial Reports</h2>', unsafe_allow_html=True)
    
    # Report period selection
    col1, col2 = st.columns(2)
    
    with col1:
        report_start = st.date_input("Report Start Date", value=date.today().replace(day=1))
    
    with col2:
        report_end = st.date_input("Report End Date", value=date.today())
    
    # Load data
    patients = data_manager.load_patients()
    payment_records = data_manager.load_payment_records()
    expense_records = data_manager.load_expense_records()
    
    # Filter data by date range
    period_payments = [p for p in payment_records 
                      if p.payment_date and report_start <= p.payment_date <= report_end]
    period_expenses = [e for e in expense_records 
                      if e.expense_date and report_start <= e.expense_date <= report_end]
    
    # Financial Summary
    st.subheader("💼 Financial Summary")
    
    total_revenue = sum(p.amount for p in period_payments)
    total_expenses = sum(e.amount for e in period_expenses)
    net_income = total_revenue - total_expenses
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Revenue", f"KES {total_revenue:,.2f}")
    
    with col2:
        st.metric("Total Expenses", f"KES {total_expenses:,.2f}")
    
    with col3:
        color = "normal" if net_income >= 0 else "inverse"
        st.metric("Net Income", f"KES {net_income:,.2f}", delta_color=color)
    
    # Detailed breakdown
    if period_payments or period_expenses:
        # Revenue breakdown
        st.subheader("💰 Revenue Breakdown")
        
        # Group payments by mode
        payment_modes = {}
        for payment in period_payments:
            mode = payment.payment_mode
            payment_modes[mode] = payment_modes.get(mode, 0) + payment.amount
        
        if payment_modes:
            payment_df = pd.DataFrame(list(payment_modes.items()), columns=['Payment Mode', 'Amount'])
            st.dataframe(payment_df, use_container_width=True)
        
        # Expense breakdown
        st.subheader("📊 Expense Breakdown")
        
        # Group expenses by category
        expense_categories = {}
        for expense in period_expenses:
            category = expense.category
            expense_categories[category] = expense_categories.get(category, 0) + expense.amount
        
        if expense_categories:
            expense_df = pd.DataFrame(list(expense_categories.items()), columns=['Category', 'Amount'])
            st.dataframe(expense_df, use_container_width=True)
            st.bar_chart(expense_df.set_index('Category'))
        
        # Outstanding analysis
        st.subheader("⚠️ Outstanding Balances Analysis")
        
        outstanding_patients = [p for p in patients if p.get_balance_owed() > 0]
        total_outstanding = sum(p.get_balance_owed() for p in outstanding_patients)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Total Outstanding", f"KES {total_outstanding:,.2f}")
        
        with col2:
            st.metric("Patients with Balances", len(outstanding_patients))
        
        # Download comprehensive report
        st.subheader("📥 Download Reports")
        
        if st.button("Generate Comprehensive Financial Report"):
            # Create comprehensive report data
            report_data = {
                "Period": f"{report_start} to {report_end}",
                "Total Revenue": total_revenue,
                "Total Expenses": total_expenses,
                "Net Income": net_income,
                "Outstanding Balances": total_outstanding,
                "Active Patients": len([p for p in patients if p.status == "Active"])
            }
            
            report_df = pd.DataFrame([report_data])
            csv = report_df.to_csv(index=False)
            st.download_button("📥 Download Summary Report", csv, "financial_summary.csv", "text/csv")
    else:
        st.info("No financial data found for the selected period")

# Footer
st.markdown("---")
st.markdown(
    '<p style="text-align: center; color: #666;">Victory Rehabilitation Centre - Financial Management System</p>',
    unsafe_allow_html=True
)