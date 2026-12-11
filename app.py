import streamlit as st
from llm import ask

st.set_page_config(page_title="SWORD U", page_icon="assets/logo.jpg")
st.image("assets/title_card.jpg", width="stretch")
st.caption("Sharpen your skills. Close the gap between your syllabus and the job.")

if st.button("Test Gemini connection"):
    try:
        st.success(ask("Reply with one short friendly sentence."))
    except Exception as e:
        st.error(f"Gemini call failed: {e}")