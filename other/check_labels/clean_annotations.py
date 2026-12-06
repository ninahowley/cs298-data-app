import pandas as pd

map_ideology = {
    "leftward progressive": "left",
    "loyal liberal": "left",
    "left-out left": "left",
    "order and opportunity left":"left",
    "tuned-out middle": "moderate",
    "pragmatic and polite right": "right",
    "unconventional right": "right",
    "faith first conservative": "right",
    "no apologies right": "right",
    "not applicable (the profile is not political)": "not applicable"
}


annotations_df = pd.read_csv("student_annotations.csv", encoding="utf-8")
annotations_df["user_ideology"] = annotations_df["user_label"].map(map_ideology)
annotations_df = annotations_df.drop(columns=["user_label"])
annotations_df = annotations_df.rename(columns={"user_ideology":"user_label"})

labels_df = pd.read_csv("instagram_labelled_ideology.csv", encoding="utf-8")
labels_df = labels_df[["id", "category", "ideology", "ideology_certainty"]]

labels_df = labels_df.rename(columns={"ideology": "qwen_label", "ideology_certainty": "qwen_certainty"})

merged_df = annotations_df.merge(labels_df, on="id", how="left")
merged_df.to_csv("annotations.csv", encoding="utf-8", index=False)


merged_df = merged_df.drop(columns=["user", "user_label"])
merged_df.to_csv("../../data/annotations.csv", encoding="utf-8", index=False)