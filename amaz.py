import requests
from bs4 import BeautifulSoup
import csv
import time

base_url = "https://www.amazon.in"

search_query = input("Enter product to search: ").strip() or "wireless earbuds"
search_url = f"{base_url}/s?k={search_query.replace(' ', '+')}"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:130.0) Gecko/20100101 Firefox/130.0",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
}

asins = set()  


for page in range(1, 3):  
    print(f"Fetching ASINs from page {page}...")
    url = f"{search_url}&page={page}"
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")

    for item in soup.select("div[data-asin]"):
        asin = item.get("data-asin")
        if asin and asin.strip():
            asins.add(asin)

    time.sleep(1)

asins = list(asins)
print(f"Found {len(asins)} unique ASINs.\n")


products = []  # store data before writing

for count, asin in enumerate(asins, 1):
    product_url = f"{base_url}/dp/{asin}"
    response = requests.get(product_url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")

    title_tag = soup.select_one("#productTitle")
    full_title = title_tag.get_text().strip() if title_tag else "No title"
    title = " ".join(full_title.split()[:8])

    price = None
    price_tag = soup.select_one("span.a-price span.a-offscreen")
    if price_tag:
        try:
            price_text = price_tag.get_text().replace("₹", "").replace(",", "").strip()
            price = float(price_text)
        except:
            price = None

    rating = None
    rating_tag = soup.select_one("span[data-precision][class*='a-icon-alt']")
    if not rating_tag:
        rating_tag = soup.select_one("span.a-icon-alt")
    if rating_tag:
        try:
            rating = float(rating_tag.get_text().split()[0])
        except:
            rating = None

    reviews_count = None
    reviews_tag = soup.select_one("#acrCustomerReviewText")
    if reviews_tag:
        try:
            reviews_count = int(reviews_tag.get_text().split()[0].replace(",", ""))
        except:
            reviews_count = None

    availability_tag = soup.select_one("#availability span")
    availability = availability_tag.get_text().strip() if availability_tag else "In Stock"


    img_tag = soup.select_one("#imgTagWrapperId img")
    image_url = img_tag['src'] if img_tag else None

    products.append([asin, title, price, rating, reviews_count, availability, product_url, image_url])

    print(f"{count}/{len(asins)} | ASIN: {asin} | Title: {title} | Price: {price} | Rating: {rating}")

    time.sleep(1)

products.sort(key=lambda x: (x[2] is None, x[2]))

with open("amazon_products.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "ASIN", "Title", "Price", "Rating",
        "Reviews Count", "Availability", "Product URL", "Image URL"
    ])
    writer.writerows(products)

print("\n✅ Scraping completed. Results saved in 'amazon_products.csv' (sorted by price).")
