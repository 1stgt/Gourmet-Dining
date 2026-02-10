import streamlit as st
import os
import pandas as pd
import qrcode
from io import BytesIO
from database import init_db, get_menu, add_menu_item, place_order, get_orders, update_order_status, delete_menu_item
from auth import login_admin
from PIL import Image, ImageDraw, ImageFont
from streamlit_qrcode_scanner import qrcode_scanner

# Page config
st.set_page_config(page_title="Gourmet QR Menu", page_icon="🍴", layout="wide")

# Initialize database
init_db()

# Directory for images
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

# Custom CSS for restaurant styling
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .dish-card {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    .price-tag {
        color: #2e7d32;
        font-weight: bold;
        font-size: 1.2em;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #ff4b4b;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

# --- ROUTER ---
query_params = st.query_params
table_id = query_params.get("table", None)

def customer_view(table_id):
    st.title(f"🍴 Gourmet Menu - Table {table_id}")
    st.write("Scan, Order, and Enjoy!")

    menu_items = get_menu()
    
    if not menu_items:
        st.info("The kitchen is currently preparing the menu. Please check back soon!")
        return

    # Create columns for the menu grid
    cols = st.columns(3)
    
    for idx, item in enumerate(menu_items):
        item_id, name, price, img_path = item
        with cols[idx % 3]:
            st.markdown(f'''
                <div class="dish-card">
                    <h3>{name}</h3>
                    <p class="price-tag">₹{price}</p>
                </div>
            ''', unsafe_allow_html=True)
            
            if img_path and os.path.exists(img_path):
                st.image(img_path, use_container_width=True)
            else:
                st.image("https://via.placeholder.com/150?text=No+Image", use_container_width=True)
            
            qty = st.number_input(f"Quantity for {name}", min_value=1, max_value=10, key=f"qty_{item_id}")
            
            if st.button(f"Add {name} to Order", key=f"btn_{item_id}"):
                place_order(table_id, name, qty)
                st.success(f"Added {qty}x {name} to your order!")
                st.toast(f"✅ Order placed for {name}!")

def admin_side():
    st.title("👨‍🍳 Admin Dashboard")
    
    if login_admin():
        st.sidebar.success("Logged in as Admin")
        if st.sidebar.button("Logout"):
            st.session_state['connected'] = False
            st.rerun()

        tab1, tab2, tab3 = st.tabs(["📋 Menu Management", "🚚 Incoming Orders", "📱 QR Generator"])
        
        with tab1:
            st.header("Upload New Menu Item")
            with st.form("add_item_form", clear_on_submit=True):
                name = st.text_input("Dish Name")
                price = st.number_input("Price", min_value=0.0, step=10.0)
                uploaded_file = st.file_uploader("Upload Dish Image", type=['jpg', 'png', 'jpeg'])
                submit = st.form_submit_button("Add to Menu")
                
                if submit and name and price > 0:
                    img_path = None
                    if uploaded_file:
                        img_path = os.path.join(UPLOAD_DIR, uploaded_file.name)
                        with open(img_path, "wb") as f:
                            f.write(uploaded_file.getbuffer())
                    
                    add_menu_item(name, price, img_path)
                    st.success(f"Added {name} to menu!")
                    st.rerun()

            st.header("Current Menu")
            items = get_menu()
            if items:
                for item in items:
                    mid, mname, mprice, mimg = item
                    c1, c2, c3, c4 = st.columns([1,3,2,1])
                    with c1:
                        if mimg and os.path.exists(mimg):
                            st.image(mimg, width=100)
                    with c2:
                        st.subheader(mname)
                    with c3:
                        st.write(f"₹{mprice}")
                    with c4:
                        if st.button("Delete", key=f"del_{mid}"):
                            delete_menu_item(mid)
                            st.rerun()
            else:
                st.info("No items in menu.")

        with tab2:
            st.header("Orders Queue")
            orders = get_orders()
            if orders:
                df_orders = pd.DataFrame(orders, columns=["ID", "Table", "Item", "Qty", "Status"])
                
                for _, row in df_orders.iterrows():
                    with st.expander(f"Order #{row['ID']} - Table {row['Table']} ({row['Status']})"):
                        st.write(f"**Item:** {row['Item']} x {row['Qty']}")
                        status_options = ["Pending", "Preparing", "Served"]
                        current_status_idx = status_options.index(row['Status']) if row['Status'] in status_options else 0
                        
                        new_status = st.selectbox("Update Status", status_options, index=current_status_idx, key=f"status_{row['ID']}")
                        
                        if new_status != row['Status']:
                            update_order_status(row['ID'], new_status)
                            st.success(f"Updated order #{row['ID']} to {new_status}")
                            st.rerun()
            else:
                st.info("No incoming orders.")

        with tab3:
            st.header("Generate Table QR Codes")
            table_num = st.text_input("Enter Table Number", placeholder="e.g. 5")
            base_url = st.text_input("Base URL", value="http://localhost:8501")
            
            if st.button("Generate QR Code"):
                if table_num:
                    full_url = f"{base_url}/?table={table_num}"
                    
                    # Generate QR Code
                    qr = qrcode.QRCode(version=1, box_size=10, border=5)
                    qr.add_data(full_url)
                    qr.make(fit=True)
                    qr_img = qr.make_image(fill_color="black", back_color="white").convert('RGB')
                    
                    # Add Table Number Text on Top
                    width, height = qr_img.size
                    new_height = height + 100
                    combined_img = Image.new('RGB', (width, new_height), (255, 255, 255))
                    combined_img.paste(qr_img, (0, 100))
                    
                    draw = ImageDraw.Draw(combined_img)
                    try:
                        # Try to use a default font
                        font = ImageFont.truetype("arial.ttf", 60)
                    except:
                        font = ImageFont.load_default()
                    
                    text = f"TABLE {table_num}"
                    # Use textbbox to center text (modern Pillow way)
                    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
                    text_width = right - left
                    draw.text(((width - text_width) / 2, 20), text, fill="black", font=font)
                    
                    # Display
                    st.image(combined_img, caption=f"QR Code for Table {table_num}")
                    
                    # Download button
                    buf = BytesIO()
                    combined_img.save(buf, format="PNG")
                    st.download_button(
                        label=f"Download QR for Table {table_num}",
                        data=buf.getvalue(),
                        file_name=f"table_{table_num}_qr.png",
                        mime="image/png"
                    )
                else:
                    st.error("Please enter a table number.")
    else:
        st.info("Please login to access the admin panel.")

# Main navigation
if table_id:
    customer_view(table_id)
else:
    # If no table ID, show options (for testing/landing)
    st.sidebar.title("Navigation")
    choice = st.sidebar.radio("Go to", ["Home", "Admin Panel"])
    
    if choice == "Home":
        # Featured Hero Section
        st.markdown("""
            <div style="text-align: center; padding: 40px; background: linear-gradient(135deg, #1e1e2f 0%, #2d3436 100%); border-radius: 15px; color: white; margin-bottom: 30px; box-shadow: 0 10px 20px rgba(0,0,0,0.2);">
                <h1 style="font-size: 3.5em; margin-bottom: 10px; font-family: 'Outfit', sans-serif;">Gourmet Dining</h1>
                <p style="font-size: 1.4em; opacity: 0.9; font-weight: 300;">Elevating the Art of Ordering</p>
            </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns([3, 2], gap="large")
        
        with col1:
            st.image("https://images.unsplash.com/photo-1514362545857-3bc16c4c7d1b?auto=format&fit=crop&w=1200", 
                     caption="Luxury Dining at Your Fingertips", use_container_width=True)
            
            st.markdown("""
                <div style="padding: 20px; background-color: #ffffff; border-radius: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
                    <h3 style="color: #2c3e50;">📢 Experience Seamless Service</h3>
                    <ul style="list-style-type: none; padding-left: 0;">
                        <li style="margin-bottom: 10px;">✨ <b>Scan</b>: Point your camera at the table QR code.</li>
                        <li style="margin-bottom: 10px;">✨ <b>Order</b>: Browse our curated kitchen menu.</li>
                        <li style="margin-bottom: 10px;">✨ <b>Enjoy</b>: Your selection will be served shortly.</li>
                    </ul>
                </div>
            """, unsafe_allow_html=True)
            
            # Demo Shortcut Section
            st.write("")
            with st.expander("�️ Admin / Client Demo Tools"):
                st.info("Use this to showcase the menu system without a physical table QR.")
                demo_table = st.text_input("Simulate Table #", value="1")
                if st.button(f"🚀 Open Table {demo_table} Menu"):
                    st.query_params["table"] = demo_table
                    st.rerun()

        with col2:
            st.markdown("""
                <div style="background-color: #fff; padding: 25px; border-radius: 20px; border: 2px dashed #ff4b4b; text-align: center; margin-bottom: 20px;">
                    <h2 style="color: #ff4b4b; margin-top: 0; font-family: 'Outfit', sans-serif;">📷 Smart Scan</h2>
                    <p style="color: #636e72;">Securely link your session to your table</p>
                </div>
            """, unsafe_allow_html=True)
            
            # QR Scanner Component
            qr_code = qrcode_scanner(key='scanner')
            
            if qr_code:
                if "table=" in qr_code:
                    try:
                        table_val = qr_code.split("table=")[-1].split("&")[0]
                        st.query_params["table"] = table_val
                        st.toast(f"📍 Table {table_val} Verified!")
                        st.success(f"Redirecting to Table {table_val}...")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error parsing QR: {e}")
                else:
                    st.warning("QR detected, but no table ID found.")
                    st.write(f"Scanned: {qr_code}")
    else:
        admin_side()
