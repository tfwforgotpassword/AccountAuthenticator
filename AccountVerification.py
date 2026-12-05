import time
import json
import zmq
from pathlib import Path
import uuid
import random
context = zmq.Context()
socket = context.socket(zmq.REP)
socket.bind("tcp://*:5554")
BASE = Path(__file__).resolve().parent
ACCOUNTS = BASE / "AdventureInventorAccounts.json"

def write_json(path, data):
    # Publish the file only after writing is complete.
    temp = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    temp.write_text(
        json.dumps(data, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )
    temp.replace(path)

while True:
    message = socket.recv_string()
    print(f"Received request from client: {message}")
    if message.startswith("register"):
        user_and_pw = message[9:]#'register' and space
        info_list = user_and_pw.split(" ")
        if ACCOUNTS.exists():
            accounts = json.loads(ACCOUNTS.read_text(encoding="utf-8"))
        else:
            accounts = {}
        username_overlap = False
        new_id = len(accounts) + 1
        print(new_id)
        for user in accounts:
            print(user)
            if info_list[0] == accounts[user]["username"]:
                socket.send_string("Username already in use")
                username_overlap = True
        if not username_overlap:
            accounts[new_id] = {
                    "username": info_list[0],
                    "password": info_list[1]
            }
            write_json(ACCOUNTS, accounts)
            socket.send_string("Account created")
    if message.startswith("login"):
        user_and_pw = message[6:]
        info_list = user_and_pw.split(" ")
        if ACCOUNTS.exists():
            accounts = json.loads(ACCOUNTS.read_text(encoding="utf-8"))
        else:
            accounts = {}
        found_account = False
        for user in accounts:
            if info_list[0] == accounts[user]["username"]:
                print(info_list[1])
                if info_list[1] == accounts[user]["password"]:
                    found_account = True
                    break
        if found_account:
            socket.send_string("Logged in")
        else:
            socket.send_string("Failed to log in (username or password incorrect)")
    if message.startswith("quit"):
        socket.send_string("Quitting...")
        break