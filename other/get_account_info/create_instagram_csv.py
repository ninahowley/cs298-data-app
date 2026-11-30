import json
import pandas as pd

def get_hashtags(video_list):
    if type(video_list) == list:
        hashtags = []
        for d in video_list:
            hs = d["post_hashtags"]
            if hs:
                for h in hs:
                    if h not in hashtags:
                        hashtags.append(h)
        return hashtags
    return None

def get_captions(video_list):
    if type(video_list) == list:
        captions = []
        for d in video_list:
            c = d["caption"]
            if c:
                if c not in captions:
                    captions.append(c)
        return captions
    return None

# first json
df = pd.read_json("results_new.json", encoding="utf-8")

cleaned_df = df[["id", "account", "full_name", "biography",  "is_verified", "followers", "external_urls", "posts"]].copy()

cleaned_df["post_hashtags"] = cleaned_df["posts"].apply(get_hashtags)
cleaned_df["post_captions"] = cleaned_df["posts"].apply(get_captions)

cleaned_df = cleaned_df.drop(columns=["posts"])
print(cleaned_df.shape[0])

# 2nd json
df2 = pd.read_json("results_old.json", encoding="utf-8")

cleaned_df2 = df2[["id", "account", "full_name", "biography",  "is_verified", "followers", "external_urls", "posts"]].copy()

cleaned_df2["post_hashtags"] = cleaned_df2["posts"].apply(get_hashtags)
cleaned_df2["post_captions"] = cleaned_df2["posts"].apply(get_captions)

cleaned_df2 = cleaned_df2.drop(columns=["posts"])

# merge
merged_df = pd.concat([cleaned_df, cleaned_df2], ignore_index=True)
merged_df = merged_df.drop_duplicates(subset="account", keep="first")

print(merged_df.shape[0])

merged_df.to_csv("instagram_data.csv", encoding="utf-8", index=False)