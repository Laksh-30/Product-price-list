import streamlit as st
import pandas as pd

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

st.image("Rudra.png", width=200)
st.title("Product Price Calculator")
customer_name = st.text_input("Client Name"),
school_name = st.text_input("School Name"),

# -----------------------------
# LOAD DATA
# -----------------------------

price_df = pd.read_excel(
    "prices.xlsx",
    sheet_name="Price_Master"
)

addons_df = pd.read_excel(
    "prices.xlsx",
    sheet_name="Addons_Master"
)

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
