import asyncio
import sqlite3
from datetime import datetime, timezone, timedelta

import requests
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

# ================== НАСТРОЙКИ ==================
API_TOKEN = "NT"
CHECK_INTERVAL = 1800
DEFAULT_GMT = 5 

# ================== OZON ==================
HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json",
    "Referer": "https://tracking.ozon.ru/",
    "X-O3-App-Name": "tpl-ui-ozon-track",
    "X-O3-App-Version": "release/TPLAPI-4428"
}

COOKIES = {
    "__Secure-ETC": "8da8e3f5f96ab3382e7cb55dafdc9160",
    "abt_data": "7.YO5i3rgjEoCPeHFxiZrJ4wEFafdyMOT6ixiqPOP_iMeBXJIO_v9Usba4TbS9Uqa_AgLVB1SbnJYPI7_euWtVo9Br9Fc6xkaiu1Z6HJt3fciv9aDvpdpysaUAA2bHAIwjcZ0H6kE44CxqiTh9N3oN5vX4NhhkfmefPZH1NYIs3pQnOHwD1lel4_9K7ReR-LD9m4usa32_AsDqkC-aswkU8ivpfZ4-0DnRghfZWyHr9X37xzGnEJy7NGoJF5foZ7f8_UZYRe8c69SSOymKeECmHKrJj0kGwK1UZK8FCkWv6JrM3klD1f4mt474nvgoV8DdDJwFycRVppzTwKxgiQAEULIGv_8ZIANE0R1CE3QrMsnsD-UAuqwuZbyyYoWvzyS7TPDP6fqhfftpmEf67PCSZ1yDcJwxmbgMoLtT03I46M2AQ-3Wzkn7CcuC3pky1X8l1375u4t-rYWHulAXAmuFpmCc9PTpEQmCTU2I6cFjFAdO2kPriqk4Nb9l"
}

# ================== BOT ==================
bot = Bot(API_TOKEN)
dp = Dispatcher()

# ================== DB ==================
conn = sqlite3.connect("bot.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS tracks (
    user_id INTEGER,
    track TEXT,
    last_event TEXT,
    last_moment TEXT,
    gmt INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    track TEXT,
    request_time TEXT,
    response TEXT
)
""")
conn.commit()

# ================== EVENTS ==================
EVENTS_MAP = {
    "Created": "📦 Заказ создан",
    "TransferringToDelivery": "🚚 Передаётся в доставку",
    "WayToCity": "✈️ В пути",
    "ParcelDepartureFromCarrier": "📤 Отправлен перевозчиком",
    "ArrivedToOutwardExchangeOffice": "🏤 Экспортный центр",
    "OutFromOutwardExchangeOffice": "🛫 Покинул экспорт",
    "ArrivedAtDestinationCountry": "🇷🇺 Прибыл в страну",
    "CustomsClearanceStarted": "🛃 Передан на таможню",
    "CustomsClearanceInProgress": "🛃 Таможенное оформление",
    "CustomsCleared": "✅ Выпущен таможней",
    "InDelivery": "🚚 В доставке",
    "ArrivedToPickupPoint": "📍 В ПВЗ",
    "Delivered": "🎉 Получен"
}

ALL_EVENTS = list(EVENTS_MAP.keys())

# ================== KEYBOARDS ==================
def main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ Добавить трек"), KeyboardButton(text="📝 Мои треки")],
            [KeyboardButton(text="🗑 Удалить трек"), KeyboardButton(text="🌐 GMT")],
            [KeyboardButton(text="📜 Логи")]
        ],
        resize_keyboard=True
    )

def track_inline(track):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Обновить", callback_data=f"update:{track}")]
        ]
    )

# ================== OZON REQUEST ==================
def fetch_status(track):
    url = f"https://tracking.ozon.ru/p-api/ozon-track-bff/tracking/{track}"
    r = requests.get(url, headers=HEADERS, cookies=COOKIES, timeout=10)
    r.raise_for_status()
    data = r.json()
    last = data["items"][-1]
    return last["event"], last["moment"], data

def format_time(iso, gmt):
    dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    dt = dt.astimezone(timezone(timedelta(hours=gmt)))
    return dt.strftime("%Y-%m-%d %H:%M:%S")

def progress(event):
    if event not in ALL_EVENTS:
        return "□□□□□□□ 0/0"
    idx = ALL_EVENTS.index(event) + 1
    total = len(ALL_EVENTS)
    bar = "■" * idx + "□" * (total - idx)
    return f"{bar} {idx}/{total}"

# ================== COMMANDS ==================
@dp.message(Command("start"))
async def start(msg: types.Message):
    await msg.answer(
        "👋 OZON Tracking Bot\n\n"
        "Добавляй треки и получай авто‑обновления.",
        reply_markup=main_menu()
    )

# ================== TEXT HANDLER ==================
@dp.message()
async def text_handler(msg: types.Message):
    text = msg.text.strip()

    if text == "➕ Добавить трек":
        await msg.answer("✏️ Отправь трек номер")
        return

    if text.startswith("UY") or text.startswith("OZON"):
        track = text
        cursor.execute(
            "INSERT INTO tracks VALUES (?,?,?,?,?)",
            (msg.from_user.id, track, "", "", DEFAULT_GMT)
        )
        conn.commit()
        await msg.answer(f"✅ Трек {track} добавлен", reply_markup=main_menu())
        return

    if text == "📝 Мои треки":
        cursor.execute(
            "SELECT track, last_event, last_moment, gmt FROM tracks WHERE user_id=?",
            (msg.from_user.id,)
        )
        rows = cursor.fetchall()
        if not rows:
            await msg.answer("❌ Треков нет")
            return

        for track, event, moment, gmt in rows:
            if event:
                txt = (
                    f"📦 {track}\n"
                    f"{EVENTS_MAP.get(event, event)}\n"
                    f"📊 {progress(event)}\n"
                    f"⏰ {moment}"
                )
            else:
                txt = f"📦 {track}\n⏳ Ожидание первого статуса"
            await msg.answer(txt, reply_markup=track_inline(track))
        return

    if text == "🗑 Удалить трек":
        await msg.answer("✏️ Отправь трек для удаления")
        return

    if text == "🌐 GMT":
        await msg.answer("✏️ Отправь GMT (например 5)")
        return

    if text.isdigit():
        gmt = int(text)
        cursor.execute(
            "UPDATE tracks SET gmt=? WHERE user_id=?",
            (gmt, msg.from_user.id)
        )
        conn.commit()
        await msg.answer(f"✅ GMT установлен: {gmt}")
        return

# ================== CALLBACK ==================
@dp.callback_query()
async def callbacks(cb: types.CallbackQuery):
    if cb.data.startswith("update:"):
        track = cb.data.split(":")[1]
        event, moment, _ = fetch_status(track)
        cursor.execute(
            "UPDATE tracks SET last_event=?, last_moment=? WHERE track=?",
            (event, format_time(moment, DEFAULT_GMT), track)
        )
        conn.commit()
        await cb.message.answer(
            f"🔄 {track}\n"
            f"{EVENTS_MAP.get(event, event)}\n"
            f"📊 {progress(event)}\n"
            f"⏰ {format_time(moment, DEFAULT_GMT)}"
        )
        await cb.answer()

# ================== BACKGROUND ==================
async def background():
    while True:
        cursor.execute("SELECT user_id, track, last_event, last_moment, gmt FROM tracks")
        for user_id, track, last_event, last_moment, gmt in cursor.fetchall():
            try:
                event, moment, raw = fetch_status(track)
                moment_fmt = format_time(moment, gmt)

                if event != last_event or moment_fmt != last_moment:
                    cursor.execute(
                        "UPDATE tracks SET last_event=?, last_moment=? WHERE track=?",
                        (event, moment_fmt, track)
                    )
                    conn.commit()

                    await bot.send_message(
                        user_id,
                        f"📦 {track}\n"
                        f"{EVENTS_MAP.get(event, event)}\n"
                        f"📊 {progress(event)}\n"
                        f"⏰ {moment_fmt}"
                    )
            except Exception as e:
                print("Ошибка OZON:", e)

        await asyncio.sleep(CHECK_INTERVAL)

# ================== RUN ==================
async def main():
    asyncio.create_task(background())
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
