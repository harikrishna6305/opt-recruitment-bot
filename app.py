import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(page_title="OPT Recruiter Dashboard", page_icon="🎯", layout="wide")

REQUIRED_COLUMNS = [
    "Candidate Name", "LinkedIn URL", "University", "Degree", "Graduation",
    "Location", "Work Authorization", "Open to Work", "Technology",
    "Experience", "Notes"
]

st.title("🎯 US OPT Student Recruitment Dashboard")
st.caption("Source and organize candidate leads, review profile links, and prepare personalized outreach.")

with st.sidebar:
    st.header("Search criteria")
    keyword = st.text_input("Name, university, skills or notes")
    graduation_filter = st.multiselect("Graduation", ["May 2026", "December 2026", "Other"])
    work_filter = st.multiselect("Work authorization", ["Initial OPT", "STEM OPT", "CPT", "Not confirmed"])
    open_filter = st.selectbox("Open to Work", ["Any", "Yes", "Not confirmed", "No"])
    tech_filter = st.multiselect(
        "Technology",
        ["Java", "Python", "AWS", "SQL", "Data Analyst", "Business Analyst",
         "Full Stack", ".NET", "QA Automation", "DevOps", "Other"]
    )

st.info(
    "Add candidates using the template or upload your own CSV. This dashboard does not scrape LinkedIn "
    "or send invitations automatically. Review each profile and send connection requests manually."
)

template = pd.DataFrame(columns=REQUIRED_COLUMNS)
template_csv = template.to_csv(index=False).encode("utf-8")
st.download_button("⬇️ Download candidate CSV template", template_csv,
                   "opt_candidate_template.csv", "text/csv")

uploaded = st.file_uploader("Upload candidate CSV", type=["csv"])
if uploaded:
    try:
        data = pd.read_csv(uploaded).fillna("")
        missing = [c for c in REQUIRED_COLUMNS if c not in data.columns]
        if missing:
            st.error("Your CSV is missing these columns: " + ", ".join(missing))
            st.stop()
    except Exception as e:
        st.error(f"Could not read CSV: {e}")
        st.stop()
else:
    if "candidates" not in st.session_state:
        st.session_state.candidates = pd.DataFrame(columns=REQUIRED_COLUMNS)
    data = st.session_state.candidates.copy()

# Add a candidate manually
with st.expander("➕ Add a candidate manually"):
    with st.form("add_candidate"):
        c1, c2, c3 = st.columns(3)
        name = c1.text_input("Candidate name")
        url = c2.text_input("LinkedIn profile URL")
        university = c3.text_input("University")
        degree = c1.text_input("Degree")
        graduation = c2.selectbox("Graduation", ["May 2026", "December 2026", "Other"])
        location = c3.text_input("Current location (USA)")
        authorization = c1.selectbox("Work authorization", ["Not confirmed", "Initial OPT", "STEM OPT", "CPT"])
        open_to_work = c2.selectbox("Open to Work", ["Not confirmed", "Yes", "No"])
        technology = c3.text_input("Technology / skills")
        experience = c1.text_input("Experience")
        notes = c2.text_input("Notes / source")
        submitted = st.form_submit_button("Save candidate")
        if submitted:
            if not name.strip():
                st.warning("Enter a candidate name.")
            elif not url.startswith(("https://www.linkedin.com/", "https://linkedin.com/", "http://")):
                st.warning("Enter a valid LinkedIn profile URL.")
            else:
                row = {
                    "Candidate Name": name, "LinkedIn URL": url, "University": university,
                    "Degree": degree, "Graduation": graduation, "Location": location,
                    "Work Authorization": authorization, "Open to Work": open_to_work,
                    "Technology": technology, "Experience": experience, "Notes": notes
                }
                st.session_state.candidates = pd.concat(
                    [st.session_state.candidates, pd.DataFrame([row])], ignore_index=True
                )
                st.success("Candidate saved for this session. Download your CSV to keep a copy.")
                st.rerun()

# Filters
filtered = data.copy()
if keyword:
    mask = filtered.astype(str).apply(
        lambda col: col.str.contains(keyword, case=False, na=False, regex=False)
    ).any(axis=1)
    filtered = filtered[mask]
if graduation_filter:
    filtered = filtered[filtered["Graduation"].isin(graduation_filter)]
if work_filter:
    filtered = filtered[filtered["Work Authorization"].isin(work_filter)]
if open_filter != "Any":
    filtered = filtered[filtered["Open to Work"].astype(str).str.lower() == open_filter.lower()]
if tech_filter:
    tech_pattern = "|".join(pd.Series(tech_filter).str.replace(r"([.*+?^${}()|[\]\\])", r"\\\1", regex=True))
    filtered = filtered[filtered["Technology"].astype(str).str.contains(tech_pattern, case=False, na=False)]

a, b, c, d = st.columns(4)
a.metric("Candidates", len(filtered))
b.metric("Open to Work", int((filtered["Open to Work"].astype(str).str.lower() == "yes").sum()))
c.metric("Initial OPT / STEM OPT", int(filtered["Work Authorization"].isin(["Initial OPT", "STEM OPT"]).sum()))
d.metric("2026 Graduates", int(filtered["Graduation"].isin(["May 2026", "December 2026"]).sum()))

st.subheader("Candidate shortlist")
if filtered.empty:
    st.write("No candidates yet. Upload a CSV or add candidates manually.")
else:
    st.dataframe(filtered, use_container_width=True, hide_index=True,
                 column_config={"LinkedIn URL": st.column_config.LinkColumn("LinkedIn Profile")})

csv_out = filtered.to_csv(index=False).encode("utf-8")
st.download_button("⬇️ Export filtered candidates", csv_out,
                   "opt_candidate_shortlist.csv", "text/csv")

st.divider()
st.subheader("Personalized connection message")
candidate_name = st.text_input("Candidate first name", value="[Candidate Name]")
message = (
    f"Hi {candidate_name}, I came across your profile and noticed your Master's background "
    "in Computer Science/IT. I'm a US IT recruiter and would be glad to connect and share "
    "relevant opportunities that may align with your experience and work authorization. "
    "Thank you!"
)
st.text_area("Review and copy this message", value=message, height=130)
st.caption("Confirm the candidate's current job-search status and work authorization directly. "
           "Do not infer nationality or immigration status from a name or profile photo.")
