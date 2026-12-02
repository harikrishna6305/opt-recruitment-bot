import streamlit as st
import pandas as pd
from urllib.parse import quote_plus

st.set_page_config(page_title="OPT Recruiter Dashboard — Free", page_icon="🎯", layout="wide")

COLS = ["Candidate Name", "LinkedIn URL", "University", "Degree", "Graduation",
        "Location", "Work Authorization", "Open to Work", "Technology", "Experience", "Notes"]

if "candidates" not in st.session_state:
    st.session_state.candidates = pd.DataFrame(columns=COLS)

st.title("🎯 US OPT Student Recruitment Dashboard")
st.caption("Free version — create public search links, review profiles manually, and manage candidate leads.")
st.info(
    "This version does not require a paid search API or API key. It opens search-engine results "
    "for publicly indexed pages. Review each result yourself; it does not access private LinkedIn "
    "profiles, scrape logged-in pages, or send connection requests."
)

with st.sidebar:
    st.header("Candidate filters")
    graduation_filter = st.multiselect("Graduation", ["May 2026", "December 2026", "Other", "Not confirmed"])
    work_filter = st.multiselect("Work authorization", ["Initial OPT", "STEM OPT", "CPT", "Not confirmed"])
    open_filter = st.selectbox("Open to Work", ["Any", "Yes", "Not confirmed", "No"])
    tech_filter = st.multiselect(
        "Technology",
        ["Java", "Python", "AWS", "SQL", "Data Analyst", "Business Analyst",
         "Full Stack", ".NET", "QA Automation", "DevOps", "Other"]
    )
    keyword = st.text_input("Search saved candidates")

st.header("🔎 Search public candidate profiles — free")
st.write("Enter your search criteria. The dashboard will build search links you can open in Google, Bing, or DuckDuckGo.")

with st.form("search_form"):
    a, b = st.columns(2)
    terms = a.text_input("Skills / degree / keywords", "Indian Master's Computer Science OPT")
    grad_target = b.selectbox("Graduation target", ["May 2026", "December 2026", "Any 2026", "Any"])
    c, d = st.columns(2)
    location = c.text_input("Location", "United States")
    include_opt = d.checkbox("Include OPT / STEM OPT keywords", True)
    e, f = st.columns(2)
    include_open = e.checkbox("Include Open to Work / actively seeking keywords", True)
    include_indian = f.checkbox("Include Indian student keywords", True)
    submitted = st.form_submit_button("Build free search links")

if submitted:
    query_parts = ['site:linkedin.com/in']
    if terms.strip():
        query_parts.append(terms.strip())
    if location.strip():
        query_parts.append(location.strip())
    if grad_target in ("May 2026", "December 2026"):
        query_parts.append(f'"{grad_target}"')
    elif grad_target == "Any 2026":
        query_parts.append("2026")
    if include_opt:
        query_parts.append('(OPT OR "STEM OPT" OR "F-1")')
    if include_open:
        query_parts.append('("Open to Work" OR "actively seeking" OR "looking for opportunities")')
    if include_indian:
        query_parts.append('(Indian OR India)')
    query = " ".join(query_parts)
    st.session_state.search_query = query
    st.session_state.search_links = {
        "Google": "https://www.google.com/search?q=" + quote_plus(query),
        "Bing": "https://www.bing.com/search?q=" + quote_plus(query),
        "DuckDuckGo": "https://duckduckgo.com/?q=" + quote_plus(query),
    }

if st.session_state.get("search_query"):
    st.subheader("Your search query")
    st.code(st.session_state.search_query)
    st.write("Open a search engine:")
    cols = st.columns(3)
    for col, (engine, url) in zip(cols, st.session_state.search_links.items()):
        col.link_button(f"Search with {engine}", url, use_container_width=True)
    st.caption("Search engines control the results and may show different profiles. Search snippets are not verified candidate records.")
    st.markdown("**Tip:** Try different skills such as `Java`, `Python`, `Data Analyst`, `Business Analyst`, `AWS`, or `Full Stack`.")

st.divider()
st.header("➕ Add candidate manually")
with st.form("manual_candidate"):
    c1, c2, c3 = st.columns(3)
    name = c1.text_input("Candidate name")
    url = c2.text_input("LinkedIn profile URL")
    uni = c3.text_input("University")
    degree = c1.text_input("Degree")
    grad = c2.selectbox("Graduation", ["Not confirmed", "May 2026", "December 2026", "Other"])
    loc = c3.text_input("Current location")
    auth = c1.selectbox("Work authorization", ["Not confirmed", "Initial OPT", "STEM OPT", "CPT"])
    oow = c2.selectbox("Open to Work", ["Not confirmed", "Yes", "No"])
    tech = c3.text_input("Technology / skills")
    exp = c1.text_input("Experience")
    notes = c2.text_input("Notes / source")
    add = st.form_submit_button("Save candidate")
    if add:
        if not name.strip():
            st.warning("Enter a candidate name.")
        elif not url.startswith(("https://www.linkedin.com/", "https://linkedin.com/")):
            st.warning("Enter a valid LinkedIn profile URL.")
        else:
            row = dict(zip(COLS, [name, url, uni, degree, grad, loc, auth, oow, tech, exp, notes]))
            st.session_state.candidates = pd.concat(
                [st.session_state.candidates, pd.DataFrame([row])], ignore_index=True
            )
            st.success("Candidate added. Export a CSV backup to keep your records.")
            st.rerun()

st.divider()
st.header("📋 Candidate tracker")
data = st.session_state.candidates.copy()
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
    filtered = filtered[filtered["Open to Work"].str.lower() == open_filter.lower()]
if tech_filter:
    pattern = "|".join(tech_filter)
    filtered = filtered[filtered["Technology"].str.contains(pattern, case=False, na=False)]

m1, m2, m3, m4 = st.columns(4)
m1.metric("Candidates", len(filtered))
m2.metric("Open to Work", int((filtered["Open to Work"].str.lower() == "yes").sum()))
m3.metric("Initial OPT / STEM OPT", int(filtered["Work Authorization"].isin(["Initial OPT", "STEM OPT"]).sum()))
m4.metric("2026 Graduates", int(filtered["Graduation"].isin(["May 2026", "December 2026"]).sum()))

if filtered.empty:
    st.write("No saved candidates yet. Build a free search link, review profiles, add candidates, or import a CSV.")
else:
    st.dataframe(
        filtered, use_container_width=True, hide_index=True,
        column_config={"LinkedIn URL": st.column_config.LinkColumn("LinkedIn Profile")}
    )

st.download_button(
    "⬇️ Export filtered candidates (CSV)",
    filtered.to_csv(index=False).encode("utf-8"),
    "opt_candidate_shortlist.csv",
    "text/csv"
)

upload = st.file_uploader("Import existing candidate CSV", type=["csv"])
if upload:
    try:
        incoming = pd.read_csv(upload).fillna("")
        missing = [c for c in COLS if c not in incoming.columns]
        if missing:
            st.error("Missing CSV columns: " + ", ".join(missing))
        elif st.button("Import CSV candidates"):
            st.session_state.candidates = pd.concat(
                [st.session_state.candidates, incoming[COLS]], ignore_index=True
            )
            st.success("Imported. Export a CSV backup to preserve your records.")
            st.rerun()
    except Exception as exc:
        st.error(f"Could not read CSV: {exc}")

st.divider()
st.header("✉️ Personalized connection message")
first = st.text_input("Candidate first name", "[Candidate Name]")
message = (
    f"Hi {first}, I came across your profile and noticed your Master's background in "
    "Computer Science/IT. I'm a US IT recruiter and would be glad to connect and share "
    "relevant opportunities that may align with your experience. If you're open to connecting, "
    "I'd be happy to learn what roles you're targeting. Thank you!"
)
st.text_area("Review and copy", message, height=120)
st.caption("Review candidate details and send connection requests manually through LinkedIn. "
           "Ask candidates directly about their work authorization; do not assume it from a search snippet.")

st.caption("Data note: this starter app stores entries in the current Streamlit session. Download CSV regularly; "
           "a permanent shared database and authentication are not included.")
