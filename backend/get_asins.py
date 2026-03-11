import urllib.request
import re
import time
import ssl
import json

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

def get_duckduckgo_results(query):
    url = 'https://html.duckduckgo.com/html/?q=' + urllib.parse.quote(query)
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
    try:
        html = urllib.request.urlopen(req, context=ctx).read().decode('utf-8')
        # find class="result__url" and extract href
        urls = re.findall(r'href="//duckduckgo\.com/l/\?uddg=([^"]+)"', html)
        decoded_urls = [urllib.parse.unquote(u) for u in urls]
        return decoded_urls
    except Exception as e:
        print("Error searching:", e)
        return []

def verify_asin(asin):
    url = f'https://www.amazon.in/dp/{asin}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        resp = urllib.request.urlopen(req, context=ctx)
        html = resp.read().decode('utf-8')
        if "Looking for something?" in html or "Sorry! We couldn't find that page" in html:
            return False
        return True
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        if e.code == 503:
            return True 
        return False
    except Exception as e:
        return False

queries = [
    'site:amazon.in "Casa De Amor" fertilizer',
    'site:amazon.in "Ugaoo Neem Oil"',
    'site:amazon.in "Trustbasket Epsom Salt"',
    'site:amazon.in "IFFCO Urban Magic Soil"',
    'site:amazon.in "Katyayani Copper Oxychloride"',
    'site:amazon.in "Garden Genie Neem Oil"',
    'site:amazon.in "Sansar Green Citrus Food"',
    'site:amazon.in "Utkarsh Fungfree Copper Fungicide"',
    'site:amazon.in "Bombay Greens Citrus Fertilizer"',
    'site:amazon.in "CityGreens Liquid Plant Food"',
    'site:amazon.in "Radha Krishna Agriculture Copper Fungicide"',
    'site:amazon.in "Plantic Organic Liquid Fertilizer"',
    'site:amazon.in "TrustBasket Bone Meal"',
    'site:amazon.in "Kraft Seeds Neem Oil"',
    'site:amazon.in "IFFCO Urban Seaweed Extract"',
    'site:amazon.in "Green Stix Citrus Fertilizer"'
]

valid_products = {}
for q in queries:
    urls = get_duckduckgo_results(q)
    print(f"URLs for {q}: {len(urls)}")
    found = False
    for u in urls:
        if 'amazon.in' in u:
            # try to extract ASIN
            match = re.search(r'/([A-Z0-9]{10})(?:[/?]|$)', u)
            if match:
                asin = match.group(1)
                # verify it's a real ASIN
                if verify_asin(asin):
                    valid_products[q] = asin
                    found = True
                    break
    if not found:
        valid_products[q] = "NOT_FOUND"
    time.sleep(1)

for q, asin in valid_products.items():
    print(f"{q} | {asin}")
