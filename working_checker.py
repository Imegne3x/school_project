from docx import Document
import requests
import re

# Скачиваем файл
doc_url = "https://vk.com/doc296033161_692926554?hash=JpGKgoOIdW08hxOhzHOuU7fF4dNtoWFrok1qZ5Mhmhw&dl=LzrYy9ZW4SnTUjvuYxq13mXGZPxk8qtlykWuhAomsY0&api=1&no_preview=1"
response = requests.get(doc_url)
with open("schedule.docx", "wb") as f:
    f.write(response.content)
print("Файл скачан ✅")

doc = Document("schedule.docx")
target_group = "24-27"
schedule = []

for table in doc.tables:
    for row in table.rows:
        cells = [c.text.strip() for c in row.cells]
        if target_group in cells:
            for i, cell in enumerate(cells):
                if re.match(r"^\dп\.$", cell):  # номер пары: 1п., 2п., 3п.
                    para = cell
                    subject = ""
                    room = ""
                    # ищем предмет и кабинет
                    for j in range(i+1, len(cells)):
                        if cells[j] == "" or cells[j] == target_group:
                            continue
                        # если ячейка содержит каб., лаб., к/л или с/з → это кабинет
                        if re.search(r"(каб\.|лаб\.|к/л|с/з)", cells[j], re.IGNORECASE):
                            room = cells[j]
                            break
                        else:
                            subject = cells[j]
                    schedule.append(f"{target_group} — {para} — {subject} — {room}")

if schedule:
    print(f"Расписание для группы {target_group}:")
    for s in schedule:
        print(s)
else:
    print(f"Расписание для группы {target_group} не найдено")
