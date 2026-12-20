import configparser
import imaplib, email
import time
import re
from email import policy
from pathlib import Path

BASE_DIR = Path(__file__).parent
SUCCESS_LOG = BASE_DIR / "success_request.log"
ERROR_LOG = BASE_DIR / "error_request.log"

TICKET_RE = re.compile(r"\[Ticket #(\d+)\] Mailer")

def parse_ticket_id(subject):
    m = TICKET_RE.fullmatch(subject.strip())
    return m.group(1) if m else None    #возвращает цифры или None

def write_log(filename, line):
    with open(filename, "a", encoding="utf-8") as f:
        f.write(line + "\n")

cfg = configparser.ConfigParser()
cfg.read("config.ini")
email_cfg = cfg["EMAIL"]

login = email_cfg["EMAIL_LOGIN"]
password = email_cfg["EMAIL_PASSWORD"]
imap_host, imap_port = email_cfg["IMAP_HOST"], int(email_cfg["IMAP_PORT"])
interval = int(email_cfg["PERIOD_CHECK"])

while True:
    try:
        with imaplib.IMAP4_SSL(imap_host, imap_port) as m:
            m.login(login, password)
            m.select("INBOX")
            status, data = m.search(None, "UNSEEN")
            for num in data[0].split():
                status, msg_data = m.fetch(num, "(RFC822)")
                msg = email.message_from_bytes(msg_data[0][1], policy=policy.default)

                subject = msg["Subject"] or ""
                body_part = msg.get_body(preferencelist=("plain",))
                text = body_part.get_content() if body_part else ""
                text = " ".join(text.split())  # в одну строку

                ticket_id = parse_ticket_id(subject)  # номер или None

                if ticket_id:
                    write_log(SUCCESS_LOG, f"{ticket_id} | {text}")
                else:
                    write_log(ERROR_LOG, text)

    except (imaplib.IMAP4.error, OSError) as e:
        print("ошибка проверки почты:", repr(e))

    time.sleep(interval)

