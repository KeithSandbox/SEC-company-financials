# sec_facts.py: annual revenue and net income for any listed US company

import pandas as pd

from sec_client import get_json
from sec_lookup import cik_10, load_ticker_table, ticker_to_cik

# Companies label the same item with different tags, so we try several, in order.
REVENUE_TAGS = [
    "Revenues",
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
    "SalesRevenueNet",
]
NET_INCOME_TAGS = ["NetIncomeLoss", "ProfitLoss"]

def get_company_facts(cik):
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik_10(cik)}.json"
    return get_json(url, f"companyfacts_{cik_10(cik)}")

def annual_values(facts, tag, unit="USD"):
    """Full-year values for one tag, one row per year-end date."""
    us_gaap = facts["facts"].get("us-gaap", {})
    if tag not in us_gaap or unit not in us_gaap[tag]["units"]:
        return pd.DataFrame()
    df = pd.DataFrame(us_gaap[tag]["units"][unit])
    if "start" not in df.columns:                    # balance sheet items have no start date
        return pd.DataFrame()
    df = df[df["form"].isin(["10-K", "10-K/A"])].copy()
    df["start"] = pd.to_datetime(df["start"])
    df["end"] = pd.to_datetime(df["end"])
    days = (df["end"] - df["start"]).dt.days
    df = df[(days >= 350) & (days <= 380)]           # keep full-year periods only
    df = df.sort_values(["end", "filed"])
    df = df.drop_duplicates("end", keep="last")      # if reported twice, the latest filing wins
    df["tag"] = tag
    return df[["end", "val", "tag"]]

def best_annual(facts, candidate_tags):
    """For each year, use the first tag in the list that has a value."""
    parts = []
    for priority, tag in enumerate(candidate_tags):
        df = annual_values(facts, tag)
        if not df.empty:
            df = df.assign(priority=priority)
            parts.append(df)
    if not parts:
        return pd.DataFrame(columns=["end", "val", "tag"])
    combined = pd.concat(parts).sort_values(["end", "priority"])
    combined = combined.drop_duplicates("end", keep="first")
    return combined[["end", "val", "tag"]].reset_index(drop=True)

def annual_table(ticker, table):
    cik = ticker_to_cik(ticker, table)
    if cik is None:
        return None
    facts = get_company_facts(cik)
    if facts is None:
        return None
    revenue = best_annual(facts, REVENUE_TAGS).rename(columns={"val": "revenue", "tag": "revenue_tag"})
    income = best_annual(facts, NET_INCOME_TAGS).rename(columns={"val": "net_income", "tag": "income_tag"})
    out = revenue.merge(income, on="end", how="outer").sort_values("end").reset_index(drop=True)
    out["net_margin"] = out["net_income"] / out["revenue"]
    out["revenue_growth"] = out["revenue"].pct_change()
    return out

if __name__ == "__main__":
    table = load_ticker_table()
    for ticker in ["AAPL", "MSFT", "TSLA"]:
        result = annual_table(ticker, table)
        print(f"\n=== {ticker} ===")
        if result is None or result.empty:
            print("No annual data found")
            continue
        show = result.tail(5).copy()
        show["revenue"] = (show["revenue"] / 1e6).round(0)        # millions of dollars
        show["net_income"] = (show["net_income"] / 1e6).round(0)
        show["net_margin"] = show["net_margin"].map("{:.1%}".format)
        show["revenue_growth"] = show["revenue_growth"].map(lambda v: "" if pd.isna(v) else f"{v:.1%}")
        print(show[["end", "revenue", "net_income", "net_margin", "revenue_growth",
                    "revenue_tag", "income_tag"]].to_string(index=False))
        print("Values in millions of dollars. Tags used:",
              sorted(set(result["revenue_tag"].dropna())), "|", sorted(set(result["income_tag"].dropna())))
        