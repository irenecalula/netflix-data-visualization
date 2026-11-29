import streamlit as st
import sys

print("PYTHON BERJALAN")

st.set_page_config(page_title="Tes Streamlit")

st.title("TES STREAMLIT")
st.header("Aplikasi berhasil dimuat")
st.write("Streamlit berhasil ditampilkan!")

st.success("Jika kotak ini muncul, rendering berhasil.")

st.text(f"Python: {sys.version}")