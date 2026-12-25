# explore_facts.py: look inside the SEC "company facts" data for one company

import pandas as pd

from sec_client import get_json
from sec_lookup import cik_10, load_ticker_table, ticker_to_cik

TICKER = "AAPL"

table = load_ticker_table()
cik = ticker_to_cik(TICKER, table)
url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik_10(cik)}.json"
facts = get_json(url, f"companyfacts_{cik_10(cik)}")
if facts is None:
    raise SystemExit("Could not load company facts.")

# ---------- 1. The top level ----------
print("Top-level keys:", list(facts.keys()))
print("Company:", facts["entityName"])
print("Taxonomies:", list(facts["facts"].keys()))

# ---------- 2. The tags (concepts) inside us-gaap ----------
us_gaap = facts["facts"]["us-gaap"]
print("\nNumber of us-gaap tags:", len(us_gaap))

revenue_tags = sorted(t for t in us_gaap if "revenue" in t.lower())
print("Tags with 'revenue' in the name:", len(revenue_tags))
for tag in revenue_tags[:10]:
    print("  ", tag)

# ---------- 3. One tag in detail ----------
tag = "NetIncomeLoss"
info = us_gaap[tag]
print(f"\n{tag}: {info['label']}")
print("Units:", list(info["units"].keys()))
rows = pd.DataFrame(info["units"]["USD"])
print("Number of entries:", len(rows))
print("Columns:", rows.columns.tolist())
print(rows.tail(5).to_string(index=False))