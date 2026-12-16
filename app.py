
import streamlit as st
from PIL import Image

st.set_page_config(
    page_title="Multi-Crop Disease Detection",
    page_icon="🌱",
    layout="wide"
)

st.title("🌱 Multi-Crop Disease Detection System")
st.write("Upload a crop leaf image to detect its disease.")

st.subheader("Select Your Crop")

crop = st.selectbox(
    "Choose Crop Type",
    ["Wheat", "Rice", "Maize", "Barley"]
)

st.write("Selected Crop:", crop)

st.divider()

st.subheader("Upload Leaf Image")

uploaded_file = st.file_uploader(
    "Choose a leaf image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:
    image = Image.open(uploaded_file).convert("RGB")

    st.image(
        image,
        caption=f"Uploaded {crop} Leaf",
        use_container_width=True
    )

    st.success("Image uploaded successfully!")

    st.info(f"Selected Crop: {crop}")

