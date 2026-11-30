import pandas as pd

annotations_df = pd.read_csv("student_annotations.csv", encoding="utf-8")

labels_df = pd.read_csv("instagram_labelled_typology.csv", encoding="utf-8")
labels_df = labels_df[["id", "typology", "typology_certainty"]]

labels_df = labels_df.rename(columns={"typology": "qwen_label", "typology_certainty": "qwen_certainty"})

merged_df = annotations_df.merge(labels_df, on="id", how="left")
merged_df.to_csv("annotations.csv", encoding="utf-8", index=False)