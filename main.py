import asyncio
import logging
import aiohttp

from database import Database
from parser import TelemartParser
from tg_bot import bot, dp

async def price_monitor(db: Database, parser: TelemartParser, tg_bot):
    while True:
        try:
            products = await db.get_all_products()
            for p_id, link, name, old_price in products:
                new_data = await parser.get_name_and_price(link)
                new_price = new_data.get('price')
                
                if new_price and old_price and new_price != old_price:
                    await db.update_price(p_id, new_price)
                    if new_price < old_price:
                        followers = await db.get_product_followers(p_id)
                        for user_id in followers:
                            try:
                                await tg_bot.send_message(
                                    chat_id=user_id, 
                                    text=f"📉 **Price drop alert!**\n\n[{name}]({link})\nOld price: ~~{old_price:,}₴~~\nNew price: **{new_price:,}₴**",
                                    parse_mode="Markdown",
                                    disable_web_page_preview=True
                                )
                            except Exception as e:
                                logging.error(f"Failed to send message to {user_id}: {e}")
            await asyncio.sleep(15 * 60)
        except Exception as e:
            logging.error(f"Error in price monitor loop: {e}")
            await asyncio.sleep(60)

async def main():
    logging.basicConfig(level=logging.INFO)
    print("Starting Iron Price Monitor...")
    
    db = Database("bot.db")
    await db.connect()
    await db.init()
    
    async with aiohttp.ClientSession() as session:
        parser = TelemartParser(session)
        
        asyncio.create_task(price_monitor(db, parser, bot))
        
        await dp.start_polling(bot, db=db, parser=parser)
        
    await db.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
