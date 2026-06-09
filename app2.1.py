import streamlit as st

import pandas as pd



from reportlab.platypus import (

    SimpleDocTemplate,

    Paragraph,

    Spacer,

    Image

)



from reportlab.lib.styles import getSampleStyleSheet

from io import BytesIO

from datetime import datetime



# -----------------------------

# PAGE CONFIG

# -----------------------------



st.set_page_config(

    page_title="Product Price Calculator",

    page_icon="👕",

    layout="wide"

)



# -----------------------------

# HEADER

# -----------------------------



st.image("Rudra.webp", width=200)

st.title("Product Price Calculator")

customer_name = st.text_input("Client Name")

school_name = st.text_input("School/Company Name")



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

def generate_pdf():



    buffer = BytesIO()



    doc = SimpleDocTemplate(buffer)



    styles = getSampleStyleSheet()



    elements = []



    # LOGO



    try:

        logo = Image("Rudra.webp", width=140, height=80)

        elements.append(logo)

    except:

        pass



    elements.append(

        Paragraph(

            "<b>QUOTATION</b>",

            styles["Title"]

        )

    )



    elements.append(Spacer(1, 10))



    quotation_id = datetime.now().strftime(

        "RU-%Y%m%d-%H%M"

    )



    elements.append(

        Paragraph(

            f"<b>Quotation ID:</b> {quotation_id}",

            styles["Normal"]

        )

    )



    elements.append(

        Paragraph(

            f"<b>Date:</b> {datetime.now().strftime('%d-%b-%Y')}",

            styles["Normal"]

        )

    )



    elements.append(

        Paragraph(

            f"<b>Client Name:</b> {customer_name}",

            styles["Normal"]

        )

    )



    elements.append(

        Paragraph(

            f"<b>School Name:</b> {school_name}",

            styles["Normal"]

        )

    )



    elements.append(Spacer(1, 15))



    elements.append(

        Paragraph(

            "<b>PRODUCT DETAILS</b>",

            styles["Heading2"]

        )

    )



    elements.append(

        Paragraph(

            f"Product : {product}",

            styles["Normal"]

        )

    )



    elements.append(

        Paragraph(

            f"Material : {material}",

            styles["Normal"]

        )

    )



    elements.append(

        Paragraph(

            f"Size : {size}",

            styles["Normal"]

        )

    )



    elements.append(

        Paragraph(

            f"Quantity : {quantity}",

            styles["Normal"]

        )

    )



    elements.append(Spacer(1, 15))



    elements.append(

        Paragraph(

            "<b>PRICE BREAKDOWN</b>",

            styles["Heading2"]

        )

    )



    elements.append(

        Paragraph(

            f"Base Price : Rs {base_price:,.0f}/-",

            styles["Normal"]

        )

    )



    elements.append(

        Paragraph(

            f"Addon Total : Rs {addon_total:,.0f}/-",

            styles["Normal"]

        )

    )



    elements.append(

        Paragraph(

            f"Final Rate : Rs {final_rate:,.0f}/-",

            styles["Normal"]

        )

    )



    elements.append(

        Paragraph(

            f"Grand Total : Rs {grand_total:,.0f}/-",

            styles["Normal"]

        )

    )



    if actual_addons:



        elements.append(Spacer(1, 15))



        elements.append(

            Paragraph(

                "<b>ACTUAL CHARGES</b>",

                styles["Heading2"]

            )

        )



        for addon in actual_addons:



            elements.append(

                Paragraph(

                    f"• {addon} - Actual",

                    styles["Normal"]

                )

            )



    elements.append(Spacer(1, 20))



    elements.append(

        Paragraph(

            "<b>IMPORTANT NOTES</b>",

            styles["Heading2"]

        )

    )



    elements.append(

        Paragraph(

            "• Prices are exclusive of GST.",

            styles["Normal"]

        )

    )



    elements.append(

        Paragraph(

            "• Printing, DTF, Embroidery and other Actual charges will be charged separately.",

            styles["Normal"]

        )

    )



    elements.append(

        Paragraph(

            "• Quotation valid for 15 days from issue date.",

            styles["Normal"]

        )

    )



    elements.append(

        Paragraph(

            "• Rates are subject to material availability.",

            styles["Normal"]

        )

    )



    elements.append(Spacer(1, 20))



    elements.append(

        Paragraph(

            "<b>Rudra Apparel</b>",

            styles["Heading2"]

        )

    )



    elements.append(

        Paragraph(

            "<b>Phone:</b> +91 9022414832",

            styles["Normal"]

        )

    )



    elements.append(

        Paragraph(

            "<b>Address:</b> 20,Gaurav Industrial Estate, Bharat Coal Compound, Kale Marg, near Bail Bazar, Kamani, Kurla, Mumbai 400070, Maharashtra,India",

            styles["Normal"]

        )

    )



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

    product = st.selectbox(

        "Product",

        products

    )



# -----------------------------

# MATERIAL

# -----------------------------



materials = (

    price_df[price_df["Product"] == product]["Material"]

    .dropna()

    .unique()

)



with col2:

    material = st.selectbox(

        "Material",

        materials

    )



# -----------------------------

# SIZE

# -----------------------------



sizes = (

    price_df[

        (price_df["Product"] == product)

        &

        (price_df["Material"] == material)

    ]["Size"]

    .dropna()

    .unique()

)



col3, col4 = st.columns(2)



with col3:

    size = st.selectbox(

        "Size",

        sizes

    )



with col4:

    quantity = st.number_input(

        "Quantity",

        min_value=1,

        value=100

    )



# -----------------------------

# ADDONS

# -----------------------------



addons = (

    addons_df[addons_df["Product"] == product]["Addon"]

    .dropna()

    .unique()

)



a1, a2, a3 = st.columns(3)



with a1:

    addon1 = st.selectbox(

        "Addon 1",

        addons

    )



with a2:

    addon2 = st.selectbox(

        "Addon 2",

        addons

    )



with a3:

    addon3 = st.selectbox(

        "Addon 3",

        addons

    )



# -----------------------------

# DUPLICATE ADDON CHECK

# -----------------------------



selected_addons = [addon1, addon2, addon3]



actual_addons = [

    addon

    for addon in selected_addons

    if addon != "Nothing"

]



if len(actual_addons) != len(set(actual_addons)):

    st.error("❌ Duplicate Addons Not Allowed")

    st.stop()



# -----------------------------



# ADDON TOTAL



# -----------------------------



addon_total = 0



actual_addons = []

priced_addons = []



for addon in [addon1, addon2, addon3]:



    addon_row = addons_df[

        (addons_df["Product"] == product)

        &

        (addons_df["Addon"] == addon)

]



    if addon_row.empty:

        continue



    addon_price = addon_row.iloc[0]["Price"]

    # st.write(addon, "=", addon_price)  //this line for debugging only



    price_text = str(addon_price).strip().lower()



    if price_text == "actual":



        actual_addons.append(addon)



    else:



        try:



            addon_price = float(addon_price)



            addon_total += addon_price



            priced_addons.append(

                f"{addon} | ₹{addon_price:,.0f}"

        )



        except ValueError:



            actual_addons.append(addon)

# st.write(priced_addons)//this line for debugging only

# -----------------------------



# BASE PRICE



# -----------------------------



matching_row = price_df[

(price_df["Product"] == product)

&

(price_df["Material"] == material)

&

(price_df["Size"] == size)

]



base_price = float(matching_row.iloc[0]["Price"])



# -----------------------------



# CALCULATIONS



# -----------------------------



final_rate = base_price + addon_total

grand_total = final_rate * quantity



# -----------------------------



# ADDON DISPLAY



# -----------------------------



for item in priced_addons:

    st.write(item)



if actual_addons:

    st.warning(

" + ".join(actual_addons) + " Actual"

)



# -----------------------------



# RESULTS



# -----------------------------



st.divider()



st.subheader("Price Breakdown")



r1, r2 = st.columns(2)



with r1:



    st.metric(

    "Base Price",

    f"₹{base_price:,.0f}"

)



    st.metric(

    "Addon Total",

    f"₹{addon_total:,.0f}"

)





with r2:



    st.metric(

    "Final Rate / Unit",

    f"₹{final_rate:,.0f}"

)



    st.metric(

    "Grand Total",

    f"₹{grand_total:,.0f}"

)



# -----------------------------



# DOWNLOAD BUTTON



# -----------------------------

st.divider()



pdf_data = generate_pdf()



st.download_button(

    label="📄 Download Quotation PDF",

    data=pdf_data,

    file_name=f"Quotation_{school_name}.pdf",

    mime="application/pdf"

)