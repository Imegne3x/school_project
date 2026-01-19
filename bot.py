import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from tracker import fetch_status
from database import save_track
from scheduler import checker
from events import EVENTS_MAP, get_progress

TOKEN = "NT"

bot = Bot(TOKEN)
dp = Dispatcher()


@dp.message(Command("start"))
async def start(msg: types.Message):
    await msg.answer(
        "👋 Я бот отслеживания посылок Ozon\n\n"
        "Отправь мне трек-номер."
    )


@dp.message()
async def add_track(msg: types.Message):
    track = msg.text.strip().upper()

    event, moment, _ = fetch_status(track)
    save_track(msg.from_user.id, track, event, moment)

    progress, total = get_progress(event)

    await msg.answer(
        f"📦 Трек добавлен: {track}\n"
        f"Статус: {EVENTS_MAP.get(event, event)}\n"
        f"Прогресс: {progress}/{total}"
    )


async def main():
    asyncio.create_task(checker(bot))
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
