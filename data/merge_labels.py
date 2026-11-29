import pandas as pd

capture_df = pd.read_csv("instagram_capture.csv", encoding="utf-8")
labels_df = pd.read_csv("instagram_labelled_typology.csv", encoding="utf-8")
accounts_df = pd.read_csv("instagram_accounts.csv", encoding="utf-8")

labels_df = labels_df.merge(accounts_df, on="id", how="left")

typology_ideology_map = {
    "leftward progressive": "left",
    "loyal liberal": "left",
    "left-out left": "left",
    "order and opportunity left": "left",
    "tuned-out middle": "moderate",
    "pragmatic and polite right": "right",
    "unconventional right": "right",
    "faith first conservative": "right",
    "no apologies right": "right",
    "not applicable": "non-political"
}

labels_df["ideology"] = labels_df["typology"].map(typology_ideology_map)
labels_df = labels_df.rename(columns=
                             {
                                 "category": "account_category",
                                 "political": "account_nature",
                                 "typology": "account_typology",
                                 "ideology": "account_ideology"
                             }
                        )

merged_df = capture_df.merge(labels_df, on="account")
merged_df = merged_df.drop(merged_df.index[2217:2577])

merged_df["relative_capture_time"] = range(1, len(merged_df) + 1)

merged_df = merged_df[
    [
        'device_id', 'device_ideology', 'captured_at', 'relative_capture_time', 'account', 'id',
        'account_category', 'account_nature', 'account_typology', 'account_ideology',
        'typology_justification', 'typology_certainty', 'account_summary'
    ]
]

print(merged_df.head(1))

merged_df.to_csv("cleaned_data.csv", encoding="utf-8", index=False)