import json
import pandas as pd

# How many products to put in the page. More = bigger file.
MAX_ROWS = 30000

df = pd.read_csv("food_clean.csv")
if len(df) > MAX_ROWS:
    df = df.sample(MAX_ROWS, random_state=1)

# Turn each product into a short list of values
rows = []
for _, r in df.iterrows():
    rows.append([
        str(r["product_name"]),
        str(r["brands"]),
        str(r["nutriscore_grade"]).upper(),
        round(float(r["sugars_100g"]), 1),
        round(float(r["fat_100g"]), 1),
        round(float(r["saturated-fat_100g"]), 1),
        round(float(r["salt_100g"]), 2),
        round(float(r["fiber_100g"]), 1),
        round(float(r["proteins_100g"]), 1),
    ])

data_json = json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Label Lie Detector</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🕵️</text></svg>">
<style>
   * { box-sizing: border-box; }
  body { margin: 0; font-family: "Segoe UI", Arial, sans-serif; background: #f0f4f8; color: #1f2937; }

  .hero { background: linear-gradient(135deg, #1d976c, #2b5876); color: white; text-align: center; padding: 40px 20px 80px; }
  .hero h1 { margin: 0 0 8px; font-size: 34px; }
  .hero p { margin: 0; opacity: 0.9; }

  .box { max-width: 680px; margin: -45px auto 40px; padding: 0 16px; }
  .searchbox { background: white; padding: 16px; border-radius: 14px; box-shadow: 0 6px 20px rgba(0, 0, 0, 0.12); }
  input { width: 100%; padding: 14px 16px; font-size: 17px; border: 2px solid #e2e8f0; border-radius: 10px; outline: none; }
  input:focus { border-color: #1d976c; }

  .chip { background: #e8f5ef; color: #1d6b4f; padding: 6px 12px; border-radius: 999px; font-size: 14px; margin: 8px 6px 0 0; cursor: pointer; border: none; }
  .chip:hover { background: #cdeede; }

  .item { background: white; padding: 12px 14px; border-radius: 10px; margin-top: 8px; cursor: pointer; border: 1px solid #e5e7eb; transition: transform 0.1s, box-shadow 0.1s; }
  .item:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1); }

  .card { background: white; border-radius: 14px; padding: 20px; margin-top: 18px; box-shadow: 0 6px 20px rgba(0, 0, 0, 0.1); animation: pop 0.25s ease; }
  @keyframes pop { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
  .card h2 { margin-top: 0; }

  .grade { display: inline-block; font-size: 30px; font-weight: bold; color: white; width: 54px; height: 54px; line-height: 54px; text-align: center; border-radius: 12px; vertical-align: middle; }
  .A, .B { background: #2e9e4f; }
  .C { background: #e0a800; }
  .D { background: #e8711a; }
  .E { background: #d62828; }

  .alert { background: #ffe5e5; border-left: 5px solid #d62828; color: #a00; padding: 12px; border-radius: 8px; margin-top: 14px; font-weight: bold; }
  .flag { background: #fff4d6; border-left: 5px solid #e0a800; padding: 10px; border-radius: 8px; margin-top: 8px; }
  .ok { background: #e3f6e8; border-left: 5px solid #2e9e4f; padding: 10px; border-radius: 8px; margin-top: 8px; }

  .stats { display: flex; gap: 10px; margin-top: 16px; }
  .stat { flex: 1; background: #f0f4f8; padding: 12px; border-radius: 10px; text-align: center; }
  .stat b { display: block; font-size: 22px; margin: 4px 0; }

  .small { color: #6b7280; font-size: 13px; }
  .footer { text-align: center; margin-top: 30px; }
</style>
</head>
<body>
<div class="hero">
  <h1>🕵️ Label Lie Detector</h1>
  <p>Does the food label tell the truth? Search a product and find out.</p>
</div>

<div class="box">
  <div class="searchbox">
    <input id="search" type="text" placeholder="Search a product, e.g. chocolate">
    <div>
      <span class="small">Try:</span>
      <button class="chip" onclick="quick('chocolate')">chocolate</button>
      <button class="chip" onclick="quick('protein')">protein</button>
      <button class="chip" onclick="quick('natural')">natural</button>
      <button class="chip" onclick="quick('noodles')">noodles</button>
      <button class="chip" onclick="quick('juice')">juice</button>
    </div>
  </div>
  <div id="result"></div>
  <div id="list"></div>
  <p class="small footer">Data from Open Food Facts · values per 100 g · built by Parth 🚀</p>
</div>

<script>
const DATA = __DATA__;
// Each product: [0 name, 1 brand, 2 grade, 3 sugar, 4 fat, 5 sat fat, 6 salt, 7 fiber, 8 protein]

const CLAIMS = ["protein", "natural", "healthy", "fit", "light", "multigrain"];
const LIMITS = [[3, "sugar", 22.5], [4, "fat", 17.5], [5, "saturated fat", 5], [6, "salt", 1.5]];

function average(i) {
  let total = 0;
  for (const r of DATA) total += r[i];
  return total / DATA.length;
}
const AVG = { sugar: average(3), fat: average(4), salt: average(6) };

function esc(text) {
  return String(text).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

const input = document.getElementById("search");
const list = document.getElementById("list");
const result = document.getElementById("result");

input.addEventListener("input", function () {
  const q = input.value.trim().toLowerCase();
  list.innerHTML = "";
  result.innerHTML = "";
  window.scrollTo({ top: 0, behavior: "smooth" });
  if (!q) return;

  const matches = DATA.filter(r => r[0].toLowerCase().includes(q));
  if (matches.length === 0) {
    list.innerHTML = '<p class="small">Nothing found. Try a shorter or different word.</p>';
    return;
  }
  list.innerHTML = '<p class="small">Found ' + matches.length + ' products. Showing the first 30. Click one:</p>';
  matches.slice(0, 30).forEach(function (r) {
    const div = document.createElement("div");
    div.className = "item";
    div.textContent = r[0] + (r[1] ? " (" + r[1] + ")" : "");
    div.addEventListener("click", function () { showResult(r); });
    list.appendChild(div);
  });
});
function quick(word) {
  input.value = word;
  input.dispatchEvent(new Event("input"));
}
function showResult(r) {
  const grade = r[2];

  let verdict = "Think twice";
  if (grade === "A" || grade === "B") verdict = "Good choice";
  else if (grade === "C") verdict = "Okay sometimes";

  const flags = [];
  LIMITS.forEach(function (l) {
    if (r[l[0]] > l[2]) flags.push("High " + l[1] + ": " + r[l[0]] + " g per 100g");
  });

  const name = r[0].toLowerCase();
  const claimed = CLAIMS.some(w => new RegExp("\\b" + w).test(name));
  const lie = claimed && (grade === "D" || grade === "E");

  let html = '<div class="card">';
  html += '<h2>' + esc(r[0]) + '</h2>';
  html += '<span class="grade ' + grade + '">' + grade + '</span> ';
  html += '<strong style="font-size:20px">' + verdict + '</strong>';

  if (lie) {
    html += '<div class="alert">🚨 Label Lie Alert! The name sounds healthy, but the numbers say otherwise.</div>';
  }
  flags.forEach(function (f) { html += '<div class="flag">⚠️ ' + esc(f) + '</div>'; });
  if (flags.length === 0) html += '<div class="ok">✅ No major red flags.</div>';

  html += '<div class="stats">';
  html += '<div class="stat">Sugar<b>' + r[3] + ' g</b><span class="small">avg ' + AVG.sugar.toFixed(1) + ' g</span></div>';
  html += '<div class="stat">Fat<b>' + r[4] + ' g</b><span class="small">avg ' + AVG.fat.toFixed(1) + ' g</span></div>';
  html += '<div class="stat">Salt<b>' + r[6] + ' g</b><span class="small">avg ' + AVG.salt.toFixed(2) + ' g</span></div>';
  html += '</div></div>';

  result.innerHTML = html;
}
</script>
</body>
</html>
"""

html = TEMPLATE.replace("__DATA__", data_json)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

print("Done! Open index.html in your browser. Products inside:", len(rows))