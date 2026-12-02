import streamlit as st
import pandas as pd
import requests
from urllib.parse import urlparse

st.set_page_config(page_title="OPT Recruiter Dashboard", page_icon="🎯", layout="wide")
COLS = ["Candidate Name","LinkedIn URL","University","Degree","Graduation","Location","Work Authorization","Open to Work","Technology","Experience","Notes"]
if "candidates" not in st.session_state: st.session_state.candidates = pd.DataFrame(columns=COLS)
if "search_results" not in st.session_state: st.session_state.search_results = []

st.title("🎯 US OPT Student Recruitment Dashboard")
st.caption("Discover publicly indexed professional profiles, review candidate signals, and manage outreach.")
st.info("Search uses a web search API to find public search results. It does not log in to LinkedIn, access private profiles, scrape behind sign-in, or send invitations. Verify every result directly.")

with st.sidebar:
    st.header("Candidate filters")
    graduation_filter = st.multiselect("Graduation", ["May 2026","December 2026","Other"])
    work_filter = st.multiselect("Work authorization", ["Initial OPT","STEM OPT","CPT","Not confirmed"])
    open_filter = st.selectbox("Open to Work", ["Any","Yes","Not confirmed","No"])
    tech_filter = st.multiselect("Technology", ["Java","Python","AWS","SQL","Data Analyst","Business Analyst","Full Stack",".NET","QA Automation","DevOps","Other"])
    keyword = st.text_input("Search saved candidates")

st.header("🔎 Find publicly indexed candidate profiles")
with st.expander("One-time search setup", expanded=False):
    st.markdown("""1. Create an account and API key at [Brave Search API](https://api-dashboard.search.brave.com/).
2. In Streamlit Community Cloud, open your app's **Settings → Secrets**.
3. Add:
```toml
BRAVE_SEARCH_API_KEY = "your_key_here"
```
4. Save and reboot. **Never put the key in GitHub or share it in chat.**""")
    st.caption("Brave lists $5 in monthly credits and $5 per 1,000 search requests; a payment method is required to activate access. Check current pricing.")

with st.form("search"):
    a,b = st.columns(2)
    terms = a.text_input("Skills / degree / keywords", "Master's Computer Science OPT")
    grad_target = b.selectbox("Graduation target", ["May 2026","December 2026","Any 2026","Any"])
    c,d = st.columns(2)
    want_open = c.checkbox("Prioritize public Open to Work / actively seeking signals", True)
    want_opt = d.checkbox("Prioritize public OPT / STEM OPT mentions", True)
    location = st.text_input("Location", "United States")
    count = st.slider("Maximum results", 5, 20, 10)
    do_search = st.form_submit_button("Search public profiles")

if do_search:
    key = st.secrets.get("BRAVE_SEARCH_API_KEY", "")
    if not key:
        st.error("API key is missing. Follow the one-time setup above, then restart the app.")
    else:
        parts = ["site:linkedin.com/in", terms, location]
        if grad_target in ("May 2026","December 2026"): parts.append(f'"{grad_target}"')
        elif grad_target == "Any 2026": parts.append("2026")
        if want_open: parts.append('("open to work" OR "actively seeking" OR "looking for opportunities")')
        if want_opt: parts.append('(OPT OR "STEM OPT" OR "F-1 OPT")')
        query = " ".join(p for p in parts if p)
        try:
            r = requests.get("https://api.search.brave.com/res/v1/web/search",
                headers={"Accept":"application/json","X-Subscription-Token":key},
                params={"q":query,"count":count,"country":"US"}, timeout=25)
            r.raise_for_status()
            raw = r.json().get("web",{}).get("results",[])
            found = []
            for item in raw:
                url = item.get("url","")
                if "linkedin.com" not in urlparse(url).netloc.lower() or "/in/" not in url: continue
                title, desc = item.get("title",""), item.get("description","")
                blob = (title+" "+desc).lower()
                found.append({
                    "Search title":title, "LinkedIn URL":url, "Public snippet":desc,
                    "Job-search signal (unverified)":"Yes" if any(x in blob for x in ["open to work","actively seeking","looking for opportunities"]) else "Not confirmed",
                    "OPT signal (unverified)":"Mention found" if any(x in blob for x in ["opt","stem opt","f-1"]) else "Not found in snippet",
                    "Graduation signal":"May 2026" if "may 2026" in blob else ("December 2026" if "december 2026" in blob else "Not confirmed")
                })
            st.session_state.search_results = found
            st.success(f"Found {len(found)} LinkedIn profile URLs in public search results.")
            st.caption("Search query: "+query)
        except requests.HTTPError as e: st.error(f"Search provider error: {e}. Check your API plan and key.")
        except Exception as e: st.error(f"Search failed: {e}")

if st.session_state.search_results:
    st.subheader("Public search results — review before adding")
    rdf = pd.DataFrame(st.session_state.search_results)
    st.dataframe(rdf, use_container_width=True, hide_index=True,
        column_config={"LinkedIn URL":st.column_config.LinkColumn("Open LinkedIn profile")})
    st.warning("Search snippets are not verified candidate records. Confirm name, education, location, job-search status and work authorization directly.")
    with st.expander("Add a reviewed profile to your candidate tracker"):
        choices = [f"{i+1}. {x['Search title']}" for i,x in enumerate(st.session_state.search_results)]
        choice = st.selectbox("Select reviewed result", choices)
        item = st.session_state.search_results[choices.index(choice)]
        nm = st.text_input("Candidate name (confirm from profile)")
        uni = st.text_input("University (confirm)")
        degree = st.text_input("Degree (confirm)")
        grad = st.selectbox("Graduation (confirm)", ["Not confirmed","May 2026","December 2026","Other"])
        loc = st.text_input("Location (confirm)")
        auth = st.selectbox("Work authorization (ask candidate)", ["Not confirmed","Initial OPT","STEM OPT","CPT"])
        oow = st.selectbox("Open to Work (confirm)", ["Not confirmed","Yes","No"])
        tech = st.text_input("Technology")
        exp = st.text_input("Experience")
        if st.button("Add reviewed candidate"):
            row = dict(zip(COLS,[nm or item["Search title"],item["LinkedIn URL"],uni,degree,grad,loc,auth,oow,tech,exp,"Public search lead; verify details."]))
            st.session_state.candidates = pd.concat([st.session_state.candidates,pd.DataFrame([row])],ignore_index=True)
            st.success("Candidate added.")

st.divider()
st.header("➕ Add candidate manually")
with st.form("manual"):
    c1,c2,c3 = st.columns(3)
    name=c1.text_input("Candidate name"); url=c2.text_input("LinkedIn profile URL"); uni=c3.text_input("University")
    degree=c1.text_input("Degree"); grad=c2.selectbox("Graduation",["Not confirmed","May 2026","December 2026","Other"]); loc=c3.text_input("Current location")
    auth=c1.selectbox("Work authorization",["Not confirmed","Initial OPT","STEM OPT","CPT"]); oow=c2.selectbox("Open to Work",["Not confirmed","Yes","No"])
    tech=c3.text_input("Technology / skills"); exp=c1.text_input("Experience"); notes=c2.text_input("Notes / source")
    add=st.form_submit_button("Save candidate")
    if add:
        if not name.strip(): st.warning("Enter a candidate name.")
        elif not url.startswith(("https://www.linkedin.com/","https://linkedin.com/")): st.warning("Enter a LinkedIn profile URL.")
        else:
            row=dict(zip(COLS,[name,url,uni,degree,grad,loc,auth,oow,tech,exp,notes]))
            st.session_state.candidates=pd.concat([st.session_state.candidates,pd.DataFrame([row])],ignore_index=True)
            st.success("Candidate added for this session. Export CSV to keep a copy.")
            st.rerun()

st.divider()
st.header("📋 Candidate tracker")
data=st.session_state.candidates.copy()
filtered=data.copy()
if keyword:
    mask=filtered.astype(str).apply(lambda col: col.str.contains(keyword,case=False,na=False,regex=False)).any(axis=1)
    filtered=filtered[mask]
if graduation_filter: filtered=filtered[filtered["Graduation"].isin(graduation_filter)]
if work_filter: filtered=filtered[filtered["Work Authorization"].isin(work_filter)]
if open_filter!="Any": filtered=filtered[filtered["Open to Work"].str.lower()==open_filter.lower()]
if tech_filter: filtered=filtered[filtered["Technology"].str.contains("|".join(tech_filter),case=False,na=False)]
x,y,z,w=st.columns(4)
x.metric("Candidates",len(filtered)); y.metric("Open to Work",int((filtered["Open to Work"].str.lower()=="yes").sum()))
z.metric("Initial OPT / STEM OPT",int(filtered["Work Authorization"].isin(["Initial OPT","STEM OPT"]).sum()))
w.metric("2026 Graduates",int(filtered["Graduation"].isin(["May 2026","December 2026"]).sum()))
if filtered.empty: st.write("No saved candidates yet. Search public profiles, review and add leads, or import CSV.")
else: st.dataframe(filtered,use_container_width=True,hide_index=True,column_config={"LinkedIn URL":st.column_config.LinkColumn("LinkedIn Profile")})
st.download_button("⬇️ Export filtered candidates (CSV)",filtered.to_csv(index=False).encode("utf-8"),"opt_candidate_shortlist.csv","text/csv")

upload=st.file_uploader("Import existing candidate CSV",type=["csv"])
if upload:
    try:
        incoming=pd.read_csv(upload).fillna("")
        missing=[c for c in COLS if c not in incoming.columns]
        if missing: st.error("Missing CSV columns: "+", ".join(missing))
        elif st.button("Import CSV candidates"):
            st.session_state.candidates=pd.concat([st.session_state.candidates,incoming[COLS]],ignore_index=True)
            st.success("Imported. Export a CSV backup to preserve data."); st.rerun()
    except Exception as e: st.error(f"Could not read CSV: {e}")

st.divider()
st.header("✉️ Personalized connection message")
first=st.text_input("Candidate first name","[Candidate Name]")
msg=f"Hi {first}, I came across your profile and noticed your Master's background in Computer Science/IT. I'm a US IT recruiter and would be glad to connect and share relevant opportunities that may align with your experience. If you're open to connecting, I'd be happy to learn what roles you're targeting. Thank you!"
st.text_area("Review and copy",msg,height=120)
st.caption("Connection requests must be reviewed and sent manually in LinkedIn. Confirm candidate details and work authorization directly.")
