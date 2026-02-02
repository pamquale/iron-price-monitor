import asyncio
import aiohttp
from parser import TelemartParser

async def start_bot():
    async with aiohttp.ClientSession() as session:
        parser = TelemartParser(session)
        product_link = "https://telemart.ua/ua/products/hexo-gaming-mainstream-pro-hgmp-7500fn5060ti-32s1tbk-black/"
        name_and_price = await parser.get_name_and_price(product_link)
        if name_and_price["name"] is None and name_and_price["price"] is None:
            print("The product name and price was not found.")
        elif name_and_price["name"] is None:
            print(f"The product name was not found. But the price is {name_and_price['price']:,}₴.")
        elif name_and_price["price"] is None:
            print(f"The price of the {name_and_price['name']} was not found.")
        else:
            print(f"The price of {name_and_price['name']} is {name_and_price['price']:,}₴.")

if __name__ == "__main__":
    asyncio.run(start_bot())