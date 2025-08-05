import pandas as pd
from datetime import datetime, timedelta

def group_duplicate_alerts(alerts_df, time_window_minutes=5):
    """
    Groups duplicate alerts within a specified time window (default 5 minutes).
    Suppresses alerts already acknowledged.
    Args:
        alerts_df (pd.DataFrame): DataFrame with columns ['timestamp', 'host', 'alert_type', 'acknowledged']
        time_window_minutes (int): Window in minutes to group duplicates.
    Returns:
        pd.DataFrame: DataFrame with grouped alerts.
    """
    # Ensure timestamp is datetime
    alerts_df['timestamp'] = pd.to_datetime(alerts_df['timestamp'])
    # Filter out acknowledged alerts
    unacknowledged = alerts_df[~alerts_df['acknowledged']].copy()
    # Sort by host, alert_type, timestamp
    unacknowledged.sort_values(['host', 'alert_type', 'timestamp'], inplace=True)
    # Group duplicates within the time window
    grouped = []
    prev = None
    for idx, row in unacknowledged.iterrows():
        if not grouped:
            grouped.append(row)
            prev = row
            continue
        # Same host and alert_type within time window?
        if (row['host'] == prev['host'] and
            row['alert_type'] == prev['alert_type'] and
            (row['timestamp'] - prev['timestamp']) <= timedelta(minutes=time_window_minutes)):
            # Duplicate within window, skip
            continue
        grouped.append(row)
        prev = row
    return pd.DataFrame(grouped)

def summarize_alert_frequency(alerts_df):
    """
    Summarizes alert frequency by host and alert type.
    Args:
        alerts_df (pd.DataFrame): DataFrame with columns ['timestamp', 'host', 'alert_type']
    Returns:
        pd.DataFrame: Summary table with counts.
    """
    summary = alerts_df.groupby(['host', 'alert_type']).size().reset_index(name='count')
    return summary

def most_frequent_issues(summary_df):
    """
    Finds the most frequent issue(s) overall and by host.
    Args:
        summary_df (pd.DataFrame): Output of summarize_alert_frequency
    Returns:
        dict: {'overall': (alert_type, count), 'by_host': {host: (alert_type, count)}}
    """
    # Overall most frequent
    overall = summary_df.groupby('alert_type')['count'].sum().idxmax()
    overall_count = summary_df.groupby('alert_type')['count'].sum().max()
    # Most frequent by host
    by_host = {}
    for host, group in summary_df.groupby('host'):
        top_row = group.loc[group['count'].idxmax()]
        by_host[host] = (top_row['alert_type'], top_row['count'])
    return {'overall': (overall, overall_count), 'by_host': by_host}

def print_summary_table(summary_df, freq_issues):
    print("\nAlert Frequency Summary Table:")
    print(summary_df.to_string(index=False))
    print("\nMost Frequent Issue Overall:")
    print(f"  {freq_issues['overall'][0]} (Count: {freq_issues['overall'][1]})")
    print("\nMost Frequent Issue by Host:")
    for host, (atype, count) in freq_issues['by_host'].items():
        print(f"  Host: {host}, Issue: {atype} (Count: {count})")

# Example usage:
if __name__ == "__main__":
    # Example alert data
    data = [
        {'timestamp': '2025-08-05T17:00:00', 'host': 'host1', 'alert_type': 'CPU', 'acknowledged': False},
        {'timestamp': '2025-08-05T17:03:00', 'host': 'host1', 'alert_type': 'CPU', 'acknowledged': False},
        {'timestamp': '2025-08-05T17:07:00', 'host': 'host1', 'alert_type': 'CPU', 'acknowledged': False},
        {'timestamp': '2025-08-05T17:10:00', 'host': 'host2', 'alert_type': 'Memory', 'acknowledged': True},
        {'timestamp': '2025-08-05T17:12:00', 'host': 'host2', 'alert_type': 'Memory', 'acknowledged': False},
        {'timestamp': '2025-08-05T17:14:00', 'host': 'host1', 'alert_type': 'Disk', 'acknowledged': False},
        {'timestamp': '2025-08-05T17:15:00', 'host': 'host1', 'alert_type': 'CPU', 'acknowledged': False},
    ]
    alerts_df = pd.DataFrame(data)
    grouped_alerts = group_duplicate_alerts(alerts_df)
    summary = summarize_alert_frequency(grouped_alerts)
    freq_issues = most_frequent_issues(summary)
    print_summary_table(summary, freq_issues)
