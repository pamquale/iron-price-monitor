import aiohttp
from bs4 import BeautifulSoup

headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
}

async def find_name_and_price(link):
    response = aiohttp.get(url=link, headers=headers)
    response.raise_for_status()
    content = response.text
    soup = BeautifulSoup(content, "html.parser")
    product_name = soup.select_one(".card-block__title")
    if product_name:
        product_name = product_name.text
        product_name = product_name.split("/")[0].strip()
    else:
        product_name = None
    product_price = soup.select_one(".card-block__price-summ")
    if product_price:
        product_price = product_price.text
        numbers = [char for char in product_price if char.isnumeric()]
        product_price = int(''.join(numbers))
    else:
        product_price = None

    return {"name": product_name, "price": product_price}
