import pandas as pd

capture_df = pd.read_csv("instagram_capture.csv", encoding="utf-8")
labels_df = pd.read_csv("instagram_labelled_ideology.csv", encoding="utf-8")

labels_df = labels_df.rename(
    columns={
        "category": "account_category",
        "ideology": "account_ideology",
        "ideology_certainty": "qwen_certainty",
    }
)

accounts_df = pd.read_csv("instagram_accounts.csv", encoding="utf-8")
labels_df = labels_df.merge(accounts_df, on="id", how="left")

# 1. Inner merge and drop any remaining blank ideology/category rows
merged_df = capture_df.merge(labels_df, on="account", how="inner")
merged_df = merged_df.dropna(subset=["account_ideology", "account_category"]).copy()

# 2. Sort chronologically so all relative capture times follow true capture order
merged_df = merged_df.sort_values("captured_at").reset_index(drop=True)

# 3. Assign overall, ideology-level, and device-level relative capture times
merged_df["relative_capture_time"] = range(1, len(merged_df) + 1)
merged_df["ideology_relative_capture_time"] = (
    merged_df.groupby("device_ideology").cumcount() + 1
)
merged_df["device_relative_capture_time"] = (
    merged_df.groupby("device_id").cumcount() + 1
)

merged_df = merged_df[
    [
        "device_id",
        "device_ideology",
        "captured_at",
        "relative_capture_time",
        "ideology_relative_capture_time",
        "device_relative_capture_time",
        "account",
        "id",
        "account_category",
        "account_ideology",
        "qwen_certainty",
    ]
]

merged_df.to_csv("cleaned_data.csv", encoding="utf-8", index=False)