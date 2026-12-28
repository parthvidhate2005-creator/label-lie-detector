import pandas as pd

DATA_FILE = r"D:\lable detector\openfoodfacts.csv.csv"

columns = [
    "product_name", "brands", "nutriscore_grade",
    "sugars_100g", "fat_100g", "saturated-fat_100g",
    "salt_100g", "fiber_100g", "proteins_100g",
]

df = pd.read_csv(DATA_FILE, sep="\t", compression="gzip",
                 usecols=columns, nrows=300000, low_memory=False)

df = df.dropna()
df = df[df["nutriscore_grade"].isin(["a", "b", "c", "d", "e"])]
df = df.drop_duplicates(subset="product_name")

df.to_csv("food_clean.csv", index=False)
print("Done! Products saved:", len(df))