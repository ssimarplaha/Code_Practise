import requests

SEC_HEADERS = {
    "User-Agent": "YourAppName your.email@domain.com",
    "Accept-Encoding": "gzip, deflate",
    "Host": "www.sec.gov",
}

def ticker_to_cik(ticker: str) -> str:
    url = "https://www.sec.gov/files/company_tickers.json"
    data = requests.get(url, headers=SEC_HEADERS, timeout=30).json()
    t = ticker.upper()

    # company_tickers.json is a dict keyed by numeric strings ("0","1",...)
    for _, row in data.items():
        if row["ticker"].upper() == t:
            return str(row["cik_str"]).zfill(10)  # pad to 10 digits for SEC endpoints
    raise ValueError(f"Ticker not found: {ticker}")

def get_company_facts(cik10: str) -> dict:
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik10}.json"
    # Note: Host header can be omitted; requests sets it. Keeping SEC_HEADERS is fine.
    return requests.get(url, headers={**SEC_HEADERS, "Host": "data.sec.gov"}, timeout=30).json()


def main():
    tkr = input("Plase Enter the Ticker: ")

    ans = ticker_to_cik(tkr)
    
    print(ans)

main()