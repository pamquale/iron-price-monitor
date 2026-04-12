import asyncio
import logging
import aiohttp
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database import Database
from parser import TelemartParser
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is not set in .env file")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

class AddProductStates(StatesGroup):
    waiting_for_link = State()

def get_main_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Add Product", callback_data="add_product")
    builder.button(text="📋 My Follows", callback_data="my_follows")
    builder.adjust(2)
    return builder.as_markup()

@dp.message(CommandStart())
async def cmd_start(message: Message, db: Database):
    await db.add_user(user_id=message.from_user.id)
    await message.answer(
        "Welcome to Iron Price Monitor! 🖥️\n"
        "I will track Telemart prices for you.",
        reply_markup=get_main_keyboard()
    )

@dp.callback_query(F.data == "add_product")
async def cb_add_product(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(AddProductStates.waiting_for_link)
    await callback.message.answer("Please send me the Telemart product link:")

@dp.message(AddProductStates.waiting_for_link, F.text.startswith("http"))
async def process_product_link(message: Message, state: FSMContext, db: Database, parser: TelemartParser):
    link = message.text
    msg = await message.answer("⏳ Processing link...")
    
    product = await parser.get_name_and_price(link)
    
    if not product['name']:
        await msg.edit_text("❌ Failed to parse the product. Check the link.")
        await state.clear()
        return

    # Add product and get its ID
    product_id = await db.add_product(link=link, name=product['name'], price=product['price'])
    
    if product_id:
        # Link user to this product
        await db.add_follow(user_id=message.from_user.id, product_id=product_id)
        await msg.edit_text(f"✅ Added *{product['name']}* to your tracking list!\nCurrent price: {product['price']:,}₴", parse_mode="Markdown")
    else:
        await msg.edit_text("❌ Failed to add the product to the database.")
        
    await state.clear()

@dp.callback_query(F.data == "my_follows")
async def cb_my_follows(callback: CallbackQuery, db: Database):
    await callback.answer()
    user_id = callback.from_user.id
    follows = await db.get_user_follows(user_id=user_id)
    
    if not follows:
        await callback.message.answer("You are not tracking any products yet.")
        return
        
    text = "📋 **Your tracked products:**\n\n"
    for p_id, link, name, price in follows:
        text += f"🔹 [{name}]({link})\n💵 Price: {price:,}₴\n\n"
        
    await callback.message.answer(text, parse_mode="Markdown", disable_web_page_preview=True)
