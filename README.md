# 🕵️ Label Lie Detector

Does the food label tell the truth? Search a product and see its Nutri-Score grade, red flags, and a "Label Lie Alert" when a healthy-sounding name hides poor nutrition.

**Live demo:** [file:///D:/lable%20detector/index.html]

## How it works
1. `clean.py` reads the Open Food Facts dataset and keeps the needed columns.
2. `build_page.py` packs 30,000 products into a single web page (`index.html`).
3. The page searches by name, reads the Nutri-Score grade, checks sugar, fat, saturated fat and salt against common "high" limits, and flags names containing words like "protein", "natural" or "light" when the grade is D or E.

## Data
[Open Food Facts](https://world.openfoodfacts.org), values per 100 g.

## Tools
Python, pandas, HTML, CSS, JavaScript. I used Claude (an AI assistant) to help me learn the concepts and debug errors.

## Limits
Verdicts use the existing Nutri-Score grade and simple rules. The page contains a random sample of 30,000 products, so some products may be missing.

Built by [Parth Vidhate]
