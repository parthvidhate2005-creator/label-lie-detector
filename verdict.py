import re
import pandas as pd

df = pd.read_csv("food_clean.csv")

# Words that brands use to sound healthy
CLAIM_WORDS = ["protein", "natural", "healthy", "fit", "light", "multigrain"]

# Rule of thumb for "too much" per 100 grams
LIMITS = {
    "sugars_100g": ("sugar", 22.5),
    "fat_100g": ("fat", 17.5),
    "saturated-fat_100g": ("saturated fat", 5),
    "salt_100g": ("salt", 1.5),
}


def find_product(name):
    """Search the library for products with this name."""
    return df[df["product_name"].str.contains(name, case=False, na=False, regex=False)]


def get_verdict(row):
    """Look at one product and decide the verdict."""
    grade = row["nutriscore_grade"].upper()

    # Step 1: basic verdict from the grade
    if grade in ["A", "B"]:
        verdict = "Good choice"
    elif grade == "C":
        verdict = "Okay sometimes"
    else:
        verdict = "Think twice"

    # Step 2: red flags (too much of something)
    flags = []
    for column, (label, limit) in LIMITS.items():
        if row[column] > limit:
            flags.append(f"High {label}: {row[column]:.1f} g per 100g")

    # Step 3: the lie detector part
    name = row["product_name"].lower()
    claims = [w for w in CLAIM_WORDS if re.search(r"\b" + w, name)]
    lie_alert = bool(claims) and grade in ["D", "E"]

    return grade, verdict, flags, lie_alert