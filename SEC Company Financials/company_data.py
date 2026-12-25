# company_data.py: annual financials for any listed US company, with quality checks

import pandas as pd

from sec_facts import annual_table, annual_values, get_company_facts
from sec_lookup import load_ticker_table, ticker_to_cik

def suggest_tags(facts, keywords=("revenue", "sales")):
    """If none of our tags work, list other tags that look like revenue and have annual data."""
    us_gaap = facts["facts"].get("us-gaap", {})
    found = []
    for tag in us_gaap:
        if any(word in tag.lower() for word in keywords):
            df = annual_values(facts, tag)
            if not df.empty:
                found.append((tag, len(df), str(df["end"].max().date())))
    return sorted(found, key=lambda item: (item[2], item[1]), reverse=True)[:5]

def quality_checks(result):
    """Return a list of warnings about the data. An empty list means no problems found."""
    flags = []
    if result is None or result.empty:
        return ["No annual data"]
    gaps = result["end"].diff().dt.days.dropna()
    if (gaps > 380).any():
        flags.append("Missing year between data points")
    age_days = (pd.Timestamp.today() - result["end"].max()).days
    if age_days > 480:
        flags.append(f"Latest year ended {age_days // 30} months ago")
    if result["revenue"].isna().any():
        flags.append("Some years have no revenue")
    if result["net_income"].isna().any():
        flags.append("Some years have no net income")
    if (result["revenue"] <= 0).any():
        flags.append("Zero or negative revenue")
    if (result["net_margin"].abs() > 1).any():
        flags.append("Net margin beyond 100 percent in some year")
    return flags

def get_financials(ticker, table):
    """Look up one company and return its annual table, warnings and a status."""
    cik = ticker_to_cik(ticker, table)
    if cik is None:
        return {"ticker": ticker, "status": "Ticker not found", "data": None, "flags": [], "suggestions": []}

    facts = get_company_facts(cik)
    if facts is None:
        return {"ticker": ticker, "status": "Download failed", "data": None, "flags": [], "suggestions": []}

    data = annual_table(ticker, table)
    suggestions = []
    if data is None or data["revenue"].dropna().empty:
        suggestions = suggest_tags(facts)             # help us extend REVENUE_TAGS later

    return {"ticker": ticker, "name": facts.get("entityName"), "status": "OK",
            "data": data, "flags": quality_checks(data), "suggestions": suggestions}

def summary_row(info):
    """One line per company: the latest year and three-year revenue growth."""
    row = {"ticker": info["ticker"], "name": info.get("name"), "status": info["status"]}
    data = info["data"]
    if data is not None and not data.empty:
        last = data.iloc[-1]
        row.update({
            "year_end": last["end"].date(),
            "revenue_m": round(last["revenue"] / 1e6) if pd.notna(last["revenue"]) else None,
            "net_income_m": round(last["net_income"] / 1e6) if pd.notna(last["net_income"]) else None,
            "net_margin": round(last["net_margin"], 3) if pd.notna(last["net_margin"]) else None,
            "revenue_tag": last["revenue_tag"],
        })
        if len(data) >= 4 and pd.notna(last["revenue"]) and pd.notna(data.iloc[-4]["revenue"]):
            row["revenue_cagr_3y"] = round((last["revenue"] / data.iloc[-4]["revenue"]) ** (1 / 3) - 1, 3)
    row["warnings"] = "; ".join(info["flags"]) if info["flags"] else ""
    if info["suggestions"]:
        row["tag_ideas"] = ", ".join(tag for tag, _, _ in info["suggestions"][:3])
    return row

def build_summary(tickers):
    table = load_ticker_table()
    rows = [summary_row(get_financials(t, table)) for t in tickers]
    return pd.DataFrame(rows)

if __name__ == "__main__":
    TICKERS = ["AAPL", "MSFT", "TSLA", "KO", "JPM", "NVDA", "NOTREAL"]
    summary = build_summary(TICKERS)
    pd.set_option("display.width", 220)
    pd.set_option("display.max_columns", 20)
    print(summary.to_string(index=False))
    summary.to_csv("company_summary.csv", index=False)
    print("\nSaved company_summary.csv")