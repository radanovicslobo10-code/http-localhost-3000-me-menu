#!/usr/bin/env python3
"""Generate one demo website per business in ../sites/<slug>/index.html.
Edit BUSINESSES below and re-run: python3 tools/build_sites.py
Only facts from public directory listings are used; anything unknown is left
generic (no invented prices, reviews or awards)."""
import html, json, pathlib, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
DAYS = ["Ponedeljak", "Utorak", "Sreda", "Četvrtak", "Petak", "Subota", "Nedelja"]

BUSINESSES = [
    {
        "slug": "caffe-restoran-ole",
        "name": "Caffe restoran Ole",
        "kind": "Kafe & restoran",
        "tagline": "Vaše mesto za jutarnju kafu, ručak i druženje u Borči.",
        "address": "Kikindska 9, 11211 Borča",
        "phones": ["065/446-4444"],
        "hours": None,
        "theme": {"bg": "#fbf7f2", "ink": "#2b1d14", "accent": "#b5562b", "soft": "#f1e4d6",
                  "font_head": "Playfair Display", "font_body": "Inter"},
        "services_title": "Iz naše ponude",
        "services": [
            ("Kafa i topli napici", "Espresso, kapućino i domaći čajevi, spremljeni sa pažnjom."),
            ("Doručak", "Lagan početak dana uz sveže pecivo i jaja po želji."),
            ("Ručak i glavna jela", "Domaća kuhinja i dnevni specijaliteti."),
            ("Piće i druženje", "Osvežavajući napici za opušteno veče sa društvom."),
        ],
        "about": "Caffe restoran Ole je mesto u srcu Borče gde se komšije i prijatelji okupljaju uz dobru kafu i domaću hranu. Svratite na brzu kafu ili ostanite na ručku – uvek ste dobrodošli.",
        "cta": "Rezervišite sto",
    },
    {
        "slug": "caffe-republic",
        "name": "Caffe Republic",
        "kind": "Kafe bar",
        "tagline": "Kafa, muzika i dobro društvo na Voždovcu.",
        "address": "Vojvode Stepe 192, 11042 Beograd (Voždovac)",
        "phones": [],
        "hours": None,
        "theme": {"bg": "#0f1115", "ink": "#f3f1ec", "accent": "#e3b04b", "soft": "#1b1f27",
                  "font_head": "Bebas Neue", "font_body": "Inter", "dark": True},
        "services_title": "Šta vas čeka",
        "services": [
            ("Specijalna kafa", "Pažljivo birana zrna i barista koji zna svoj posao."),
            ("Kokteli i pića", "Klasici i sezonski kokteli za večernje izlaske."),
            ("Muzika i atmosfera", "Opuštena atmosfera i dobra muzika svakog dana."),
            ("Proslave", "Rođendani i okupljanja – javite nam se za dogovor."),
        ],
        "about": "Caffe Republic je kafe bar na Vojvode Stepe, idealan za jutarnju kafu na putu do posla ili veče sa prijateljima. Mesto koje Voždovac zove svojim.",
        "cta": "Pronađite nas",
    },
    {
        "slug": "frizerski-salon-trifunel",
        "name": "Frizerski salon Trifunel",
        "kind": "Frizerski salon",
        "tagline": "Frizure koje traju – u srcu Starog grada.",
        "address": "Kralja Petra 75, 11158 Beograd (Stari Grad)",
        "phones": ["011/262-4920", "064/187-0427"],
        "hours": ["09:00 – 19:00"] * 5 + ["09:00 – 15:00", "Zatvoreno"],
        "theme": {"bg": "#faf8f6", "ink": "#1f1a1c", "accent": "#a8566f", "soft": "#f2e7ea",
                  "font_head": "Cormorant Garamond", "font_body": "Inter"},
        "services_title": "Usluge",
        "services": [
            ("Šišanje i feniranje", "Ženska, muška i dečija šišanja prilagođena vašem stilu."),
            ("Farbanje i pramenovi", "Od prirodnih tonova do hrabrih promena boje."),
            ("Svečane frizure", "Za venčanja, mature i posebne prilike."),
            ("Nega kose", "Tretmani koji kosi vraćaju sjaj i snagu."),
        ],
        "about": "Salon Trifunel u Ulici kralja Petra dočekuje vas u prijatnom ambijentu, sa timom koji sluša šta želite. Zakažite termin telefonom i prepustite se stručnim rukama.",
        "cta": "Zakažite termin",
    },
    {
        "slug": "vodoinstalater-dr-profi",
        "name": "Vodoinstalater Dr Profi",
        "kind": "Vodoinstalaterske usluge",
        "tagline": "Brza i pouzdana vodoinstalaterska pomoć širom Beograda.",
        "address": "Mokroluška 22, 11050 Beograd (Voždovac)",
        "phones": ["065/8833-707", "011/411-3351"],
        "hours": None,
        "theme": {"bg": "#f5f8fb", "ink": "#0f2233", "accent": "#0a6fc2", "soft": "#e3eef8",
                  "font_head": "Manrope", "font_body": "Inter"},
        "services_title": "Čime se bavimo",
        "services": [
            ("Hitne intervencije", "Curenje, pucanje cevi, poplava – pozovite odmah."),
            ("Odgušenje odvoda", "Kuhinja, kupatilo i kanalizacija."),
            ("Kupatila i sanitarije", "Ugradnja i zamena WC šolja, lavaboa, tuš kabina i baterija."),
            ("Bojleri", "Montaža, servis i zamena bojlera."),
        ],
        "about": "Dr Profi pruža vodoinstalaterske usluge za stanove, kuće i lokale. Pre početka rada dobijate jasnu informaciju o ceni, a za hitne slučajeve dovoljan je jedan poziv.",
        "cta": "Pozovite odmah",
    },
    {
        "slug": "stomatoloska-ordinacija-dr-radlovacki",
        "name": "Stomatološka ordinacija Dr Radlovački",
        "kind": "Specijalistička stomatološka ordinacija",
        "tagline": "Stomatološka protetika i estetika uz digitalnu preciznost.",
        "address": "Kralja Milutina 51, 11000 Beograd (Savski Venac)",
        "phones": ["011/3612-415", "069/3612-415"],
        "hours": ["11:00 – 19:00"] * 5 + ["Zatvoreno", "Zatvoreno"],
        "theme": {"bg": "#f6fbfa", "ink": "#12302c", "accent": "#178f80", "soft": "#dff1ee",
                  "font_head": "DM Serif Display", "font_body": "Inter"},
        "services_title": "Naše usluge",
        "services": [
            ("Stomatološka protetika", "Krunice izrađene uz 3Shape intraoralni skener i 3D štampu."),
            ("Estetska stomatologija", "Kompozitne fasete za prirodan i lep osmeh."),
            ("Providne folije", "Diskretno ispravljanje zuba bez klasične proteze."),
            ("Implantologija", "Kompjuterski vođena ugradnja implanata."),
        ],
        "about": "Specijalistička ordinacija za stomatološku protetiku sa 25 godina iskustva. Kombinujemo dugogodišnju praksu sa savremenim digitalnim tehnologijama. Prvi pregled i konsultacije su besplatni.",
        "cta": "Zakažite besplatne konsultacije",
    },
]

def tel(p):  # 011/262-4920 -> +381112624920
    d = "".join(c for c in p if c.isdigit())
    return "+381" + d[1:] if d.startswith("0") else d

def render(b):
    t = b["theme"]; e = html.escape
    dark = t.get("dark", False)
    fonts = urllib.parse.quote(t["font_head"]) + ":wght@400;600;700&family=" + urllib.parse.quote(t["font_body"]) + ":wght@400;500;600"
    maps_q = urllib.parse.quote(b["name"] + ", " + b["address"])
    primary = b["phones"][0] if b["phones"] else None
    cta_href = f"tel:{tel(primary)}" if primary else f"https://www.google.com/maps/search/?api=1&query={maps_q}"
    services = "\n".join(
        f'<article class="card"><span class="num">{i+1:02d}</span><h3>{e(s)}</h3><p>{e(d)}</p></article>'
        for i, (s, d) in enumerate(b["services"]))
    if b["hours"]:
        hours = "".join(f"<tr><th>{d}</th><td>{e(h)}</td></tr>" for d, h in zip(DAYS, b["hours"]))
        hours_block = f'<table class="hours">{hours}</table>'
    else:
        hours_block = '<p class="muted">Radno vreme – pozovite nas za informacije.</p>'
    phones = "".join(f'<a class="phone" href="tel:{tel(p)}">{e(p)}</a>' for p in b["phones"]) or '<p class="muted">Telefon uskoro</p>'
    ld = {"@context": "https://schema.org", "@type": "LocalBusiness", "name": b["name"],
          "address": b["address"], **({"telephone": tel(primary)} if primary else {})}
    return f"""<!doctype html>
<html lang="sr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(b['name'])} | {e(b['kind'])}</title>
<meta name="description" content="{e(b['tagline'])} {e(b['address'])}.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family={fonts}&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
:root{{--bg:{t['bg']};--ink:{t['ink']};--accent:{t['accent']};--soft:{t['soft']};--fh:'{t['font_head']}',Georgia,serif;--fb:'{t['font_body']}',system-ui,sans-serif;--on-accent:{'#111' if dark else '#fff'}}}
*{{box-sizing:border-box;margin:0;padding:0}}
html{{scroll-behavior:smooth}}
body{{background:var(--bg);color:var(--ink);font-family:var(--fb);line-height:1.6;-webkit-font-smoothing:antialiased}}
a{{color:inherit}}
.wrap{{max-width:1120px;margin:0 auto;padding:0 20px}}
header{{position:sticky;top:0;z-index:10;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid color-mix(in srgb,var(--ink) 10%,transparent)}}
nav{{display:flex;align-items:center;justify-content:space-between;height:68px;gap:16px}}
.logo{{font-family:var(--fh);font-size:1.35rem;font-weight:700;text-decoration:none;letter-spacing:.01em}}
.links{{display:flex;gap:28px;font-size:.95rem}}
.links a{{text-decoration:none;opacity:.75}}.links a:hover{{opacity:1}}
.btn{{display:inline-block;background:var(--accent);color:var(--on-accent);text-decoration:none;padding:14px 26px;border-radius:999px;font-weight:600;transition:transform .15s,box-shadow .15s}}
.btn:hover{{transform:translateY(-2px);box-shadow:0 10px 24px -10px var(--accent)}}
.btn.sm{{padding:10px 18px;font-size:.9rem}}
.btn.ghost{{background:transparent;color:var(--ink);border:1.5px solid color-mix(in srgb,var(--ink) 25%,transparent)}}
.hero{{padding:110px 0 90px;background:radial-gradient(1200px 500px at 85% -10%,var(--soft),transparent 60%)}}
.eyebrow{{text-transform:uppercase;letter-spacing:.16em;font-size:.78rem;font-weight:600;color:var(--accent)}}
h1{{font-family:var(--fh);font-size:clamp(2.6rem,6vw,4.6rem);line-height:1.05;margin:14px 0 20px;max-width:16ch}}
.lead{{font-size:1.2rem;max-width:46ch;opacity:.8;margin-bottom:34px}}
.actions{{display:flex;gap:12px;flex-wrap:wrap}}
.facts{{display:flex;gap:40px;flex-wrap:wrap;margin-top:60px;padding-top:28px;border-top:1px solid color-mix(in srgb,var(--ink) 10%,transparent);font-size:.95rem}}
.facts b{{display:block;font-size:.75rem;text-transform:uppercase;letter-spacing:.12em;opacity:.55;font-weight:600;margin-bottom:4px}}
section{{padding:90px 0}}
h2{{font-family:var(--fh);font-size:clamp(2rem,4vw,2.8rem);line-height:1.1;margin:10px 0 40px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:20px}}
.card{{background:{'var(--soft)' if dark else '#fff'};border:1px solid color-mix(in srgb,var(--ink) 8%,transparent);border-radius:18px;padding:30px;transition:transform .2s}}
.card:hover{{transform:translateY(-4px)}}
.num{{font-family:var(--fh);color:var(--accent);font-size:1.1rem;font-weight:700}}
.card h3{{font-size:1.15rem;margin:14px 0 8px}}
.card p{{opacity:.72;font-size:.96rem}}
.about{{background:var(--soft)}}
.split{{display:grid;grid-template-columns:1fr 1fr;gap:60px;align-items:center}}
.about p{{font-size:1.12rem;opacity:.85}}
.badge{{aspect-ratio:4/3;border-radius:24px;background:linear-gradient(135deg,var(--accent),color-mix(in srgb,var(--accent) 40%,var(--ink)));display:grid;place-items:center;color:#fff;font-family:var(--fh);font-size:clamp(2rem,4vw,3rem);text-align:center;padding:30px}}
.hours{{width:100%;border-collapse:collapse}}
.hours th,.hours td{{text-align:left;padding:12px 0;border-bottom:1px solid color-mix(in srgb,var(--ink) 10%,transparent);font-weight:500}}
.hours td{{text-align:right;opacity:.8}}
.muted{{opacity:.65}}
.phone{{display:block;font-size:1.5rem;font-weight:600;text-decoration:none;margin-bottom:6px}}
.phone:hover{{color:var(--accent)}}
.map{{width:100%;height:340px;border:0;border-radius:18px;margin-top:40px;{'filter:invert(.9) hue-rotate(180deg);' if dark else ''}}}
footer{{padding:36px 0;font-size:.85rem;opacity:.6;border-top:1px solid color-mix(in srgb,var(--ink) 10%,transparent)}}
footer .wrap{{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}}
.callbar{{display:none}}
@media (max-width:760px){{
 .links{{display:none}} .split{{grid-template-columns:1fr;gap:32px}}
 .hero{{padding:70px 0 60px}} section{{padding:64px 0}}
 .callbar{{display:flex;position:fixed;left:16px;right:16px;bottom:16px;z-index:20;justify-content:center}}
 .callbar .btn{{width:100%;text-align:center}} footer{{padding-bottom:96px}}
}}
</style>
</head>
<body>
<header><div class="wrap"><nav>
 <a class="logo" href="#">{e(b['name'])}</a>
 <div class="links"><a href="#usluge">{e(b['services_title'])}</a><a href="#o-nama">O nama</a><a href="#kontakt">Kontakt</a></div>
 <a class="btn sm" href="{cta_href}">{e(b['cta'])}</a>
</nav></div></header>

<main>
<section class="hero"><div class="wrap">
 <span class="eyebrow">{e(b['kind'])} · Beograd</span>
 <h1>{e(b['name'])}</h1>
 <p class="lead">{e(b['tagline'])}</p>
 <div class="actions">
  <a class="btn" href="{cta_href}">{e(b['cta'])}</a>
  <a class="btn ghost" href="https://www.google.com/maps/search/?api=1&query={maps_q}" target="_blank" rel="noopener">Kako do nas</a>
 </div>
 <div class="facts">
  <div><b>Adresa</b>{e(b['address'])}</div>
  {f"<div><b>Telefon</b>{e(primary)}</div>" if primary else ""}
 </div>
</div></section>

<section id="usluge"><div class="wrap">
 <span class="eyebrow">{e(b['services_title'])}</span>
 <h2>Šta vam nudimo</h2>
 <div class="grid">{services}</div>
</div></section>

<section id="o-nama" class="about"><div class="wrap split">
 <div><span class="eyebrow">O nama</span><h2>Dobrodošli</h2><p>{e(b['about'])}</p></div>
 <div class="badge">{e(b['name'])}</div>
</div></section>

<section id="kontakt"><div class="wrap">
 <span class="eyebrow">Kontakt</span>
 <h2>Posetite nas</h2>
 <div class="split" style="align-items:start">
  <div><p style="font-size:1.1rem;margin-bottom:24px">{e(b['address'])}</p>{phones}</div>
  <div><h3 style="margin-bottom:12px">Radno vreme</h3>{hours_block}</div>
 </div>
 <iframe class="map" loading="lazy" title="Mapa" src="https://maps.google.com/maps?q={maps_q}&output=embed"></iframe>
</div></section>
</main>

<footer><div class="wrap"><span>© 2026 {e(b['name'])}</span><span>{e(b['address'])}</span></div></footer>
<div class="callbar"><a class="btn" href="{cta_href}">{e(b['cta'])}</a></div>
</body>
</html>
"""

if __name__ == "__main__":
    links = []
    for b in BUSINESSES:
        out = ROOT / "sites" / b["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render(b), encoding="utf-8")
        links.append(f'<li><a href="sites/{b["slug"]}/">{html.escape(b["name"])}</a> – {html.escape(b["kind"])}</li>')
        print("wrote", out.relative_to(ROOT))
    (ROOT / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Demo sajtovi</title><style>body{font:16px/1.6 system-ui;max-width:640px;margin:60px auto;padding:0 20px}</style>'
        '<h1>Demo sajtovi</h1><ul>' + "".join(links) + "</ul>", encoding="utf-8")
