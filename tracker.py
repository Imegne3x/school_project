import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json",
    "Referer": "https://tracking.ozon.ru/",
    "X-O3-App-Name": "tpl-ui-ozon-track",
    "X-O3-App-Version": "release/TPLAPI-4428"
}

COOKIES = {
    "__Secure-ETC": "NICE TRY",
    "abt_data": "7.YO5i3rgjEoCPeFafdyMOT6ixiqPOP_iMBXJIO_v9Usba4TbS9Uqa_AgLVBSbnJYPI7_euWBr9Fc6xkaiu1Z6HJt3fciv9aDvpdpysaUAA2bHAIwjcZ0H6kE44CxqiTh9N3oN5vX4NhhkfmefPZH1NYIs3pQnOHwD1lel4_9K7ReR-LD9m4usa32_AsDqkC-aswkU8ivpfZ4-0DnRghfZWyHr9X37xzGnEJy7NGoJF5foZ7f8_UZYRe8c69SSOymKeECmHKrJj0kGwK1UZK8FCkWv6JrM3klD1f4mt474nvgoV8DdDJwFycRVppzTwKxgiQAEULIGv_8ZIANE0R1CE3QrMsnsD-UAuqwuZbyyYoWvzyS7TPDP6fqhfftpmEf67PCSZ1yDcJwxmbgMoLtT03I46M2AQ-3Wzkn7CcuC3pky1X8l1375u4t-rYWHulAXAmuFpmCc9PTpEQmCTU2I6cFjFAdO2kPriqk4Nb9l"
}


def fetch_status(track):
    url = f"https://tracking.ozon.ru/p-api/ozon-track-bff/tracking/{track}"
    r = requests.get(url, headers=HEADERS, cookies=COOKIES, timeout=10)
    r.raise_for_status()
    data = r.json()
    last = data["items"][-1]
    return last["event"], last["moment"], data
