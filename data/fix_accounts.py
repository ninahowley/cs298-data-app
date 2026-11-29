import pandas as pd

df = pd.read_csv("instagram_accounts.csv")
df = df[["id", "account"]]

print(df.head())

df.to_csv("instagram_accounts.csv", encoding="utf-8", index=False)