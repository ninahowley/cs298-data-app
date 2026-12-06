import pandas as pd

df = pd.read_csv("instagram.csv")
df = df[["device_id", "captured_at", "account"]]

def is_student(device_id):
    parts = device_id.split()
    return parts[0] == "student"

df["is_student"] = df["device_id"].apply(is_student)
df = df[df["is_student"] == True]

df["device_id"] = df["device_id"].apply(lambda x: x.split()[-1])

device_ideology_map = {
    "1": "left", "2": "left", "3": "left", "4": "left", 
    "5": "left", "6": "left", "7": "left", "8": "left",
    "9": "right", "10": "right", "11": "right", 
    "12": "right", "13": "right", "14": "right", 
    "15": "right"
}

df["device_ideology"] = df["device_id"].map(device_ideology_map)

df = df[["device_id", "device_ideology", "captured_at", "account"]]

print(df.head())

df.to_csv("instagram_capture.csv", encoding="utf-8", index=False)