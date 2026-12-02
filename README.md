# OPT Recruiter Dashboard

A small Streamlit website for organizing candidate leads and preparing LinkedIn outreach.

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run: `pip install -r requirements.txt`
4. Run: `streamlit run app.py`

## Put it online
A simple option is Streamlit Community Cloud:
1. Create a GitHub repository and upload `app.py` and `requirements.txt`.
2. Sign in to Streamlit Community Cloud and connect your GitHub account.
3. Choose the repository and `app.py` as the app entry point.
4. Deploy. The service will provide a shareable web address.

## Important
- This app is a candidate tracker, not a LinkedIn scraper.
- It does not log in to LinkedIn, scrape private data, or send connection invitations.
- Add leads manually or upload a CSV containing information you are permitted to use.
- Review profiles and send connection requests manually in LinkedIn.
- Do not collect sensitive personal information unnecessarily. Confirm work authorization directly with candidates.
- For a real production deployment with multiple recruiters, add authentication, secure database storage, access controls, and a privacy notice before storing candidate data.
