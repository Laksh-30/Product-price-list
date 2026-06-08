# import streamlit as st
# import pandas as pd

# st.set_page_config(
#     page_title="Uniform Price Calculator",
#     page_icon="👕",
#     layout="wide"
# )

# st.image("logo.png", width=200)

# st.title("Uniform Price Calculator")

# price_df = pd.read_excel(
#     "prices.xlsx",
#     sheet_name="Price_Master"
# )

# price_df = pd.read_excel(
#     "prices.xlsx",
#     sheet_name="Price_Master"
# )

# addons_df = pd.read_excel(
#     "prices.xlsx",
#     sheet_name="Addons_Master"
# )

# st.title("Product Price Calculator")

# # PRODUCT

# products = price_df["Product"].dropna().unique()

# product = st.selectbox(
#     "Select Product",
#     products
# )

# # MATERIAL

# materials = (
#     price_df[price_df["Product"] == product]
#     ["Material"]
#     .dropna()
#     .unique()
# )

# material = st.selectbox(
#     "Select Material",
#     materials
# )

# # SIZE

# sizes = (
#     price_df[
#         (price_df["Product"] == product)
#         &
#         (price_df["Material"] == material)
#     ]["Size"]
#     .dropna()
#     .unique()
# )

# size = st.selectbox(
#     "Select Size",
#     sizes
# )

# #QUANTITY

# quantity = st.number_input(
#     "Quantity",
#     min_value=1,
#     value=100
# )
# #ADDONS

# addons = (
#     addons_df[addons_df["Product"] == product]
#     ["Addon"]
#     .dropna()
#     .unique()
# )

# addon1 = st.selectbox(
#     "Addon 1",
#     addons
# )

# addon2 = st.selectbox(
#     "Addon 2",
#     addons
# )

# addon3 = st.selectbox(
#     "Addon 3",
#     addons
# )

# addon_total = 0

# for addon in [addon1, addon2, addon3]:

#     addon_row = addons_df[
#         (addons_df["Product"] == product)
#         &
#         (addons_df["Addon"] == addon)
#     ]

#     addon_price = addon_row.iloc[0]["Price"]

#     addon_total += addon_price

# #BASE PRICE

# matching_row = price_df[
#     (price_df["Product"] == product)
#     &
#     (price_df["Material"] == material)
#     &
#     (price_df["Size"] == size)
# ]

# base_price = matching_row.iloc[0]["Price"]
# final_rate = base_price + addon_total
# grand_total = final_rate * quantity

# # st.write("Product:", product)
# # st.write("Material:", material)
# # st.write("Size:", size)
# # st.write("Quantity:", quantity)

# st.success(f"Base Price: ₹{base_price}")
# st.success(f"Addons Total: ₹{addon_total}")
# st.success(f"Final Rate per Unit: ₹{final_rate}")
# st.success(f"Grand Total: ₹{grand_total}")