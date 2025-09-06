from dataclasses import dataclass, field
from datetime import datetime, date
from typing import List, Optional
import uuid

@dataclass
class InventoryTransaction:
    """Inventory transaction record (in/out movements)"""
    transaction_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    transaction_type: str = ""  # "Stock In", "Stock Out", "Transfer", "Adjustment", "Loss", "Return"
    quantity: int = 0
    unit_cost: float = 0.0
    total_value: float = 0.0
    supplier_name: str = ""
    invoice_number: str = ""
    batch_number: str = ""
    expiry_date: Optional[date] = None
    reason: str = ""
    staff_member: str = ""  # Who processed the transaction
    transaction_date: Optional[datetime] = None
    notes: str = ""

@dataclass
class InventoryItem:
    """Inventory item model"""
    # Identifiers
    item_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    item_code: str = ""  # Internal item code
    barcode: str = ""
    
    # Basic Information
    item_name: str = ""
    description: str = ""
    category: str = ""  # "Food Supplies", "Medical Supplies", "Electronics", "Equipment", "Stationery", "Cleaning", "Other"
    sub_category: str = ""
    brand: str = ""
    model: str = ""
    
    # Stock Information
    current_stock: int = 0
    minimum_stock_level: int = 0
    maximum_stock_level: int = 0
    reorder_point: int = 0
    unit_of_measure: str = ""  # "Pieces", "Kg", "Litres", "Boxes", "Packets"
    
    # Financial Information
    unit_cost: float = 0.0
    selling_price: float = 0.0
    total_value: float = 0.0  # current_stock * unit_cost
    
    # Supplier Information
    primary_supplier: str = ""
    alternative_suppliers: List[str] = field(default_factory=list)
    
    # Physical Information
    location: str = ""  # Storage location (Store Room A, Kitchen, Office, etc.)
    shelf_life_days: int = 0  # 0 for non-perishable items
    
    # Status and Control
    status: str = "Active"  # "Active", "Inactive", "Discontinued", "Out of Stock"
    is_consumable: bool = True  # True for consumables, False for equipment
    requires_prescription: bool = False  # For medical supplies
    
    # Tracking
    last_stock_in: Optional[datetime] = None
    last_stock_out: Optional[datetime] = None
    last_updated: Optional[datetime] = None
    transactions: List[InventoryTransaction] = field(default_factory=list)
    
    # System fields
    created_date: Optional[datetime] = None
    created_by: str = ""
    notes: str = ""
    
    def is_below_minimum(self) -> bool:
        """Check if stock is below minimum level"""
        return self.current_stock <= self.minimum_stock_level
    
    def is_out_of_stock(self) -> bool:
        """Check if item is out of stock"""
        return self.current_stock <= 0
    
    def needs_reorder(self) -> bool:
        """Check if item needs to be reordered"""
        return self.current_stock <= self.reorder_point
    
    def calculate_total_value(self) -> float:
        """Calculate total value of current stock"""
        return self.current_stock * self.unit_cost
    
    def add_stock(self, quantity: int, unit_cost: float = 0.0, transaction_details: dict = None):
        """Add stock to inventory"""
        if quantity > 0:
            self.current_stock += quantity
            if unit_cost > 0:
                self.unit_cost = unit_cost
            self.total_value = self.calculate_total_value()
            self.last_stock_in = datetime.now()
            
            # Create transaction record
            if transaction_details:
                transaction = InventoryTransaction(
                    transaction_type="Stock In",
                    quantity=quantity,
                    unit_cost=unit_cost,
                    total_value=quantity * unit_cost,
                    transaction_date=datetime.now(),
                    **transaction_details
                )
                self.transactions.append(transaction)
    
    def remove_stock(self, quantity: int, reason: str = "", staff_member: str = ""):
        """Remove stock from inventory"""
        if quantity > 0 and self.current_stock >= quantity:
            self.current_stock -= quantity
            self.total_value = self.calculate_total_value()
            self.last_stock_out = datetime.now()
            
            # Create transaction record
            transaction = InventoryTransaction(
                transaction_type="Stock Out",
                quantity=quantity,
                unit_cost=self.unit_cost,
                total_value=quantity * self.unit_cost,
                reason=reason,
                staff_member=staff_member,
                transaction_date=datetime.now()
            )
            self.transactions.append(transaction)
            return True
        return False
    
    def get_stock_status(self) -> str:
        """Get stock status description"""
        if self.is_out_of_stock():
            return "Out of Stock"
        elif self.is_below_minimum():
            return "Low Stock"
        elif self.needs_reorder():
            return "Reorder Required"
        else:
            return "In Stock"

@dataclass
class StockOrder:
    """Stock order/purchase order model"""
    order_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    order_number: str = ""
    supplier_name: str = ""
    order_date: Optional[date] = None
    expected_delivery_date: Optional[date] = None
    actual_delivery_date: Optional[date] = None
    
    # Order items (item_id, quantity, unit_cost)
    order_items: List[dict] = field(default_factory=list)
    
    total_amount: float = 0.0
    status: str = "Pending"  # "Pending", "Ordered", "Partially Received", "Received", "Cancelled"
    
    ordered_by: str = ""
    approved_by: str = ""
    received_by: str = ""
    
    notes: str = ""
    created_date: Optional[datetime] = None