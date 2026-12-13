import re

import streamlit as st

from inputs import read_pdf, split_jds, check_inputs
from skills import syllabus_skills, jd_skills
from gaps import rank_gaps

st.set_page_config(page_title="SWORD U", page_icon="assets/logo.jpg")
st.image("assets/title_card.jpg", width="stretch")
st.caption("Sharpen your skills. Close the gap between your syllabus and the job.")
st.info("Your text is sent to Google's Gemini API. Don't paste personal data.")


@st.cache_data(show_spinner=False)
def extract(syllabus, jds):
    s = syllabus_skills(syllabus)
    j = jd_skills(jds)
    if not s or not any(j):
        raise ValueError("Couldn't find skills in the text. Check that you pasted a real syllabus and real job descriptions.")
    return s, j


role = st.text_input("Target role", placeholder="e.g. Data Analyst")
pdf = st.file_uploader("Syllabus PDF (optional)", type=["pdf"])
syllabus = st.text_area("Or paste your syllabus text", height=200)
jd_raw = st.text_area(
    "Paste job descriptions for this role. Put a line with only --- between them.",
    height=300,
)

if st.button("Enter the arena ⚔️"):
    st.session_state.pop("result", None)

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
        if len(jds) < 10:
            st.warning("Fewer than 10 JDs. Results will be less reliable.")
        try:
            with st.spinner("Reading your syllabus and the job descriptions..."):
                s_skills, j_skills = extract(syllabus.strip(), jds)
            st.session_state["run"] = st.session_state.get("run", 0) + 1
            st.session_state["result"] = {
                "role": role.strip(),
                "syllabus_skills": s_skills,
                "jd_skills": j_skills,
            }
        except ValueError as e:
            st.error(str(e))
        except Exception as e:
            st.error(f"The AI service had a problem ({type(e).__name__}). Wait a minute and try again.")

result = st.session_state.get("result")
if result:
    raw = st.text_area(
        "Your skills (edit freely)",
        value=", ".join(result["syllabus_skills"]),
        key=f"skills_{st.session_state['run']}",
        help="Starts with what your syllabus teaches. Remove wrong ones. Add skills from projects, courses or certificates. Separate with commas.",
    )
    my_skills = list(dict.fromkeys(
        s.strip().lower() for s in re.split(r"[,\n]", raw) if 0 < len(s.strip()) <= 40
    ))[:200]
    if not my_skills:
        st.warning("Add at least one skill to see your gaps.")
        st.stop()

    strict = st.slider(
        "Match strictness", 0.5, 0.9, 0.6, 0.05,
        help="Higher = a skill must look more alike to count as covered.",
    )
    df = rank_gaps(my_skills, result["jd_skills"], strict)
    df = df.rename(columns={"Closest in syllabus": "Closest of your skills"})
    gaps = df[df["Status"] == "Gap"]
    covered = df[df["Status"] == "Covered"]

    sharpness = round(100 * covered["JDs asking"].sum() / df["JDs asking"].sum())
    st.metric(
        "Blade sharpness", f"{sharpness}%",
        help="How much of what employers ask for you already cover, weighted by how often each skill appears.",
    )

    st.subheader(f"{result['role']}: your skill gaps")
    st.caption(f"Based on the {len(result['jd_skills'])} JDs you pasted, not the whole job market.")
    if gaps.empty:
        st.success("No gaps found. You cover everything in these JDs.")
    else:
        st.bar_chart(gaps.head(10).set_index("Skill")["JDs asking"])
        st.dataframe(gaps, hide_index=True)

    with st.expander("Skills you already cover"):
        st.dataframe(covered, hide_index=True)