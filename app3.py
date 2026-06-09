import streamlit as st
import pandas as pd
import os

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Image
)

from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO
from datetime import datetime

from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# -----------------------------
# FONT REGISTRATION (FIX FOR RS SYMBOL)
# -----------------------------
FONT_NAME = "Helvetica"
try:
    pdfmetrics.registerFont(TTFont('DejaVuSans', 'DejaVuSans.ttf'))
    FONT_NAME = "DejaVuSans"
except:
    try:
        pdfmetrics.registerFont(TTFont('Arial', 'Arial.ttf'))
        FONT_NAME = "Arial"
    except:
        FONT_NAME = "Helvetica"

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="Product Price Calculator",
    page_icon="👕",
    layout="wide"
)

# -----------------------------
# TOTAL DISABLE KEYBOARD & TYPING (CSS INJECTION)
# -----------------------------
# This completely kills pointer/type events on the embedded selectbox input text field.
# It makes it act like a pure un-typable drop menu on laptops, tablets, and phones.
st.markdown(
    """
    <style>
    /* Prevent mouse/keyboard selection from activating the cursor or keypad typing */
    div[data-baseweb="select"] input {
        pointer-events: none !important;
        caret-color: transparent !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# -----------------------------
# HEADER
# -----------------------------
try:
    st.image("Rudra.webp", width=200)
except:
    pass

st.title("Product Price Calculator")

col_input1, col_input2 = st.columns(2)
with col_input1:
    customer_name = st.text_input("Client Name", value="Valued Customer")
with col_input2:
    school_name = st.text_input("School/Company Name", value="Rudra Apparel Client")

# -----------------------------
# LOAD DATA
# -----------------------------
price_df = pd.read_excel(
    "Prices.xlsx",
    sheet_name="Price_Master"
)

addons_df = pd.read_excel(
    "Prices.xlsx",
    sheet_name="Addons_Master"
)

# -----------------------------
# PDF FUNCTION
# -----------------------------
def generate_pdf(results_dataframe, priced_addons_list, actual_addons_list):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer)
    styles = getSampleStyleSheet()
    
    styles['Normal'].fontName = FONT_NAME
    styles['Title'].fontName = FONT_NAME
    styles['Heading2'].fontName = FONT_NAME
    
    elements = []

    try:
        logo = Image("Rudra.webp", width=140, height=80)
        elements.append(logo)
    except:
        pass

    elements.append(Paragraph("<b>QUOTATION</b>", styles["Title"]))
    elements.append(Spacer(1, 10))
    
    elements.append(Paragraph(f"<b>Client Name:</b> {customer_name}", styles["Normal"]))
    elements.append(Paragraph(f"<b>Company/School:</b> {school_name}", styles["Normal"]))
    elements.append(Paragraph(f"<b>Date:</b> {datetime.now().strftime('%d-%m-%Y')}", styles["Normal"]))
    elements.append(Spacer(1, 15))

    elements.append(Paragraph("<b>PRICE BY SIZE</b>", styles["Heading2"]))

    all_sizes = []
    all_rates = []

    for _, row in results_dataframe.iterrows():
        all_sizes.append(str(row["Size"]))
        all_rates.append(f"Rs {row['Final Rate']:,.0f}")

    shared_table_style = TableStyle([
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
        ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ])

    split_index = len(all_sizes)
    for idx, size_str in enumerate(all_sizes):
        digits = "".join([char for char in size_str if char.isdigit()])
        if digits and int(digits) >= 34:
            split_index = idx
            break

    part1_sizes = ["Size"] + all_sizes[:split_index]
    part1_rates = ["Rate"] + all_rates[:split_index]
    
    table_data_1 = [part1_sizes, part1_rates]
    price_table_1 = Table(table_data_1)
    price_table_1.setStyle(shared_table_style)
    elements.append(price_table_1)

    if split_index < len(all_sizes):
        elements.append(Spacer(1, 12))
        part2_sizes = ["Size"] + all_sizes[split_index:]
        part2_rates = ["Rate"] + all_rates[split_index:]
        
        table_data_2 = [part2_sizes, part2_rates]
        price_table_2 = Table(table_data_2)
        price_table_2.setStyle(shared_table_style)
        elements.append(price_table_2)

    if priced_addons_list or actual_addons_list:
        elements.append(Spacer(1, 15))
        elements.append(Paragraph("<b>ADDON CHARGES</b>", styles["Heading2"]))
        
        for item in priced_addons_list:
            elements.append(Paragraph(f"• {item}", styles["Normal"]))
            
        for addon in actual_addons_list:
            elements.append(Paragraph(f"• {addon} : Actual", styles["Normal"]))

    elements.append(Spacer(1, 20))
    elements.append(Paragraph("<b>IMPORTANT NOTES</b>", styles["Heading2"]))
    elements.append(Paragraph("• Prices are exclusive of GST.", styles["Normal"]))
    elements.append(Paragraph("• Printing, DTF, Embroidery and other Actual charges will be charged separately.", styles["Normal"]))
    elements.append(Paragraph("• Quotation valid for 15 days from issue date.", styles["Normal"]))
    elements.append(Paragraph("• Rates are subject to material availability.", styles["Normal"]))

    elements.append(Spacer(1, 20))
    elements.append(Paragraph("<b>Rudra Apparel</b>", styles["Heading2"]))
    elements.append(Paragraph("<b>Phone:</b> +91 9022414832 / +91 9892390009", styles["Normal"]))
    elements.append(Paragraph("<b>Address:</b> 20,Gaurav Industrial Estate, Bharat Coal Compound, Kale Marg, near Bail Bazar, Kamani, Kurla, Mumbai 400070, Maharashtra,India", styles["Normal"]))

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()

    return pdf

# -----------------------------
# PRODUCT
# -----------------------------
products = price_df["Product"].dropna().unique()

col1, col2 = st.columns(2)
with col1:
    product = st.selectbox("Product", products)

# -----------------------------
# MATERIAL
# -----------------------------
materials = (
    price_df[price_df["Product"] == product]["Material"]
    .dropna()
    .unique()
)

with col2:
    material = st.selectbox("Material", materials)

# -----------------------------
# SIZE
# -----------------------------
sizes_df = price_df[
    (price_df["Product"] == product)
    &
    (price_df["Material"] == material)
].copy()

quantity = 1

# -----------------------------
# ADDONS
# -----------------------------
st.subheader("Addons")

available_addons = (
    addons_df[
        addons_df["Product"] == product
    ]["Addon"]
    .dropna()
    .unique()
    .tolist()
)

if "Nothing" not in available_addons:
    available_addons.insert(0, "Nothing")

if "addon_count" not in st.session_state:
    st.session_state.addon_count = 1

selected_addons = []

for i in range(st.session_state.addon_count):
    addon = st.selectbox(
        f"Addon {i+1}",
        available_addons,
        key=f"addon_{i}"
    )
    selected_addons.append(addon)

col_add1, col_add2 = st.columns(2)
with col_add1:
    if st.button("➕ Add Addon"):
        st.session_state.addon_count += 1
        st.rerun()

with col_add2:
    if (
        st.button("➖ Remove Addon")
        and st.session_state.addon_count > 1
    ):
        st.session_state.addon_count -= 1
        st.rerun()

# -----------------------------
# DUPLICATE ADDON CHECK
# -----------------------------
actual_selected = [a for a in selected_addons if a != "Nothing"]

if len(actual_selected) != len(set(actual_selected)):
    st.error("❌ Duplicate Addons Not Allowed")
    st.stop()

# -----------------------------
# ADDON TOTAL
# -----------------------------
addon_total = 0
actual_addons = []
priced_addons = []

for addon in selected_addons:
    if addon == "Nothing":
        continue

    addon_row = addons_df[
        (addons_df["Product"] == product)
        &
        (addons_df["Addon"] == addon)
    ]

    if addon_row.empty:
        continue

    addon_price = addon_row.iloc[0]["Price"]
    price_text = str(addon_price).strip().lower()

    if price_text == "actual":
        actual_addons.append(addon)
    else:
        try:
            addon_price = float(addon_price)
            addon_total += addon_price
            priced_addons.append(f"{addon} : Rs {addon_price:,.0f}/-")
        except ValueError:
            actual_addons.append(addon)

# -----------------------------
# BASE PRICE
# -----------------------------
st.divider()
st.subheader("Price By Size")

results = []
for _, row in sizes_df.iterrows():
    base_price = float(row["Price"])
    final_rate = base_price + addon_total

    results.append(
        {
            "Size": row["Size"],
            "Base Price": base_price,
            "Addon Total": addon_total,
            "Final Rate": final_rate
        }
    )

results_df = pd.DataFrame(results)
st.dataframe(results_df, use_container_width=True)

# -----------------------------
# ADDON DISPLAY
# -----------------------------
for item in priced_addons:
    st.write(item)

if actual_addons:
    st.warning(" + ".join(actual_addons) + " Actual")

# -----------------------------
# DOWNLOAD BUTTON
# -----------------------------
st.divider()

file_clean_name = school_name.replace(" ", "_") if school_name else "Client"

try:
    pdf_data = generate_pdf(results_df, priced_addons, actual_addons)
    st.download_button(
        label="📄 Download Quotation PDF",
        data=pdf_data,
        file_name=f"Quotation_{file_clean_name}.pdf",
        mime="application/pdf"
    )
except Exception as e:
    st.error(f"Could not construct PDF dynamically: {e}")