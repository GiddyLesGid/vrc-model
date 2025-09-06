from dataclasses import dataclass, field
from datetime import datetime, date
from typing import List, Optional, Dict
import uuid

@dataclass
class PocketMoneyTransaction:
    """Pocket money transaction for patients"""
    transaction_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    patient_id: str = ""
    transaction_type: str = ""  # "Deposit", "Purchase", "Withdrawal", "Refund"
    amount: float = 0.0
    description: str = ""
    item_purchased: str = ""  # If it's a purchase
    receipt_number: str = ""
    processed_by: str = ""  # Staff member who processed
    transaction_date: Optional[datetime] = None
    balance_after: float = 0.0
    notes: str = ""

@dataclass
class PaymentRecord:
    """Patient payment record"""
    payment_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    patient_id: str = ""
    payment_date: Optional[date] = None
    amount: float = 0.0
    payment_mode: str = ""  # "Cash", "Bank Transfer", "Mobile Money", "Cheque", "Credit Card", "Insurance"
    reference_number: str = ""  # Transaction reference, cheque number, etc.
    description: str = ""  # What the payment is for
    received_by: str = ""  # Staff member who received payment
    receipt_number: str = ""
    status: str = "Completed"  # "Pending", "Completed", "Failed", "Refunded"
    
    # Bank/Mobile money details
    bank_name: str = ""
    account_number: str = ""
    
    created_date: Optional[datetime] = None
    notes: str = ""

@dataclass
class ExpenseRecord:
    """Institutional expense record"""
    expense_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    expense_date: Optional[date] = None
    category: str = ""  # "Staff Salaries", "Utilities", "Food", "Medical", "Maintenance", "Transport", "Other"
    sub_category: str = ""
    description: str = ""
    amount: float = 0.0
    payment_method: str = ""  # "Cash", "Bank Transfer", "Cheque", "Credit Card"
    
    # Vendor/Payee Information
    vendor_name: str = ""
    vendor_contact: str = ""
    invoice_number: str = ""
    receipt_number: str = ""
    
    # Approval workflow
    requested_by: str = ""
    approved_by: str = ""
    paid_by: str = ""
    status: str = "Pending"  # "Pending", "Approved", "Paid", "Rejected"
    
    # Budget tracking
    budget_line: str = ""
    is_budgeted: bool = True
    
    created_date: Optional[datetime] = None
    notes: str = ""

@dataclass
class IncomeRecord:
    """Institutional income record"""
    income_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    income_date: Optional[date] = None
    source: str = ""  # "Patient Fees", "Donations", "Grants", "Investments", "Other Services"
    description: str = ""
    amount: float = 0.0
    payment_method: str = ""
    reference_number: str = ""
    
    # Source details
    donor_name: str = ""  # For donations
    patient_id: str = ""  # For patient payments
    grant_name: str = ""  # For grants
    
    received_by: str = ""
    receipt_issued: str = ""
    
    created_date: Optional[datetime] = None
    notes: str = ""

@dataclass
class BudgetLine:
    """Budget line item"""
    budget_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    category: str = ""
    sub_category: str = ""
    budgeted_amount: float = 0.0
    spent_amount: float = 0.0
    remaining_amount: float = 0.0
    budget_period: str = ""  # "Monthly", "Quarterly", "Annual"
    year: int = 0
    month: int = 0  # 0 for annual budgets
    
    def calculate_remaining(self):
        """Calculate remaining budget"""
        self.remaining_amount = self.budgeted_amount - self.spent_amount
        return self.remaining_amount
    
    def get_utilization_percentage(self) -> float:
        """Get budget utilization percentage"""
        if self.budgeted_amount > 0:
            return (self.spent_amount / self.budgeted_amount) * 100
        return 0.0
    
    def is_over_budget(self) -> bool:
        """Check if over budget"""
        return self.spent_amount > self.budgeted_amount

@dataclass
class FinancialSummary:
    """Financial summary for reporting"""
    period_start: Optional[date] = None
    period_end: Optional[date] = None
    
    # Income summary
    total_income: float = 0.0
    patient_fees_income: float = 0.0
    donations_income: float = 0.0
    other_income: float = 0.0
    
    # Expense summary
    total_expenses: float = 0.0
    staff_expenses: float = 0.0
    operational_expenses: float = 0.0
    medical_expenses: float = 0.0
    
    # Net position
    net_income: float = 0.0
    
    # Patient financial summary
    total_patient_fees_billed: float = 0.0
    total_patient_payments: float = 0.0
    total_outstanding: float = 0.0
    
    # Pocket money summary
    total_pocket_money_held: float = 0.0
    
    def calculate_net_income(self):
        """Calculate net income"""
        self.net_income = self.total_income - self.total_expenses
        return self.net_income

@dataclass
class PatientAccount:
    """Patient account summary"""
    patient_id: str = ""
    patient_name: str = ""
    
    # Treatment costs
    total_treatment_cost: float = 0.0
    total_payments: float = 0.0
    balance_owed: float = 0.0
    overpayment: float = 0.0
    
    # Pocket money
    pocket_money_balance: float = 0.0
    total_pocket_deposits: float = 0.0
    total_pocket_withdrawals: float = 0.0
    
    # Payment history
    payment_records: List[PaymentRecord] = field(default_factory=list)
    pocket_transactions: List[PocketMoneyTransaction] = field(default_factory=list)
    
    last_payment_date: Optional[date] = None
    account_status: str = "Active"  # "Active", "Settled", "Outstanding"
    
    def calculate_balance(self):
        """Calculate account balance"""
        self.balance_owed = max(0, self.total_treatment_cost - self.total_payments)
        self.overpayment = max(0, self.total_payments - self.total_treatment_cost)
        
        if self.balance_owed == 0 and self.overpayment == 0:
            self.account_status = "Settled"
        elif self.balance_owed > 0:
            self.account_status = "Outstanding"
        else:
            self.account_status = "Active"