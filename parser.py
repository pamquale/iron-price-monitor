import aiohttp
import asyncio
from bs4 import BeautifulSoup

headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
}

class TelemartParser:
    def __init__(self, session):
        self.session = session

    async def get_name_and_price(self, product_link):
        try:
            async with self.session.get(product_link, headers=headers, timeout=10) as response:
                response.raise_for_status()
                content = await response.text()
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
        except asyncio.TimeoutError as error:
            print(f"Timeout error: {str(error)}")
            return {"name": None, "price": None}
        except aiohttp.ClientConnectorError as error:
            print(f"Client connection error: {str(error)}")
            return {"name": None, "price": None}
        except Exception as error:
            print(f"Unknown error: {str(error)}")
            return {"name": None, "price": None}

async def main():
    async with aiohttp.ClientSession() as session:
        parser = TelemartParser(session)
        product_link = "https://telemart.ua/ua/products/hexo-gaming-mainstream-pro-hgmp-7500fn5060ti-32s1tbk-black/"
        name_and_price = await parser.get_name_and_price(product_link)
        print(name_and_price)

if __name__ == "__main__":
    asyncio.run(main())
