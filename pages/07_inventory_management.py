import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
from models.inventory import InventoryItem, InventoryTransaction, StockOrder
from services.data_manager import DataManager

st.set_page_config(page_title="Inventory Management", page_icon="📦", layout="wide")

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
    .low-stock {
        background-color: #ffebee;
        border-left: 4px solid #f44336;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .out-of-stock {
        background-color: #fce4ec;
        border-left: 4px solid #e91e63;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .metric-card {
        background-color: #f0f8ff;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">📦 Inventory Management</h1>', unsafe_allow_html=True)

# Initialize data manager
data_manager = DataManager()

# ---
## Streamlit Session State & Callbacks

# Define a callback function to handle page changes
def navigate_to(page_name):
    st.session_state.selected_page = page_name

def go_to_edit_item(item_id):
    st.session_state.editing_item_id = item_id
    st.session_state.selected_page = "Add/Edit Items"
    st.rerun()

def delete_item(item_id):
    if data_manager.delete_inventory_item(item_id):
        st.success("Item deleted successfully!")
    else:
        st.error("Failed to delete item.")
    st.rerun()

# Sidebar for navigation (ADD key="selected_page")
with st.sidebar:
    st.header("Inventory Management")
    st.radio(
        "Select Section",
        ["Inventory Overview", "Add/Edit Items", "Stock Movements", "Purchase Orders", "Reports", "Categories"],
        key="selected_page"
    )

# Get the selected page from session state
page = st.session_state.get("selected_page", "Inventory Overview")

# ---

if page == "Inventory Overview":
    st.markdown('<h2 class="section-header">Inventory Overview</h2>', unsafe_allow_html=True)
    
    # Load inventory data
    inventory_items = data_manager.load_inventory()
    
    if not inventory_items:
        st.info("No inventory items found. Start by adding your first item!")
        # FIX: Use on_click callback instead of direct assignment
        st.button("➕ Add First Item", on_click=navigate_to, args=("Add/Edit Items",))
    else:
        # Inventory metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_items = len(inventory_items)
            st.markdown(f"""
            <div class="metric-card">
                <h3>{total_items}</h3>
                <p>Total Items</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            low_stock_items = len([item for item in inventory_items if item.is_below_minimum()])
            st.markdown(f"""
            <div class="metric-card">
                <h3>{low_stock_items}</h3>
                <p>Low Stock Alerts</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            out_of_stock = len([item for item in inventory_items if item.is_out_of_stock()])
            st.markdown(f"""
            <div class="metric-card">
                <h3>{out_of_stock}</h3>
                <p>Out of Stock</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            total_value = sum(item.calculate_total_value() for item in inventory_items)
            st.markdown(f"""
            <div class="metric-card">
                <h3>KES {total_value:,.0f}</h3>
                <p>Total Inventory Value</p>
            </div>
            """, unsafe_allow_html=True)

        
        # Alerts section
        st.subheader("🚨 Stock Alerts")
        
        alerts_col1, alerts_col2 = st.columns(2)
        
        with alerts_col1:
            st.write("**Out of Stock Items**")
            out_of_stock_items = [item for item in inventory_items if item.is_out_of_stock()]
            if out_of_stock_items:
                for item in out_of_stock_items:
                    st.markdown(f"""
                    <div class="out-of-stock">
                        <strong>{item.item_name}</strong><br>
                        Category: {item.category}<br>
                        Location: {item.location}
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.success("No items out of stock!")
        
        with alerts_col2:
            st.write("**Low Stock Items**")
            low_stock_items = [item for item in inventory_items if item.is_below_minimum() and not item.is_out_of_stock()]
            if low_stock_items:
                for item in low_stock_items:
                    st.markdown(f"""
                    <div class="low-stock">
                        <strong>{item.item_name}</strong><br>
                        Current: {item.current_stock} | Minimum: {item.minimum_stock_level}<br>
                        Category: {item.category}
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.success("No low stock alerts!")
        
        # Search and filter
        st.subheader("🔍 Inventory Search")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            search_term = st.text_input("Search items", placeholder="Item name, code, or description")
        
        with col2:
            category_filter = st.selectbox(
                "Filter by Category",
                ["All"] + list(set(item.category for item in inventory_items if item.category))
            )
        
        with col3:
            status_filter = st.selectbox(
                "Filter by Status",
                ["All", "In Stock", "Low Stock", "Out of Stock", "Reorder Required"]
            )
        
        # Filter inventory
        filtered_items = inventory_items
        
        if search_term:
            filtered_items = [item for item in filtered_items if 
                             search_term.lower() in item.item_name.lower() or
                             search_term.lower() in item.item_code.lower() or
                             search_term.lower() in item.description.lower()]
        
        if category_filter != "All":
            filtered_items = [item for item in filtered_items if item.category == category_filter]
        
        if status_filter != "All":
            if status_filter == "In Stock":
                filtered_items = [item for item in filtered_items if not item.is_below_minimum()]
            elif status_filter == "Low Stock":
                filtered_items = [item for item in filtered_items if item.is_below_minimum() and not item.is_out_of_stock()]
            elif status_filter == "Out of Stock":
                filtered_items = [item for item in filtered_items if item.is_out_of_stock()]
            elif status_filter == "Reorder Required":
                filtered_items = [item for item in filtered_items if item.needs_reorder()]
        
        # Inventory table with Edit and Delete buttons
        st.subheader(f"📋 Inventory Items ({len(filtered_items)} found)")

        if filtered_items:
            # Table headers
            col_header1, col_header2, col_header3, col_header4, col_header5, col_header6 = st.columns([1, 2, 1, 1, 1, 1])
            with col_header1:
                st.markdown("**Code**")
            with col_header2:
                st.markdown("**Item Name**")
            with col_header3:
                st.markdown("**Stock**")
            with col_header4:
                st.markdown("**Category**")
            with col_header5:
                st.markdown("**Status**")
            with col_header6:
                st.markdown("**Actions**")
            
            # Display items with Edit and Delete buttons
            for item in filtered_items:
                col1, col2, col3, col4, col5, col6 = st.columns([1, 2, 1, 1, 1, 1])
                with col1:
                    st.write(item.item_code)
                with col2:
                    st.write(item.item_name)
                with col3:
                    st.write(item.current_stock)
                with col4:
                    st.write(item.category)
                with col5:
                    st.write(item.get_stock_status())
                with col6:
                    edit_col, delete_col = st.columns(2)
                    with edit_col:
                        st.button("Edit", key=f"edit_{item.item_id}", on_click=go_to_edit_item, args=(item.item_id,))
                    with delete_col:
                        st.button("Delete", key=f"delete_{item.item_id}", on_click=delete_item, args=(item.item_id,))
        else:
            st.info("No items match the current filters.")
        
        # Quick actions for selected items
        st.subheader("⚡ Quick Actions")
        selected_item_names = st.multiselect(
            "Select items for bulk actions",
            [item.item_name for item in filtered_items]
        )
        
        if selected_item_names:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("📥 Stock In"):
                    st.session_state.bulk_action = "stock_in"
                    st.session_state.selected_items = selected_item_names
                    st.rerun()
            
            with col2:
                if st.button("📤 Stock Out"):
                    st.session_state.bulk_action = "stock_out"
                    st.session_state.selected_items = selected_item_names
                    st.rerun()
            
            with col3:
                if st.button("🛒 Create Purchase Order"):
                    st.session_state.bulk_action = "purchase_order"
                    st.session_state.selected_items = selected_item_names
                    st.rerun()

elif page == "Add/Edit Items":
    st.markdown('<h2 class="section-header">Add/Edit Inventory Item</h2>', unsafe_allow_html=True)
    
    # Check if editing existing item
    editing_item = None
    if 'editing_item_id' in st.session_state:
        inventory_items = data_manager.load_inventory()
        editing_item = next((item for item in inventory_items if item.item_id == st.session_state.editing_item_id), None)
        if editing_item:
            st.info(f"Editing: {editing_item.item_name}")
    
    with st.form("inventory_item_form"):
        # Basic Information
        st.subheader("📋 Basic Information")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            item_name = st.text_input("Item Name*", value=editing_item.item_name if editing_item else "")
            item_code = st.text_input("Item Code*", value=editing_item.item_code if editing_item else "")
            barcode = st.text_input("Barcode", value=editing_item.barcode if editing_item else "")
        
        with col2:
            category = st.selectbox("Category*", 
                                     ["", "Food Supplies", "Medical Supplies", "Electronics", "Equipment", "Stationery", "Cleaning", "Other"],
                                     index=["", "Food Supplies", "Medical Supplies", "Electronics", "Equipment", "Stationery", "Cleaning", "Other"].index(editing_item.category if editing_item else ""))
            sub_category = st.text_input("Sub Category", value=editing_item.sub_category if editing_item else "")
            brand = st.text_input("Brand", value=editing_item.brand if editing_item else "")
        
        with col3:
            model = st.text_input("Model", value=editing_item.model if editing_item else "")
            unit_of_measure = st.selectbox("Unit of Measure*", 
                                             ["", "Pieces", "Kg", "Litres", "Boxes", "Packets", "Meters", "Sets"],
                                             index=["", "Pieces", "Kg", "Litres", "Boxes", "Packets", "Meters", "Sets"].index(editing_item.unit_of_measure if editing_item else ""))
            location = st.text_input("Storage Location", value=editing_item.location if editing_item else "")
        
        description = st.text_area("Description", value=editing_item.description if editing_item else "")
        
        # Stock Information
        st.subheader("📦 Stock Information")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            current_stock = st.number_input("Current Stock*", 
                                             min_value=0, 
                                             value=editing_item.current_stock if editing_item else 0)
        
        with col2:
            minimum_stock_level = st.number_input("Minimum Stock Level*", 
                                                 min_value=0, 
                                                 value=editing_item.minimum_stock_level if editing_item else 0)
        
        with col3:
            maximum_stock_level = st.number_input("Maximum Stock Level", 
                                                 min_value=0, 
                                                 value=editing_item.maximum_stock_level if editing_item else 0)
        
        with col4:
            reorder_point = st.number_input("Reorder Point", 
                                             min_value=0, 
                                             value=editing_item.reorder_point if editing_item else 0)
        
        # Financial Information
        st.subheader("💰 Financial Information")
        col1, col2 = st.columns(2)
        
        with col1:
            unit_cost = st.number_input("Unit Cost (KES)*", 
                                         min_value=0.0, 
                                         value=editing_item.unit_cost if editing_item else 0.0,
                                         format="%.2f")
        
        with col2:
            selling_price = st.number_input("Selling Price (KES)", 
                                             min_value=0.0, 
                                             value=editing_item.selling_price if editing_item else 0.0,
                                             format="%.2f")
        
        # Display calculated total value
        if current_stock and unit_cost:
            total_value = current_stock * unit_cost
            st.info(f"Total Inventory Value: KES {total_value:,.2f}")
        
        # Supplier Information
        st.subheader("🏢 Supplier Information")
        col1, col2 = st.columns(2)
        
        with col1:
            primary_supplier = st.text_input("Primary Supplier", value=editing_item.primary_supplier if editing_item else "")
        
        with col2:
            shelf_life_days = st.number_input("Shelf Life (days, 0 for non-perishable)", 
                                             min_value=0, 
                                             value=editing_item.shelf_life_days if editing_item else 0)
        
        # Item Properties
        st.subheader("⚙️ Item Properties")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            is_consumable = st.checkbox("Consumable Item", value=editing_item.is_consumable if editing_item else True)
        
        with col2:
            requires_prescription = st.checkbox("Requires Prescription", value=editing_item.requires_prescription if editing_item else False)
        
        with col3:
            status = st.selectbox("Status", 
                                 ["Active", "Inactive", "Discontinued"],
                                 index=["Active", "Inactive", "Discontinued"].index(editing_item.status if editing_item else "Active"))
        
        notes = st.text_area("Additional Notes", value=editing_item.notes if editing_item else "")
        
        # Form submission
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.form_submit_button("💾 Save Item", type="primary"):
                # Validation
                if not item_name or not item_code or not category or not unit_of_measure or not unit_cost:
                    st.error("Please fill in all required fields (marked with *)")
                else:
                    # Create or update item
                    if editing_item:
                        item = editing_item
                    else:
                        item = InventoryItem()
                    
                    # Update item data
                    item.item_name = item_name
                    item.item_code = item_code
                    item.barcode = barcode
                    item.description = description
                    item.category = category
                    item.sub_category = sub_category
                    item.brand = brand
                    item.model = model
                    item.current_stock = current_stock
                    item.minimum_stock_level = minimum_stock_level
                    item.maximum_stock_level = maximum_stock_level
                    item.reorder_point = reorder_point
                    item.unit_of_measure = unit_of_measure
                    item.unit_cost = unit_cost
                    item.selling_price = selling_price
                    item.total_value = current_stock * unit_cost
                    item.primary_supplier = primary_supplier
                    item.location = location
                    item.shelf_life_days = shelf_life_days
                    item.status = status
                    item.is_consumable = is_consumable
                    item.requires_prescription = requires_prescription
                    item.notes = notes
                    item.last_updated = datetime.now()
                    
                    if not editing_item:
                        item.created_date = datetime.now()
                    
                    # Save item
                    if data_manager.save_inventory_item(item):
                        st.success(f"✅ Item {'updated' if editing_item else 'added'} successfully!")
                        if 'editing_item_id' in st.session_state:
                            del st.session_state.editing_item_id
                        st.rerun()
                    else:
                        st.error("❌ Failed to save item")
        
        with col2:
            if st.form_submit_button("🔄 Clear Form"):
                if 'editing_item_id' in st.session_state:
                    del st.session_state.editing_item_id
                st.rerun()
        
        with col3:
            if editing_item and st.form_submit_button("❌ Cancel Edit"):
                if 'editing_item_id' in st.session_state:
                    del st.session_state.editing_item_id
                st.rerun()

elif page == "Stock Movements":
    st.markdown('<h2 class="section-header">Stock Movements</h2>', unsafe_allow_html=True)
    
    # Tab selection
    tab1, tab2, tab3 = st.tabs(["Stock In", "Stock Out", "Transaction History"])
    
    with tab1:
        st.subheader("📥 Stock In")
        
        inventory_items = data_manager.load_inventory()
        
        if not inventory_items:
            st.warning("No inventory items found. Please add items first.")
        else:
            with st.form("stock_in_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    item_options = [f"{item.item_name} ({item.item_code})" for item in inventory_items]
                    selected_item = st.selectbox("Select Item", item_options)
                    
                    quantity = st.number_input("Quantity to Add", min_value=1, value=1)
                    
                    unit_cost = st.number_input("Unit Cost (KES)", min_value=0.0, format="%.2f")
                
                with col2:
                    supplier_name = st.text_input("Supplier Name")
                    
                    invoice_number = st.text_input("Invoice Number")
                    
                    batch_number = st.text_input("Batch Number (optional)")
                    
                    expiry_date = st.date_input("Expiry Date (if applicable)", value=None)
                
                reason = st.text_area("Reason/Notes")
                
                if st.form_submit_button("➕ Add Stock"):
                    if selected_item and quantity and unit_cost:
                        st.success(f"Added {quantity} units to {selected_item.split('(')[0].strip()}")
                        # Implementation would update the inventory item
                    else:
                        st.error("Please fill in all required fields")
    
    with tab2:
        st.subheader("📤 Stock Out")
        
        if not inventory_items:
            st.warning("No inventory items found. Please add items first.")
        else:
            with st.form("stock_out_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    # Only show items with available stock
                    available_items = [item for item in inventory_items if item.current_stock > 0]
                    item_options = [f"{item.item_name} ({item.item_code}) - Available: {item.current_stock}" for item in available_items]
                    
                    selected_item = st.selectbox("Select Item", item_options)
                    
                    if selected_item:
                        # Get max available stock for validation
                        item_name = selected_item.split('(')[0].strip()
                        selected_inventory_item = next(item for item in available_items if item.item_name == item_name)
                        max_quantity = selected_inventory_item.current_stock
                        
                        quantity = st.number_input(f"Quantity to Remove (Max: {max_quantity})", 
                                                 min_value=1, max_value=max_quantity, value=1)
                
                with col2:
                    reason = st.selectbox("Reason", 
                                         ["Patient Use", "Staff Use", "Expired", "Damaged", "Transfer", "Other"])
                    
                    requested_by = st.text_input("Requested By")
                    
                    department = st.text_input("Department/Ward")
                
                notes = st.text_area("Additional Notes")
                
                if st.form_submit_button("➖ Remove Stock"):
                    if selected_item and quantity and reason:
                        st.success(f"Removed {quantity} units from {selected_item.split('(')[0].strip()}")
                        # Implementation would update the inventory item
                    else:
                        st.error("Please fill in all required fields")
    
    with tab3:
        st.subheader("📊 Transaction History")
        
        # Date range filter
        col1, col2, col3 = st.columns(3)
        
        with col1:
            start_date = st.date_input("From Date", value=date.today() - timedelta(days=30))
        
        with col2:
            end_date = st.date_input("To Date", value=date.today())
        
        with col3:
            transaction_type_filter = st.selectbox("Transaction Type", 
                                                 ["All", "Stock In", "Stock Out", "Transfer", "Adjustment"])
        
        # Display transaction history (placeholder)
        st.info("Transaction history will be displayed here when transactions are recorded")

elif page == "Reports":
    st.markdown('<h2 class="section-header">Inventory Reports</h2>', unsafe_allow_html=True)
    
    inventory_items = data_manager.load_inventory()
    
    if not inventory_items:
        st.info("No inventory data available for reports")
    else:
        # Report options
        report_type = st.selectbox(
            "Select Report Type",
            ["Current Stock Report", "Low Stock Report", "Valuation Report", "Category Analysis"]
        )
        
        if report_type == "Current Stock Report":
            # Create current stock report
            stock_data = []
            for item in inventory_items:
                stock_data.append({
                    "Item Code": item.item_code,
                    "Item Name": item.item_name,
                    "Category": item.category,
                    "Current Stock": item.current_stock,
                    "Unit": item.unit_of_measure,
                    "Unit Cost": item.unit_cost,
                    "Total Value": item.calculate_total_value(),
                    "Status": item.get_stock_status(),
                    "Location": item.location,
                    "Supplier": item.primary_supplier
                })
            
            df = pd.DataFrame(stock_data)
            st.dataframe(df, use_container_width=True)
            
            # Summary statistics
            st.subheader("📊 Summary")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Items", len(inventory_items))
            
            with col2:
                total_value = sum(item.calculate_total_value() for item in inventory_items)
                st.metric("Total Value", f"KES {total_value:,.2f}")
            
            with col3:
                categories = len(set(item.category for item in inventory_items if item.category))
                st.metric("Categories", categories)
            
            # Download button
            csv = df.to_csv(index=False)
            st.download_button("📥 Download Stock Report", csv, "stock_report.csv", "text/csv")
        
        elif report_type == "Low Stock Report":
            # Low stock items
            low_stock_items = [item for item in inventory_items if item.is_below_minimum()]
            
            if not low_stock_items:
                st.success("No items below minimum stock level!")
            else:
                low_stock_data = []
                for item in low_stock_items:
                    low_stock_data.append({
                        "Item Name": item.item_name,
                        "Category": item.category,
                        "Current Stock": item.current_stock,
                        "Minimum Level": item.minimum_stock_level,
                        "Shortage": item.minimum_stock_level - item.current_stock,
                        "Unit Cost": item.unit_cost,
                        "Reorder Value": (item.minimum_stock_level - item.current_stock) * item.unit_cost,
                        "Supplier": item.primary_supplier
                    })
                
                df = pd.DataFrame(low_stock_data)
                st.dataframe(df, use_container_width=True)
                
                total_reorder_value = sum(row["Reorder Value"] for row in low_stock_data)
                st.metric("Total Reorder Value", f"KES {total_reorder_value:,.2f}")
                
                # Download button
                csv = df.to_csv(index=False)
                st.download_button("📥 Download Low Stock Report", csv, "low_stock_report.csv", "text/csv")

# Footer
st.markdown("---")
st.markdown(
    '<p style="text-align: center; color: #666;">Victory Rehabilitation Centre - Inventory Management System</p>',
    unsafe_allow_html=True
)
