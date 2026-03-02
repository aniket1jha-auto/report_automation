import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

st.title("Daily Calling Performance Report Generator")

# 1. Manual Inputs via Web Interface
col1, col2 = st.columns(2)
with col1:
    total_base_uploaded = st.number_input("Total Base Uploaded", min_value=0, value=4000)
with col2:
    attempted_calls = st.number_input("Attempted Calls", min_value=0, value=3500)

# 2. File Uploader
uploaded_file = st.file_uploader("Upload your Daily Disposition CSV", type=["csv"])

if uploaded_file is not None:
    # Load dataset
    df = pd.read_csv(uploaded_file)

    # Clean Data
    df = df.dropna(subset=['call_duration_seconds'])
    df = df[df['call_duration_seconds'] != -1]

    calls_answered = len(df)
    answer_rate = (calls_answered / attempted_calls) * 100 if attempted_calls else 0

    df['out_key_problem_desc'] = df['out_key_problem_desc'].astype(str).replace('nan', '')
    no_intent_mask = df['out_key_problem_desc'].str.strip() == ''
    
    df_no_intent = df[no_intent_mask]
    df_intent = df[~no_intent_mask]

    no_intent_count = len(df_no_intent)
    intent_count = len(df_intent)

    no_intent_pct = (no_intent_count / calls_answered) * 100 if calls_answered else 0
    intent_pct = (intent_count / calls_answered) * 100 if calls_answered else 0

    def get_duration_breakdown(data_subset, total_subset_count):
        bins = [-1, 10, 30, 60, np.inf]
        labels = ['0–10 sec', '11–30 sec', '31–60 sec', '≥61 sec']
        buckets = pd.cut(data_subset['call_duration_seconds'], bins=bins, labels=labels).value_counts(sort=False)
        breakdown_text = ""
        for label, count in zip(labels, buckets):
            pct = (count / total_subset_count) * 100 if total_subset_count else 0
            breakdown_text += f"* {label}: {count} ({pct:.1f}%)\n"
        return breakdown_text

    callback_keywords = [
        "merchant asks for a callback from loan advisor",
        "merchant ok for call back from loan advisor", 
        "will decide later",
        "merchant asks for a callback"
    ]
    
    df_callbacks = df_intent[df_intent['out_key_problem_desc'].str.lower().str.strip().isin(callback_keywords)]
    total_consents = len(df_callbacks)

    consent_vs_answered = (total_consents / calls_answered) * 100 if calls_answered else 0
    consent_vs_intent = (total_consents / intent_count) * 100 if intent_count else 0

    today_str = datetime.today().strftime('%dth %b')

    report = f"""**{today_str} :**

**Overall Calling Performance**
* Total Base Uploaded: {total_base_uploaded}
* Attempted Calls: {attempted_calls}
* Calls Answered: {calls_answered}
* Answer Rate: {answer_rate:.1f}%

━━━━━━━━━━━━━━━━━━

**No Intent Tagging** – {no_intent_count} ({no_intent_pct:.1f}%) 

Breakup by Duration:
{get_duration_breakdown(df_no_intent, no_intent_count)}
━━━━━━━━━━━━━━━━━━

**Conversations with Intent Tagging** – {intent_count} ({intent_pct:.1f}%)

Breakup by Duration:
{get_duration_breakdown(df_intent, intent_count)}
━━━━━━━━━━━━━━━━━━

**Callback Consent**

* Total Consents: {total_consents}
* Consent % (vs Answered): {consent_vs_answered:.1f}%
* Consent % (vs Intent Tagged): {consent_vs_intent:.1f}%
"""
    st.success("Report Generated Successfully!")
    
    # Display the report in a copyable text box
    st.text_area("Copy your report below:", value=report, height=500)
