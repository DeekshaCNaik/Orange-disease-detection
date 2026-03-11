import urllib.request
import urllib.parse
import re
import time

products = [
    "Casa De Amor Citrus Plant Fertilizer",
    "Ugaoo Neem Oil",
    "TrustBasket Epsom Salt",
    "IFFCO Urban Seaweed Extract",
    "Katyayani Copper Oxychloride",
    "Garden Genie Neem Oil",
    "Sansar Green Citrus Food",
    "Utkarsh Fungfree Copper Fungicide",
    "Bombay Greens Citrus Fertilizer",
    "CityGreens Liquid Plant Food",
    "Radha Krishna Agriculture Copper Fungicide",
    "Plantic Organic Liquid Fertilizer",
    "TrustBasket Bone Meal",
    "Kraft Seeds Neem Oil",
    "IFFCO Urban Magic Soil",
    "Green Stix Citrus Fertilizer"
]

for p in products:
    url = f"https://html.duckduckgo.com/html/?q=site:amazon.in/dp+{urllib.parse.quote(p)}"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
    try:
        html = urllib.request.urlopen(req).read().decode('utf-8')
        # Find ASIN
        match = re.search(r'amazon\.in/.*?/dp/([A-Z0-9]{10})', html)
        if match:
             # verify it
             asin = match.group(1)
             test_url = f"https://www.amazon.in/dp/{asin}"
             req2 = urllib.request.Request(test_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
             try:
                 html2 = urllib.request.urlopen(req2).read().decode('utf-8')
                 if "Looking for something?" not in html2 and "Sorry! We couldn't find that page" not in html2:
                     print(f"{p}: {asin} [VALID]")
                 else:
                     print(f"{p}: {asin} [INVALID - 404 PAGE]")
             except urllib.error.HTTPError as e:
                 if e.code == 503:
                     print(f"{p}: {asin} [VALID - 503 BOT BLOCK]")
                 else:
                     print(f"{p}: {asin} [INVALID - {e.code}]")
        else:
             print(f"{p}: NOT FOUND")
    except Exception as e:
        print(f"{p}: ERROR {e}")
    time.sleep(1)
