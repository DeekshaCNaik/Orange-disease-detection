import urllib.request
import re
import urllib.parse
import time

products = [
    "Casa De Amor Citrus Plant Fertilizer",
    "Ugaoo Neem Oil For Plants",
    "TrustBasket Epsom Salt",
    "IFFCO Urban Seaweed Extract",
    "Katyayani Copper Oxychloride",
    "Garden Genie Neem Oil",
    "Sansar Green Citrus Food",
    "Utkarsh Fungfree Copper Fungicide",
    "Bombay Greens Citrus Fertilizer",
    "CityGreens Liquid Plant Food",
    "Radha Krishna Copper Fungicide",
    "Plantic Organic Liquid Fertilizer",
    "TrustBasket Bone Meal",
    "Kraft Seeds Neem Oil",
    "IFFCO Urban Magic Soil",
    "Green Stix Fertilizer"
]

for p in products:
    url = f"https://www.amazon.in/s?k={urllib.parse.quote(p)}"
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/112.0',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5'
    })
    try:
        html = urllib.request.urlopen(req).read().decode('utf-8')
        # Find all ASINs
        asins = re.findall(r'data-asin="([A-Z0-9]{10})"', html)
        if asins:
             print(f"{p}: {asins[0]}")
        else:
             print(f"{p}: NOT FOUND (No data-asin)")
    except Exception as e:
        print(f"{p}: ERROR {e}")
    time.sleep(2)
