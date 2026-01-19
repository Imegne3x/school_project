PIPELINE = [
    "Created",
    "TransferringToDelivery",
    "WayToCity",
    "ArrivedAtDestinationCountry",
    "CustomsClearanceStarted",
    "CustomsCleared",
    "ArrivedToSortingCenter",
    "ArrivedToPickupPoint",
    "Delivered"
]

EVENTS_MAP = {
    "Created": "📦 Заказ создан",
    "TransferringToDelivery": "🚚 Передан в доставку",
    "WayToCity": "✈️ В пути",
    "ArrivedAtDestinationCountry": "🇷🇺 Прибыл в страну назначения",
    "CustomsClearanceStarted": "🛃 Начато таможенное оформление",
    "CustomsCleared": "✅ Таможня пройдена",
    "ArrivedToSortingCenter": "🏤 Прибыл в сортировочный центр",
    "ArrivedToPickupPoint": "📍 Прибыл в пункт выдачи",
    "Delivered": "🎉 Получен"
}

SMART_TRANSITIONS = {
    ("ArrivedAtDestinationCountry", "CustomsClearanceStarted"):
        "🛃 Посылка передана на таможенное оформление",

    ("CustomsClearanceStarted", "CustomsCleared"):
        "🎉 Отличные новости!\nПосылка прошла таможню",

    ("ArrivedToPickupPoint", "Delivered"):
        "📦 Посылка получена"
}


def get_progress(event):
    if event not in PIPELINE:
        return 0, len(PIPELINE)
    return PIPELINE.index(event) + 1, len(PIPELINE)
