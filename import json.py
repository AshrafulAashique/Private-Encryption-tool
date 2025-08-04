import json

with open("vault.json", "r") as f:
    data = json.load(f)

for service, encrypted in data.items():
    print(f"{service}: {encrypted}")
