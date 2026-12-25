# sec_lookup.py: ticker -> CIK -> filing history, using the SEC's data APIs

import pandas as pd

from sec_client import get_json

TICKERS_URL = "https://www.sec.gov/files/company_tickers_exchange.json"

def load_ticker_table():
    """Table of every listed company: cik, name, ticker, exchange."""
    data = get_json(TICKERS_URL, "company_tickers_exchange")
    if data is None:
        return None
    return pd.DataFrame(data["data"], columns=data["fields"])

def ticker_to_cik(ticker, table):
    match = table[table["ticker"].str.upper() == ticker.upper()]
    if match.empty:
        return None
    return int(match["cik"].iloc[0])

def cik_10(cik):
    """The SEC wants the CIK as 10 digits, padded with zeros."""
    return f"{cik:010d}"

def get_submissions(cik):
    url = f"https://data.sec.gov/submissions/CIK{cik_10(cik)}.json"
    return get_json(url, f"submissions_{cik_10(cik)}")

def recent_filings(submissions, form="10-K", n=3):
    recent = pd.DataFrame(submissions["filings"]["recent"])
    wanted = recent[recent["form"] == form]
    return wanted[["form", "filingDate", "reportDate", "accessionNumber"]].head(n)

if __name__ == "__main__":
    table = load_ticker_table()
    if table is None:
        raise SystemExit("Could not load the ticker table. Check your internet and User-Agent.")
    print("Ticker table:", table.shape, "columns:", table.columns.tolist())

    for ticker in ["AAPL", "MSFT", "TSLA", "NOTREAL"]:
        print(f"\n=== {ticker} ===")
        cik = ticker_to_cik(ticker, table)
        if cik is None:
            print("Ticker not found in the SEC table")
            continue
        print("CIK:", cik, "| padded:", cik_10(cik))
        sub = get_submissions(cik)
        if sub is None:
            continue
        print("Name:", sub.get("name"))
        print("Fiscal year end:", sub.get("fiscalYearEnd"))
        print("Industry:", sub.get("sicDescription"))
        print("Latest 10-K filings:")
        print(recent_filings(sub).to_string(index=False))