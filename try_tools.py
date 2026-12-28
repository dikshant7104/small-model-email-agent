import json
from tools import search_email, read_email

with open("data/inboxes.json") as file:
    inbox = json.load(file)

