import streamlit as st
from inputs import read_pdf, split_jds, check_inputs

st.set_page_config(page_title="SWORD U", page_icon="assets/logo.jpg")
st.image("assets/title_card.jpg", width="stretch")
st.caption("Sharpen your skills. Close the gap between your syllabus and the job.")
st.info("Your text is sent to Google's Gemini API. Don't paste personal data.")

role = st.text_input("Target role", placeholder="e.g. Data Analyst")
pdf = st.file_uploader("Syllabus PDF (optional)", type=["pdf"])
syllabus = st.text_area("Or paste your syllabus text", height=200)
jd_raw = st.text_area(
    "Paste job descriptions for this role. Put a line with only --- between them.",
    height=300,
)

if st.button("Enter the arena ⚔️"):
    if pdf:
        try:
            syllabus = read_pdf(pdf)
        except ValueError as e:
            st.error(str(e))
            st.stop()
        except Exception:
            st.error("That file couldn't be read as a PDF. Try another file or paste the text.")
            st.stop()

    jds = split_jds(jd_raw)
    errors = check_inputs(role, syllabus, jds)

    if errors:
        for e in errors:
            st.error(e)
    else:
        st.session_state["data"] = {
            "role": role.strip(),
            "syllabus": syllabus.strip(),
            "jds": jds,
        }
        st.success(f"Loaded {len(jds)} job descriptions for {role.strip()}.")
        if len(jds) < 10:
            st.warning("Fewer than 10 JDs. Results will be less reliable.")