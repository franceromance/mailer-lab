import socket
import json
HOST, PORT = "127.0.0.1", 5000

def send_request(user_email, text):
    with socket.create_connection((HOST, PORT), timeout=15) as sock:
        request = json.dumps({"email": user_email, "text": text}) + "\n"
        sock.sendall(request.encode("utf-8"))
        return sock.makefile("r", encoding="utf-8").readline().strip()

while True:
    user_email = input("введите email: ").strip()
    text = input("введите сообщение: ").strip()

    try:
        response = send_request(user_email, text)
    except OSError as e:
        print("не удалось связаться с сервером: ", e)
        continue

    if response == "OK":
        print("сообщение отправилось")
        break

    print(response)
    print("Введите данные заново\n")