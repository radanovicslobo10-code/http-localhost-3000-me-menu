#!/usr/bin/env python3
"""Render and (optionally) send the offer emails.

  python3 send.py             # DRY RUN: writes emails/<slug>.txt, sends nothing
  python3 send.py --send      # sends to rows that have an email and status "new"

Setup for --send:
  1. cp config.example.json config.json and fill in your details and prices.
  2. Gmail: turn on 2-step verification and create an App Password
     (Google Account > Security > App passwords).
  3. export SMTP_PASSWORD='your-app-password'   (never commit it)
  4. Put each business's email in leads.csv (column "email").
"""
import csv, datetime, json, os, pathlib, smtplib, sys, time
from email.message import EmailMessage

HERE = pathlib.Path(__file__).resolve().parent
LEADS = HERE / "leads.csv"
HAS_SITE = {"stomatoloska-ordinacija-dr-radlovacki"}

def load_config():
    p = HERE / "config.json"
    return json.loads((p if p.exists() else HERE / "config.example.json").read_text(encoding="utf-8"))

def render(row, cfg):
    tpl = (HERE / "emails" / "template.txt").read_text(encoding="utf-8")
    site_line = ("već ima sajt, ali bi mogao da bude moderniji i bolji na mobilnom"
                 if row["slug"] in HAS_SITE else "još uvek nema svoj sajt")
    text = tpl.format(business=row["business"], demo_url=row["demo_url"], site_line=site_line,
                      domain=row["domain"], **cfg)
    subject, body = text.split("\n", 1)
    return subject.removeprefix("Subject: ").strip(), body.lstrip("\n")

def main():
    send = "--send" in sys.argv
    cfg = load_config()
    rows = list(csv.DictReader(LEADS.open(encoding="utf-8")))
    todo = []
    for r in rows:
        subject, body = render(r, cfg)
        (HERE / "emails" / f"{r['slug']}.txt").write_text(f"To: {r['email'] or '(missing)'}\nSubject: {subject}\n\n{body}", encoding="utf-8")
        if r["email"].strip() and r["status"] == "new":
            todo.append((r, subject, body))
    print(f"Rendered {len(rows)} drafts to emails/. Ready to send: {len(todo)} (rows with email and status=new).")
    if not send:
        print("Dry run: nothing sent. Review the drafts, then run with --send.")
        return
    if "--send" in sys.argv and "--ignore-deadline" not in sys.argv and datetime.date.today() > datetime.date(2026, 11, 28):
        print("WARNING: the email says the offer is valid until", cfg["deadline"], "- update 'deadline' in config.json if that has passed or is too close.")
    if "Vaše Ime" in cfg["sender_name"] or "XX" in cfg["price_setup"]:
        sys.exit("Fill in config.json (name, phone and prices) before sending.")
    pw = os.environ.get("SMTP_PASSWORD") or sys.exit("Set the SMTP_PASSWORD environment variable.")
    for r, s, _ in todo:
        print(f"  -> {r['business']} <{r['email']}>  [{s}]")
    if input(f"Send {len(todo)} emails? Type 'yes': ").strip() != "yes":
        sys.exit("Aborted.")
    with smtplib.SMTP(cfg["smtp_host"], cfg["smtp_port"]) as smtp:
        smtp.starttls(); smtp.login(cfg["sender_email"], pw)
        for r, subject, body in todo:
            m = EmailMessage()
            m["From"] = f'{cfg["sender_name"]} <{cfg["sender_email"]}>'
            m["To"] = r["email"].strip(); m["Subject"] = subject
            m.set_content(body)
            smtp.send_message(m)
            r["status"] = "sent " + datetime.date.today().isoformat()
            print("sent:", r["business"])
            time.sleep(20)  # slow down so it doesn't look like bulk spam
    with LEADS.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)

if __name__ == "__main__":
    main()
