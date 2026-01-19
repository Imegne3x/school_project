import asyncio
from tracker import fetch_status
from database import get_tracks, save_track
from events import EVENTS_MAP, SMART_TRANSITIONS, get_progress


async def checker(bot, interval=30):
    while True:
        tracks = get_tracks()

        for user_id, track, old_event in tracks:
            try:
                new_event, moment, _ = fetch_status(track)

                if new_event != old_event:
                    # умное уведомление
                    text = SMART_TRANSITIONS.get(
                        (old_event, new_event),
                        f"📦 Новый статус:\n{EVENTS_MAP.get(new_event, new_event)}"
                    )

                    progress, total = get_progress(new_event)

                    message = (
                        f"{text}\n\n"
                        f"📦 Трек: {track}\n"
                        f"📊 Прогресс: {progress}/{total}"
                    )

                    await bot.send_message(user_id, message)
                    save_track(user_id, track, new_event, moment)

            except Exception as e:
                print("Ошибка:", e)

        await asyncio.sleep(interval)
