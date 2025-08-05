import streamlit as st
import pandas as pd
from alert_processing import group_duplicate_alerts, summarize_alert_frequency, most_frequent_issues

def main():
    st.title("Alert Frequency Analyzer")
    st.write("Upload your alert CSV (columns: timestamp, host, alert_type, acknowledged)")
    uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])
    if uploaded_file is not None:
        alerts_df = pd.read_csv(uploaded_file)
        # Ensure 'acknowledged' is boolean
        if alerts_df['acknowledged'].dtype != bool:
            alerts_df['acknowledged'] = alerts_df['acknowledged'].astype(bool)
        grouped_alerts = group_duplicate_alerts(alerts_df)
        summary = summarize_alert_frequency(grouped_alerts)
        freq_issues = most_frequent_issues(summary)
        st.subheader("Alert Frequency Summary Table")
        st.dataframe(summary)
        st.subheader("Most Frequent Issue Overall")
        st.write(f"{freq_issues['overall'][0]} (Count: {freq_issues['overall'][1]})")
        st.subheader("Most Frequent Issue by Host")
        for host, (atype, count) in freq_issues['by_host'].items():
            st.write(f"Host: {host}, Issue: {atype} (Count: {count})")

if __name__ == "__main__":
    main()
