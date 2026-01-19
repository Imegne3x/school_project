import requests

# 🔑 Твой access_token
ACCESS_TOKEN =   "vk1.a.-9N6s9NyuqyH8gwvWyXBxH1ydrlaly5S0tM3dwoDd-wfn-g6tfksWoTALjYXsqnfzN55G83kSEvX1qjcMjr193Jt_y0s78YBSGZeXggNGTFPKPQYBvdRRU8DBsk6lpRUa0vKpCQpQb1KYHyiHi888ur6QX4k5gBIAEr3yELC0UbwLYhSKmzc4N-CmKYaN_O0g"
API_VERSION = "5.199"

# Короткий адрес группы
DOMAIN = "rasp_chpou"

# Сколько последних постов проверять
COUNT = 200

# 1️⃣ Получаем посты с стены
params = {
    "access_token": ACCESS_TOKEN,
    "v": API_VERSION,
    "domain": DOMAIN,
    "count": COUNT,
    "filter": "owner"  # только посты самой группы
}

response = requests.get("https://api.vk.com/method/wall.get", params=params).json()

if "error" in response:
    raise Exception(response["error"])

items = response["response"]["items"]

# 2️⃣ Ищем посты с текстом "Расписание занятий на" и "Изменения на"
schedule_posts = []
change_posts = []

for post in items:
    text = post.get("text", "")
    attachments = post.get("attachments", [])

    # Посты с расписанием
    if "Расписание занятий на" in text:
        doc_url = None
        for att in attachments:
            if att["type"] == "doc":
                doc = att["doc"]
                if doc["ext"] in ("doc", "docx"):
                    doc_url = doc["url"]
        schedule_posts.append({
            "post_id": post["id"],
            "text": text,
            "doc_url": doc_url
        })

    # Посты с изменениями
    elif "Изменения на" in text:
        change_posts.append({
            "post_id": post["id"],
            "text": text
        })

# 3️⃣ Выводим результаты
print("=== Расписания ===")
if not schedule_posts:
    print("❌ Посты с расписанием не найдены")
else:
    for p in schedule_posts:
        print(f"Пост ID: {p['post_id']}")
        print(f"Текст: {p['text'][:100]}")  # первые 100 символов
        print(f"Ссылка на Word: {p['doc_url']}\n")

print("=== Изменения ===")
if not change_posts:
    print("❌ Посты с изменениями не найдены")
else:
    for p in change_posts:
        print(f"Пост ID: {p['post_id']}")
        print(f"Текст: {p['text']}")  # первые 100 символов
