import json


tokens: list[tuple[str]] = []
with open("tokens.json", encoding="utf-8") as f:
    tokens = json.loads(f.read())["pairs"]


tokens = list(map(lambda cur: (cur, "USDT"), tokens))

print(tokens)

    