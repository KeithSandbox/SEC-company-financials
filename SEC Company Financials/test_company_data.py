# test_company_data.py: check the code against figures taken from the companies' own 10-Ks

from company_data import get_financials
from sec_lookup import load_ticker_table

# (ticker, fiscal year end, revenue in $ millions, net income in $ millions)
KNOWN = [
    ("AAPL", "2023-09-30", 383285, 96995),
    ("AAPL", "2024-09-28", 391035, 93736),
    ("MSFT", "2024-06-30", 245122, 88136),
    ("TSLA", "2023-12-31", 96773, 14997),
    ("TSLA", "2024-12-31", 97690, 7091),

]
TOLERANCE = 0.005            # 0.5 percent, to allow for small restatements

table = load_ticker_table()
cache = {}
passed = 0
for ticker, year_end, revenue_m, income_m in KNOWN:
    if ticker not in cache:
        cache[ticker] = get_financials(ticker, table)["data"]
    data = cache[ticker]
    row = data[data["end"] == year_end] if data is not None else []
    if len(row) == 0:
        print(f"MISSING  {ticker} {year_end}")
        continue
    rev = row["revenue"].iloc[0] / 1e6
    inc = row["net_income"].iloc[0] / 1e6
    ok = abs(rev - revenue_m) <= TOLERANCE * revenue_m and abs(inc - income_m) <= TOLERANCE * abs(income_m)
    print(f"{'PASS' if ok else 'FAIL'}     {ticker} {year_end}: revenue {rev:,.0f} (expected {revenue_m:,}), "
          f"net income {inc:,.0f} (expected {income_m:,})")
    passed += ok

print(f"\n{passed} of {len(KNOWN)} checks passed")