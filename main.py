import asyncio, logging, os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

logging.basicConfig(level=logging.INFO)
BOT_TOKEN = '8640819180:AAEIyjRML4St7yzw0O2HwsjIoCeSN1k4ZAU'
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

PRICES = {40: 25, 80: 50, 120: 70, 400: 235}
CARD = "5375 4112 1234 5678"
user_data = {}

def main_menu():
    kb = [
        [InlineKeyboardButton(text="🛒 Купить Robux", callback_data="buy")],
        [InlineKeyboardButton(text="💰 Цены", callback_data="prices"), InlineKeyboardButton(text="📞 Поддержка", callback_data="support")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

def back_btn():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data="main")]
    ])

@dp.message(Command("start"))
async def start(msg: types.Message):
    await msg.answer(
        "🎮 Добро пожаловать в магазин Robux!\n"
        "У нас можно купить Robux на свой аккаунт за гривны.\n"
        "Хороших покупок!",
        reply_markup=main_menu()
    )

@dp.callback_query(F.data == "main")
async def back_main(call: types.CallbackQuery):
    await call.message.edit_text(
        "🎮 Добро пожаловать в магазин Robux!\n"
        "У нас можно купить Robux на свой аккаунт за гривны.\n"
        "Хороших покупок!",
        reply_markup=main_menu()
    )

@dp.callback_query(F.data == "buy")
async def buy(call: types.CallbackQuery):
    kb = [
        [InlineKeyboardButton(text="🎮 40 Robux — 25 грн", callback_data="order_40"), InlineKeyboardButton(text="🎮 80 Robux — 50 грн", callback_data="order_80")],
        [InlineKeyboardButton(text="🎮 120 Robux — 70 грн", callback_data="order_120"), InlineKeyboardButton(text="🎮 400 Robux — 235 грн", callback_data="order_400")],
        [InlineKeyboardButton(text="✏️ Своё количество", callback_data="custom")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="main")],
    ]
    await call.message.edit_text("🎮 Выберите количество Robux:", reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))

@dp.callback_query(F.data.startswith("order_"))
async def order(call: types.CallbackQuery):
    robux = int(call.data.replace("order_", ""))
    price = PRICES[robux]
    user_data[call.from_user.id] = {"robux": robux, "price": price}
    kb = [
        [InlineKeyboardButton(text="🎮 Геймпасс", callback_data="method_gamepass"), InlineKeyboardButton(text="👤 Аккаунт", callback_data="method_account")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="buy")],
    ]
    await call.message.edit_text(
        f"🎮 Покупка {robux} Robux\n💰 Цена: {price} грн\n\nВыберите способ:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=kb)
    )

@dp.callback_query(F.data.startswith("method_"))
async def method(call: types.CallbackQuery):
    method = call.data.replace("method_", "")
    user_data[call.from_user.id]["method"] = method
    if method == "gamepass":
        await call.message.edit_text("🎮 Введите ваш ник в Roblox:", reply_markup=back_btn())
    else:
        await call.message.edit_text("👤 Введите ник + пароль от аккаунта:", reply_markup=back_btn())

@dp.callback_query(F.data == "custom")
async def custom(call: types.CallbackQuery):
    await call.message.edit_text("✏️ Введите количество Robux:", reply_markup=back_btn())

@dp.message(F.text.regexp(r'^\d+$'))
async def handle_amount(msg: types.Message):
    uid = msg.from_user.id
    if uid not in user_data or 'robux' not in user_data[uid]:
        try:
            robux = int(msg.text)
            price = round(robux * 0.60)
            user_data[uid] = {"robux": robux, "price": price}
            kb = [
                [InlineKeyboardButton(text="🎮 Геймпасс", callback_data="method_gamepass"), InlineKeyboardButton(text="👤 Аккаунт", callback_data="method_account")],
            ]
            await msg.answer(
                f"🎮 Покупка {robux} Robux\n💰 Цена: {price} грн\n\nВыберите способ:",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=kb)
            )
        except:
            await msg.answer("❌ Введите число!")
    else:
        user_data[uid]["nickname"] = msg.text
        data = user_data[uid]
        kb = [
            [InlineKeyboardButton(text="✅ Я оплатил", callback_data="paid"), InlineKeyboardButton(text="🔙 Отмена", callback_data="main")],
        ]
        await msg.answer(
            f"🎮 Заказ: {data['robux']} Robux\n"
            f"💰 Сумма: {data['price']} грн\n"
            f"👤 {data.get('method','')}: {msg.text}\n\n"
            f"💳 Оплата на карту:\n{CARD}\n\n"
            f"После оплаты нажмите кнопку:",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=kb)
        )

@dp.callback_query(F.data == "paid")
async def paid(call: types.CallbackQuery):
    await call.message.edit_text("✅ Спасибо! Ваш заказ принят. Robux будут зачислены в течение 24 часов.", reply_markup=main_menu())
    if call.from_user.id in user_data:
        del user_data[call.from_user.id]

@dp.callback_query(F.data == "prices")
async def prices(call: types.CallbackQuery):
    text = "💰 Цены:\n\n"
    for r, p in PRICES.items():
        text += f"🎮 {r} Robux — {p} грн\n"
    text += "\n✏️ Своё количество — 0.60 грн/робукс"
    await call.message.edit_text(text, reply_markup=back_btn())

@dp.callback_query(F.data == "support")
async def support(call: types.CallbackQuery):
    await call.message.edit_text("📞 Поддержка: @cf_mz", reply_markup=back_btn())

@dp.message()
async def other(msg: types.Message):
    await msg.answer("🎮 Главное меню:", reply_markup=main_menu())

async def main():
    logger.info("Бот запущен!")
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
