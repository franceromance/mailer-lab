import configparser
import json
import random
import re
import smtplib
import socket
from email.message import EmailMessage

HOST, PORT = "127.0.0.1", 5000
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

def make_ticket_id():
    return random.randint(10000, 99999)

def build_message(user_email, text, ticket_id):
    msg = EmailMessage()
    msg["From"] = admin_email
    msg["To"] = f"{user_email}, {admin_email}"
    msg["Subject"] = f"[Ticket #{ticket_id}] Mailer"
    msg.set_content(text)
    return msg

def send_message(msg):
    with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=15) as s:
        s.login(admin_email, password)
        s.send_message(msg)

def process(line):
    #проверка формата запроса
    try:
        data = json.loads(line)
        user_email, text = data["email"], data["text"]
    except (json.JSONDecodeError, KeyError, TypeError):
        return "ERROR: неверный формат запроса"

    #превращение текста в объект
    if not EMAIL_RE.fullmatch(user_email):  #возвращает объект совпадения, если совпадения нет то None == False
        return "ERROR: неверный формат email"
    if not text.strip():
        return "ERROR: пустое содержание"


    ticket_id = make_ticket_id()
    msg = build_message(user_email, text, ticket_id)
    try:
        send_message(msg)
    except (smtplib.SMTPException, OSError):
        return "ERROR: не удалось отправить письмо"

    return "OK"

#чтение config.ini
cfg = configparser.ConfigParser()
cfg.read("config.ini")
email_cfg = cfg["EMAIL"]

admin_email = email_cfg["EMAIL_LOGIN"]
password = email_cfg["EMAIL_PASSWORD"]
smtp_host = email_cfg["SMTP_HOST"]
smtp_port = int(email_cfg["SMTP_PORT"])


#принимаем и читаем сообщение
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen()

    while True:
        conn, addr = s.accept()
        with conn:
            line = conn.makefile("r", encoding="utf-8").readline()  #прочитать запрос пользователя
            answer = process(line)  #обработать и получить OK или ERROR
            conn.sendall((answer + "\n").encode("utf-8"))



