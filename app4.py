# this file generates the quotation pdf in approx 55 seconds, since it has to upload the images and append them to the pdf.



from reportlab.lib import styles, colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image, HRFlowable, Table, TableStyle, PageBreak)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from reportlab.lib.pagesizes import letter



import streamlit as st
import pandas as pd
import os
import requests
import base64

from io import BytesIO
from datetime import datetime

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
response = requests.get("https://script.google.com/macros/s/AKfycbwp-RxKT8lsIpzdpQzq62LNn8gov-9u410-Nk0REmQ9HlHdqUL4Vk8kgHYws5eXVIjtkw/exec")

data = response.json()

price_df = pd.DataFrame(data["prices"])
addons_df = pd.DataFrame(data["addons"])
# -----------------------------
# PDF GENERATION FUNCTION   
# -----------------------------

def generate_pdf(results_dataframe, 
                priced_addons_list, 
                actual_addons_list, 
                quote_id, 
                uploaded_images=None, 
                customer_name=f"{customer_name}", 
                school_name=f"{school_name}", 
                FONT_NAME="Helvetica"):
    buffer = BytesIO()
    
    # 54pt margin translates to 0.75 inches
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        topMargin=15,
        bottomMargin=15,
        leftMargin=40,
        rightMargin=40
    )

    styles = getSampleStyleSheet()
    
    # Custom heading styles for titles and sections
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName=f"{FONT_NAME}-Bold",
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#1A365D"),
        alignment=1 # Center
    )
    
    section_heading = ParagraphStyle(
        'SectionHeading',
        parent=styles['Normal'],
        fontName=f"{FONT_NAME}-Bold",
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#0F2C59")
    )
    
    cell_style = ParagraphStyle(
        'CellText',
        parent=styles['Normal'],
        fontName=FONT_NAME,
        fontSize=10,
        leading=14
    )
    
    cell_style_bold = ParagraphStyle(
        'CellTextBold',
        parent=styles['Normal'],
        fontName=f"{FONT_NAME}-Bold",
        fontSize=10,
        leading=14
    )

    elements = []

    # -----------------------------
    # LOGO
    # -----------------------------
    try:
        logo = Image("Rudra.webp", width=80, height=50)
        logo.hAlign = 'LEFT'
        elements.append(logo)
    except:
        pass

    elements.append(Spacer(1, 12))

    # -----------------------------
    # TITLE BANNER
    # -----------------------------
    elements.append(
        Paragraph(
            f'Quotation for <font color="#0F2C59"><b>{customer_name}</b></font><br/>'
            f'<font size="18" color="#555555">from <b>{school_name}</b></font>', 
            title_style
        )
    )

    elements.append(Spacer(1, 12))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#CCCCCC"), spaceBefore=5, spaceAfter=20))

    # -----------------------------
    # CLIENT DETAILS TABLE
    # -----------------------------
    details_data = [
        [Paragraph("👤 &nbsp; Client Name", cell_style), Paragraph(f": &nbsp; <b>{customer_name}</b>", cell_style)],

        [Paragraph("🏢 &nbsp; Company/School", cell_style), Paragraph(f": &nbsp; <b>{school_name}</b>", cell_style)],

        [Paragraph("📅 &nbsp; Date", cell_style), Paragraph(f": &nbsp; <b>{datetime.now().strftime('%d-%m-%Y %I:%M %p')}</b>", cell_style)],
        
        [Paragraph("📄 &nbsp; Quotation ID", cell_style), Paragraph(f": &nbsp; <b>{quote_id}</b>", cell_style)],
    ]
    
    details_table = Table(details_data, colWidths=[150, 350], hAlign='LEFT')
    details_table.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("BOTTOMPADDING", (0,0), (-1,-1), 2),
        ("TOPPADDING", (0,0), (-1,-1), 2),
    ]))
    elements.append(details_table)

    elements.append(Spacer(1, 10))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#CCCCCC"), spaceBefore=5, spaceAfter=20))

    # -----------------------------
    # PRICE SECTION HEADER
    # -----------------------------
    elements.append(Paragraph("<u>Price by Size</u>", section_heading))
    elements.append(Spacer(1, 12))

    # Transform DataFrame rows into a clean, wrapped structure
    items = list(results_dataframe.iterrows())
    
    # We chunk sizes into sets of maximum 7 columns per table block to fit perfectly
    chunk_size = 7
    for i in range(0, len(items), chunk_size):
        chunk = items[i:i+chunk_size]
        
        size_row = [Paragraph("<b>Size</b>", cell_style_bold)]
        rate_row = [Paragraph("<b>Rate</b>", cell_style_bold)]
        
        for _, row in chunk:
            size_row.append(Paragraph(str(row["Size"]), cell_style))
            rate_row.append(Paragraph(f"Rs {int(row['Final Rate'])}", cell_style))
            
        # Dynamically distribute width across the page width
        col_width = 460 / (len(chunk) + 1)
        widths = [col_width] * (len(chunk) + 1)
        
        price_table = Table([size_row, rate_row], colWidths=widths, hAlign='LEFT')
        price_table.setStyle(TableStyle([
            ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#B0C4DE")),
            ("ALIGN", (0,0), (-1,-1), "CENTER"),
            ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
            ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#F5F7FA")),
            ("TOPPADDING", (0,0), (-1,-1), 8),
            ("BOTTOMPADDING", (0,0), (-1,-1), 8),
        ]))
        
        elements.append(price_table)
        elements.append(Spacer(1, 9))

    elements.append(Spacer(1, 9))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#CCCCCC"), spaceBefore=5, spaceAfter=20))


    # -----------------------------
# IMPORTANT NOTES + REFERENCE IMAGES
# -----------------------------

    elements.append(
        Paragraph("<u>Important Notes</u>", section_heading)
    )

    elements.append(Spacer(1, 9))

    notes_text = """
    • Prices are exclusive of GST.<br/>
    <br/>
    • Quotation valid for 15 days from issue date.<br/>
    <br/>
    • Rates are subject to material availability.<br/>
    <br/>
    • Rates are exclusive of the delivery charges.
    """

    notes_para = Paragraph(
        notes_text,
        cell_style
    )

    # -----------------------------
    # IMAGE GRID
    # -----------------------------

    image_cells = []

    if uploaded_images:

        import tempfile

        for img in uploaded_images[:5]:

            try:

                temp_file = tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".jpg"
                )

                temp_file.write(
                    img.getvalue()
                )

                temp_file.close()

                pdf_image = Image(
                    temp_file.name,
                    width=60,
                    height=45
                )

                image_cells.append(pdf_image)

            except:
                pass

    while len(image_cells) < 6:
        image_cells.append("")

    image_table = Table(
        [
            image_cells[:3],
            image_cells[3:6]
        ],
        colWidths=[85,85,85]
    )

    image_table.setStyle(
        TableStyle([
            ("GRID",(0,0),(-1,-1),0.5,colors.lightgrey),
            ("ALIGN",(0,0),(-1,-1),"CENTER"),
            ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
        ])
    )

    notes_images_table = Table(
        [
            [notes_para, image_table]
        ],
        colWidths=[230,220]
    )

    notes_images_table.setStyle(
        TableStyle([
            ("VALIGN",(0,0),(-1,-1),"TOP"),
        ])
    )

    elements.append(notes_images_table)

    elements.append(Spacer(1, 20))

    elements.append(
        HRFlowable(
            width="100%",
            thickness=0.5,
            color=colors.HexColor("#CCCCCC")
        )
    )

    elements.append(Spacer(1, 20))

    # -----------------------------
    # MODERN MULTI-COLUMN FOOTER
    # -----------------------------
    footer_style = ParagraphStyle('FooterText', parent=styles['Normal'], fontName=FONT_NAME, fontSize=9, leading=13, textColor=colors.HexColor("#333333"))
    footer_title = ParagraphStyle('FooterTitle', parent=styles['Normal'], fontName=f"{FONT_NAME}-Bold", fontSize=14, leading=18, textColor=colors.HexColor("#0F2C59"))
    
    left_footer = [
        Paragraph("<b>Rudra Apparel</b>", footer_title),
        Spacer(1, 8),
        Paragraph("📍 20, Gaurav Industrial Estate, Bharat Coal Compound,<br/>Kale Marg, Near Bail Bazar, Kamani, Kurla,<br/>Mumbai 400070", footer_style)
    ]
    
    right_footer = [
        Paragraph("📞 +91 9022414832", footer_style),
        Paragraph("📞 +91 9892390009", footer_style),
        Spacer(1, 4),
        Paragraph("🌐 www.rudraapparel.com", footer_style),
        Paragraph("📸 @rudraapparel", footer_style)
    ]
    
    footer_table = Table([[left_footer, right_footer]], colWidths=[280, 240])
    footer_table.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("ALIGN", (1,0), (1,0), "RIGHT"),
    ]))
    
    elements.append(footer_table)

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

price_list_string = ", ".join(
    [
        f"{row['Size']}-₹{int(row['Final Rate'])}"
        for _, row in results_df.iterrows()
    ]
)

addons_string = ", ".join(
    [
        addon
        for addon in selected_addons
        if addon != "Nothing"
    ]
)

# -----------------------------
# ADDON DISPLAY
# -----------------------------
for item in priced_addons:
    st.write(item)

if actual_addons:
    st.warning(" + ".join(actual_addons) + " Actual")

# -----------------------------
# ADD REFERENCE IMAGES
# -----------------------------

st.subheader("Reference Images (Max 5)")

uploaded_images = st.file_uploader(
    "Upload reference images",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True
)

if len(uploaded_images) > 5:
    st.error("Maximum 5 images allowed")
    st.stop()


# -----------------------------
# DOWNLOAD BUTTON
# -----------------------------

if st.button("Generate & Download Quotation"):

    # Get next quotation ID

    response = requests.post(
        "https://script.google.com/macros/s/AKfycbzyi1Vi97C2GvZ9lZxHhUWaq6tKW-K60DhNC-4r6nb1MCnM9CscBzy3RtzMcCFZF4P9/exec",
        json={
            "action": "get_quote_id"
        }
    )

    quote_id = response.json()["quote_id"]

    # Generate PDF

    pdf_data = generate_pdf(
        results_df,
        priced_addons,
        actual_addons,
        quote_id,
        uploaded_images
    )

    # Convert PDF to base64

    pdf_base64 = base64.b64encode(
        pdf_data
    ).decode("utf-8")

    #-----------------------------
    # IMAGE PAYLOAD
    # -----------------------------

    image_payload = []

    # st.write("DEBUG")
    # st.write(image_payload)

    if uploaded_images:
        for uploaded_file in uploaded_images:

            image_payload.append({
                "filename": uploaded_file.name,
                "content": base64.b64encode(
                    uploaded_file.getvalue()
                ).decode("utf-8")
            })

    # Save quotation

    payload = {
        "action": "save_quotation",
        "quote_id": quote_id,
        "date": datetime.now().strftime("%d-%m-%Y"),
        "time": datetime.now().strftime("%H:%M:%S"),
        "school_name": school_name,
        "client_name": customer_name,
        "product": product,
        "fabric": material,
        "addons": addons_string,
        "price_list": price_list_string,
        "pdf": pdf_base64,
        "images": image_payload,
    }

    requests.post(
        "https://script.google.com/macros/s/AKfycbzyi1Vi97C2GvZ9lZxHhUWaq6tKW-K60DhNC-4r6nb1MCnM9CscBzy3RtzMcCFZF4P9/exec",
        json=payload
    )

    st.success(
        f"Quotation Saved: {quote_id}"
    )

    st.download_button(
        label=f"📄 Download {quote_id}",
        data=pdf_data,
        file_name=f"{quote_id}_{customer_name}_{school_name}_{product}.pdf",
        mime="application/pdf"
    )