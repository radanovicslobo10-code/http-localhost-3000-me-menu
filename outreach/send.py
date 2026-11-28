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

HOOKS = {
 "caffe-restoran-ole": "Kad neko iz Borče poželi dobru kafu ili ručak, prvo uzme telefon i pretraži. Koliko sam mogao da pronađem, Caffe restoran Ole se na internetu pojavljuje samo u adresaru, bez ponude i bez načina da vas gost brzo rezerviše.",
 "caffe-republic": "Kad neko sa Voždovca traži mesto za kafu ili večernji izlazak, odluku često donese prvih nekoliko sekundi na telefonu. Koliko sam mogao da pronađem, Caffe Republic nema svoju stranicu na kojoj bi gost video atmosferu, ponudu i kako do vas.",
 "frizerski-salon-trifunel": "Klijenti danas biraju frizera tako što prvo pogledaju kako izgleda salon na internetu. Koliko sam mogao da pronađem, salon Trifunel u Ulici kralja Petra nema svoj sajt, pa se nove mušterije oslanjaju samo na broj telefona iz adresara.",
 "vodoinstalater-dr-profi": "Kad pukne cev ili curi bojler, ljudi pretražuju telefonom i zovu prvog koga nađu, a taj poziv ide onom ko izgleda pouzdano i ko se lako pronađe. Koliko sam mogao da pronađem, Dr Profi nema svoj sajt, pa se na tom prvom pozivu oslanja samo na adresar.",
 "stomatoloska-ordinacija-dr-radlovacki": "Vaša ordinacija ima ono što pacijenti aktivno traže: digitalni skener, 3D štampu, providne folije, kompjuterski vođenu implantologiju i besplatne konsultacije. Taj kvalitet treba da se vidi odmah, na telefonu, u prvih nekoliko sekundi.",
 "auto-servis-babic": "Kad se upali lampica ili auto počne da zvecka, vlasnik prvo pretraži auto servis u svom kraju. Koliko sam mogao da pronađem, Auto servis Babić u Trepčanskoj ulici nema svoj sajt, pa vas novi klijenti iz Rakovice teško nalaze.",
 "fizioterapeutska-ambulanta-vasic": "Ko ima bol u leđima ili vratu, retko zove nasumice: prvo pročita ko je lekar, šta radi i kako izgleda ordinacija. Koliko sam mogao da pronađem, ambulanta Vasić na Novom Beogradu nema svoj sajt, pa pacijent o vama zna samo ono što piše u adresaru.",
 "hani-therapy": "Pacijentima je važno da pre prvog termina vide kome se poveravaju. Koliko sam mogao da pronađem, Hani Therapy na Čukarici nema svoj sajt, a to je mesto gde novi pacijent stvara prvi utisak o vašoj ordinaciji.",
 "veterinarska-ambulanta-blok-vet": "Vlasnik ljubimca koji se razboli ne čeka: traži ambulantu koja radi baš sada. Vi radite svaki dan, čak i nedeljom uveče, a koliko sam mogao da pronađem, Blok Vet nema sajt na kome bi to pisalo, pa vas ti ljudi možda nikad ne nađu.",
 "beauty-centar-ricco": "Klijentkinje biraju salon po utisku, a utisak se stvara na telefonu, pre prvog poziva. Koliko sam mogao da pronađem, Beauty centar Ricco na Đermu nema svoj sajt, a radite do 21 h radnim danima, što je ogromna prednost koju niko ne vidi.",
}


HOOKS.update({
 "hair-studio-marko": "Većina klijenata bira frizera tako što prvo pogleda kako salon izgleda na internetu. Koliko sam mogao da pronađem, Hair Studio Marko nema svoj sajt, a vi radite od 7:30, što je velika prednost za one koji se sređuju pre posla, ali to niko ne može da vidi.",
 "beauty-studio-spago": "Ponuda Beauty Studija Spago je veoma široka: od nege lica i masaža do noktiju, obrva i trepavica. Koliko sam mogao da pronađem, na internetu se ta ponuda nigde ne vidi na jednom mestu, pa novi klijenti ne znaju sve što im možete pružiti.",
 "caffe-chicago": "Zastakljena bašta, sveže ceđeni sokovi i vino, uz rad svaki dan do ponoći: Caffe Chicago ima mnogo toga što gosti rado traže. Koliko sam mogao da pronađem, na internetu se to ne vidi nigde na jednom mestu, pa vas novi gosti sa Banovog brda teško pronalaze.",
 "vodoinstalater-cile": "Kad pukne cev ili se zapuši kanalizacija, ljudi odmah pretražuju telefonom i zovu prvog koga nađu. Koliko sam mogao da pronađem, Vodoinstalater Cile nema svoj sajt, pa vas komšije iz Obrenovca koje traže pomoć možda ne nađu.",
 "auto-gume-gumex": "Ko menja gume, uporedi nekoliko vulkanizera pre nego što pozove. Gumex ima snažnu ponudu: nove, polovne i protektirane gume poznatih marki, besplatnu montažu uz kupovinu i skladištenje, a koliko sam mogao da pronađem, nema svoj sajt na kome bi sve to pisalo.",
 "ada-vet": "Kad ljubimac ima problem, vlasnik traži ambulantu koja radi i koja nudi baš to što mu treba. Ada Vet radi hitne intervencije, stomatologiju, hirurgiju i kućne posete, a koliko sam mogao da pronađem, nema svoj sajt na kome bi to pisalo.",
})

def load_config():
    p = HERE / "config.json"
    return json.loads((p if p.exists() else HERE / "config.example.json").read_text(encoding="utf-8"))

def render(row, cfg):
    tpl = (HERE / "emails" / "template.txt").read_text(encoding="utf-8")
    site_line = ("već ima sajt, ali bi mogao da bude moderniji i bolji na mobilnom"
                 if row["slug"] in HAS_SITE else "još uvek nema svoj sajt")
    text = tpl.format(business=row["business"], demo_url=row["demo_url"], site_line=site_line,
                      domain=row["domain"], hook=HOOKS[row["slug"]], **cfg)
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
