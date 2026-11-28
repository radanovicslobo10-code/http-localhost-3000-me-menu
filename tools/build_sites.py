#!/usr/bin/env python3
"""Generate one demo website per business: sites/<slug>/index.html.
Data lives in tools/businesses.py.  Run:  python3 tools/build_sites.py"""
import html, json, pathlib, sys, urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from businesses import BUSINESSES

ROOT = pathlib.Path(__file__).resolve().parent.parent
DAYS = ["Ponedeljak", "Utorak", "Sreda", "Četvrtak", "Petak", "Subota", "Nedelja"]
E = html.escape

# 24x24 stroke icons
ICONS = {
 "coffee": '<path d="M17 8h1a4 4 0 0 1 0 8h-1"/><path d="M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4Z"/><path d="M6 2v2M10 2v2M14 2v2"/>',
 "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
 "utensils": '<path d="M3 2v7a2 2 0 0 0 2 2h4a2 2 0 0 0 2-2V2M7 2v20M21 15V2a5 5 0 0 0-5 5v6a2 2 0 0 0 2 2h3v7"/>',
 "glass": '<path d="M8 22h8M12 11v11M19 3l-7 8-7-8Z"/>',
 "music": '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
 "star": '<path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1Z"/>',
 "scissors": '<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M20 4 8.1 15.9M14.5 14.5 20 20M8.1 8.1 12 12"/>',
 "drop": '<path d="M12 2.7 17.7 8.4a8 8 0 1 1-11.4 0Z"/>',
 "heart": '<path d="M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4 3 5.5l7 7Z"/>',
 "alert": '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/><path d="M12 9v4M12 17h.01"/>',
 "home": '<path d="M3 10.5 12 3l9 7.5V20a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z"/><path d="M9 22V12h6v10"/>',
 "wrench": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-7.9 7.9l-6.9 6.9a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-7.9Z"/>',
 "tooth": '<path d="M12 5.5C10.5 4 9 3 7 3 4 3 3 5.5 3 8c0 3 1.5 5 2 8 .4 2.5 1 5 2.5 5S9.5 18 10 16c.4-1.5 1-2 2-2s1.6.5 2 2c.5 2 1 5 2.5 5s2.1-2.5 2.5-5c.5-3 2-5 2-8 0-2.5-1-5-4-5-2 0-3.5 1-5 2.5Z"/>',
 "sparkle": '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9Z"/><path d="M19 15v4M17 17h4M5 3v3M3.5 4.5h3"/>',
 "smile": '<circle cx="12" cy="12" r="10"/><path d="M8 14s1.5 2 4 2 4-2 4-2M9 9h.01M15 9h.01"/>',
 "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
 "car": '<path d="M5 17H3v-5l2-5h14l2 5v5h-2"/><circle cx="7.5" cy="17" r="2"/><circle cx="16.5" cy="17" r="2"/><path d="M9.5 17h5M3 12h18"/>',
 "gauge": '<path d="m12 14 4-4"/><path d="M3.3 19a10 10 0 1 1 17.4 0Z"/>',
 "disc": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="3"/>',
 "check": '<circle cx="12" cy="12" r="10"/><path d="m8 12 3 3 5-6"/>',
 "spine": '<path d="M12 2v20"/><rect x="8" y="3" width="8" height="4" rx="2"/><rect x="8" y="10" width="8" height="4" rx="2"/><rect x="8" y="17" width="8" height="4" rx="2"/>',
 "activity": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
 "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
 "hand": '<path d="M18 11V6a2 2 0 0 0-4 0v5M14 10V4a2 2 0 0 0-4 0v6M10 10.5V6a2 2 0 0 0-4 0v8"/><path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.9-6-2.4l-3.6-3.6a2 2 0 0 1 2.8-2.8L7 15"/>',
 "paw": '<circle cx="11" cy="4" r="2"/><circle cx="18" cy="8" r="2"/><circle cx="20" cy="16" r="2"/><path d="M9 10a5 5 0 0 1 5 5v3.5a3.5 3.5 0 0 1-6.8 1.2 3.6 3.6 0 0 0-2.3-2.3A3.5 3.5 0 0 1 6 11a5 5 0 0 1 3-1Z"/>',
 "stethoscope": '<path d="M4.8 2H4a1 1 0 0 0-1 1v5a6 6 0 0 0 12 0V3a1 1 0 0 0-1-1h-.8"/><path d="M9 14v1a6 6 0 0 0 12 0v-3"/><circle cx="21" cy="10" r="2"/>',
 "syringe": '<path d="m18 2 4 4M17 7l3-3M19 9 8.7 19.3a2.4 2.4 0 0 1-3.4 0l-.6-.6a2.4 2.4 0 0 1 0-3.4L15 5M9 11l4 4M5 19l-3 3M14 4l6 6"/>',
 "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
 "leaf": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.5 19 2c1 2 2 4.2 2 8 0 5.5-4.8 10-10 10Z"/><path d="M2 21c0-3 1.9-5.4 5.2-6"/>',
 "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2Z"/>',
 "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
 "chat": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2Z"/>',
 "chev": '<path d="m6 9 6 6 6-6"/>',
}

def icon(name, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'

def intl(p):
    d = "".join(c for c in p if c.isdigit())
    return "+381" + d[1:] if d.startswith("0") else "+" + d

CSS = r"""
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{background:var(--bg);color:var(--ink);font-family:var(--fb);line-height:1.6;-webkit-font-smoothing:antialiased;overflow-x:hidden}
a{color:inherit}
.wrap{max-width:1160px;margin:0 auto;padding:0 20px}
.ic{width:22px;height:22px;flex:none}
header{position:sticky;top:0;z-index:30;background:color-mix(in srgb,var(--bg) 85%,transparent);backdrop-filter:saturate(1.4) blur(12px);border-bottom:1px solid var(--line)}
nav{display:flex;align-items:center;justify-content:space-between;height:70px;gap:16px}
.logo{display:flex;align-items:center;gap:10px;font-family:var(--fh);font-size:1.25rem;font-weight:700;text-decoration:none;min-width:0}
.logo span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.logo .mark{display:grid;place-items:center;width:38px;height:38px;border-radius:12px;background:var(--accent);color:var(--on-accent);flex:none}
.logo .mark .ic{width:20px;height:20px}
.links{display:flex;gap:28px;font-size:.95rem}
.links a{text-decoration:none;opacity:.72;transition:opacity .2s}.links a:hover{opacity:1}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;background:var(--accent);color:var(--on-accent);text-decoration:none;padding:14px 24px;border-radius:999px;font-weight:600;font-size:1rem;border:0;cursor:pointer;font-family:inherit;transition:transform .15s,box-shadow .2s;white-space:nowrap}
.btn:hover{transform:translateY(-2px);box-shadow:0 12px 28px -12px var(--accent)}
.btn .ic{width:18px;height:18px}
.btn.sm{padding:10px 18px;font-size:.9rem}
.btn.ghost{background:transparent;color:var(--ink);box-shadow:inset 0 0 0 1.5px var(--line2)}
.btn.viber{background:#7360f2;color:#fff}
.hero{position:relative;padding:96px 0 84px;overflow:hidden}
.hero::before{content:"";position:absolute;inset:-30% -10% auto auto;width:780px;height:780px;background:radial-gradient(closest-side,var(--soft),transparent);z-index:-1}
.hero-grid{display:grid;grid-template-columns:1.25fr .85fr;gap:56px;align-items:center}
.eyebrow{display:inline-flex;align-items:center;gap:8px;text-transform:uppercase;letter-spacing:.16em;font-size:.76rem;font-weight:700;color:var(--accent)}
h1{font-family:var(--fh);font-size:clamp(2.5rem,5.6vw,4.4rem);line-height:1.04;margin:16px 0 20px;letter-spacing:-.01em}
.lead{font-size:1.18rem;max-width:44ch;opacity:.78;margin-bottom:32px}
.actions{display:flex;gap:12px;flex-wrap:wrap}
.info{background:var(--card);border:1px solid var(--line);border-radius:24px;padding:28px;box-shadow:0 30px 60px -30px rgba(0,0,0,.25);position:relative}
.info .big{position:absolute;right:-18px;top:-18px;width:64px;height:64px;border-radius:20px;display:grid;place-items:center;background:var(--accent);color:var(--on-accent);transform:rotate(8deg);box-shadow:0 14px 30px -12px var(--accent)}
.info .big .ic{width:30px;height:30px}
.status{display:inline-flex;align-items:center;gap:8px;font-weight:600;font-size:.9rem;padding:6px 12px;border-radius:999px;background:var(--soft)}
.status i{width:8px;height:8px;border-radius:50%;background:#9aa0a6}
.status.open i{background:#22a559;box-shadow:0 0 0 4px rgba(34,165,89,.18);animation:pulse 2s infinite}
.status.closed i{background:#d64545}
@keyframes pulse{50%{box-shadow:0 0 0 8px rgba(34,165,89,0)}}
.row{display:flex;gap:14px;align-items:flex-start;padding:16px 0;border-bottom:1px solid var(--line)}
.row:last-child{border:0;padding-bottom:0}
.row .ic{color:var(--accent);margin-top:2px}
.row small{display:block;font-size:.72rem;text-transform:uppercase;letter-spacing:.12em;opacity:.55;font-weight:700}
.row a{text-decoration:none;font-weight:600}
section{padding:96px 0}
.head{max-width:640px;margin-bottom:48px}
h2{font-family:var(--fh);font-size:clamp(2rem,4vw,2.9rem);line-height:1.08;margin-top:10px;letter-spacing:-.01em}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:20px}
.card{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:30px;transition:transform .25s,box-shadow .25s,border-color .25s}
.card:hover{transform:translateY(-6px);box-shadow:0 24px 44px -28px rgba(0,0,0,.35);border-color:color-mix(in srgb,var(--accent) 40%,transparent)}
.card .badge{display:grid;place-items:center;width:52px;height:52px;border-radius:16px;background:var(--soft);color:var(--accent);margin-bottom:20px}
.card .badge .ic{width:26px;height:26px}
.card h3{font-size:1.12rem;margin-bottom:8px}
.card p{opacity:.7;font-size:.96rem}
.about{background:var(--soft)}
.split{display:grid;grid-template-columns:1fr 1fr;gap:64px;align-items:center}
.about p{font-size:1.15rem;opacity:.85}
.stats{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.stat{background:var(--card);border-radius:20px;padding:26px;border:1px solid var(--line)}
.stat .ic{color:var(--accent);width:26px;height:26px;margin-bottom:12px}
.stat b{display:block;font-size:1.05rem}
.stat span{opacity:.65;font-size:.9rem}
.form{background:var(--card);border:1px solid var(--line);border-radius:24px;padding:32px;display:grid;gap:16px}
.form .two{display:grid;grid-template-columns:1fr 1fr;gap:16px}
label{display:grid;gap:6px;font-size:.85rem;font-weight:600}
input,select,textarea{font:inherit;font-weight:400;font-size:1rem;color:var(--ink);background:var(--bg);border:1.5px solid var(--line2);border-radius:12px;padding:12px 14px;width:100%;transition:border-color .2s,box-shadow .2s}
input:focus,select:focus,textarea:focus{outline:0;border-color:var(--accent);box-shadow:0 0 0 4px color-mix(in srgb,var(--accent) 18%,transparent)}
textarea{min-height:110px;resize:vertical}
.form .btns{display:flex;gap:10px;flex-wrap:wrap}
.note{font-size:.85rem;opacity:.6}
.toast{display:none;padding:12px 14px;border-radius:12px;background:var(--soft);font-size:.92rem}
.toast.show{display:block}
.hours{width:100%;border-collapse:collapse}
.hours th,.hours td{text-align:left;padding:11px 0;border-bottom:1px solid var(--line);font-weight:500}
.hours td{text-align:right;opacity:.8}
.hours tr.today th,.hours tr.today td{color:var(--accent);font-weight:700;opacity:1}
.muted{opacity:.65}
details{border-bottom:1px solid var(--line);padding:20px 0}
summary{cursor:pointer;list-style:none;display:flex;justify-content:space-between;align-items:center;gap:16px;font-weight:600;font-size:1.08rem}
summary::-webkit-details-marker{display:none}
summary .ic{transition:transform .25s;color:var(--accent)}
details[open] summary .ic{transform:rotate(180deg)}
details p{margin-top:10px;opacity:.75}
.map{width:100%;height:360px;border:0;border-radius:24px;margin-top:48px;display:block}
footer{padding:40px 0;font-size:.88rem;border-top:1px solid var(--line)}
footer .wrap{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap;opacity:.65}
.callbar{display:none}
.js .reveal{opacity:0;transform:translateY(24px);transition:opacity .7s ease,transform .7s ease}
.js .reveal.in{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){.js .reveal{opacity:1;transform:none;transition:none}.status.open i{animation:none}}
@media (max-width:900px){.hero-grid,.split{grid-template-columns:1fr;gap:40px}.info .big{right:12px}}
@media (max-width:760px){
 .links{display:none}.hero{padding:56px 0 60px}section{padding:64px 0}
 .form .two{grid-template-columns:1fr}.form{padding:22px}.stats{grid-template-columns:1fr}
 nav .btn{display:none}
 .callbar{display:flex;gap:10px;position:fixed;left:16px;right:16px;bottom:16px;z-index:40}
 .callbar .btn{flex:1;box-shadow:0 12px 30px -10px rgba(0,0,0,.45)}
 footer{padding-bottom:100px}
}
"""

JS = r"""
document.documentElement.classList.add('js');
const D=JSON.parse(document.getElementById('biz').textContent);
// open/closed status in Belgrade time
(function(){
  const el=document.getElementById('status'); if(!D.hours){el.style.display='none';return;}
  const parts=new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/Belgrade',weekday:'short',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(new Date());
  const g=t=>parts.find(p=>p.type===t).value;
  const day=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'].indexOf(g('weekday'));
  const now=+g('hour')*60+ +g('minute'); const m=s=>{const[a,b]=s.split(':');return a*60+ +b};
  const ranges=D.hours[day]||[]; let open=false,until='';
  for(const r of ranges){const[a,b]=r.split('-');if(now>=m(a)&&now<m(b)){open=true;until=b}}
  const row=document.querySelector('.hours tr[data-d="'+day+'"]'); if(row) row.classList.add('today');
  el.classList.add(open?'open':'closed');
  el.querySelector('span').textContent=open?('Otvoreno · do '+until):'Trenutno zatvoreno';
})();
// reveal on scroll
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.12});
document.querySelectorAll('.reveal').forEach(n=>io.observe(n));
// booking form -> SMS / Viber / call
const f=document.getElementById('book');
if(f){
  const d=f.querySelector('[name=date]'); if(d) d.min=new Date().toISOString().slice(0,10);
  function msg(){
    const v=n=>(f.querySelector('[name='+n+']')||{}).value||'';
    let t='Zdravo, '+D.formTitle.toLowerCase()+' – '+v('service')+'.';
    if(v('extra')) t+=' ('+v('extra')+')';
    if(v('date')) t+=' Željeni datum: '+v('date').split('-').reverse().join('.')+(v('time')?' u '+v('time'):'')+'.';
    if(v('message')) t+=' '+v('message');
    t+=' Ime: '+v('name')+', tel: '+v('phone');
    return t;
  }
  const toast=document.getElementById('toast');
  f.addEventListener('submit',e=>{
    e.preventDefault(); if(!f.reportValidity()) return;
    const via=e.submitter&&e.submitter.value||'sms'; const text=msg();
    if(navigator.clipboard) navigator.clipboard.writeText(text).catch(()=>{});
    if(via==='viber'){toast.textContent='Poruka je kopirana – otvaramo Viber, samo je nalepite i pošaljite.';toast.classList.add('show');location.href='viber://chat?number='+encodeURIComponent(D.mobile);}
    else if(via==='sms'){location.href='sms:'+D.mobile+'?body='+encodeURIComponent(text);toast.textContent='Otvaramo poruke na vašem telefonu…';toast.classList.add('show');}
    else {toast.textContent='Tekst je kopiran. Pozovite nas na '+D.phoneLabel+'.';toast.classList.add('show');location.href='tel:'+D.phone;}
  });
}
document.getElementById('y').textContent=new Date().getFullYear();
"""

def render(b):
    t = b["theme"]; dark = t.get("dark", False)
    fh, fb = t["head"], t.get("body", "Inter")
    fam = lambda f: urllib.parse.quote_plus(f) + ":wght@400;500;600;700"
    fonts = f"family={fam(fh)}" + (f"&family={fam(fb)}" if fb != fh else "")
    if fh in ("Bebas Neue", "Archivo Black", "Italiana", "DM Serif Display", "Marcellus"):
        fonts = fonts.replace(urllib.parse.quote_plus(fh) + ":wght@400;500;600;700", urllib.parse.quote_plus(fh))
    q = urllib.parse.quote(b["name"] + ", " + b["address"])
    phones = b["phones"]; primary = phones[0] if phones else None
    mobile = next((p for p in phones if p.startswith("06")), None)
    cta_href = f"tel:{intl(primary)}" if primary else "#kontakt"
    maps = f"https://www.google.com/maps/search/?api=1&query={q}"

    services = "".join(
        f'<article class="card reveal"><div class="badge">{icon(ic)}</div><h3>{E(s)}</h3><p>{E(d)}</p></article>'
        for ic, s, d in b["services"])
    if b["hours"]:
        rows = "".join(f'<tr data-d="{i}"><th>{d}</th><td>{E(", ".join(r).replace("-", " – ")) if r else "Zatvoreno"}</td></tr>'
                       for i, (d, r) in enumerate(zip(DAYS, b["hours"])))
        hours_block = f'<table class="hours">{rows}</table>'
        hours_short = "Pogledajte radno vreme ispod"
    else:
        hours_block = '<p class="muted">Za radno vreme nas pozovite – rado ćemo odgovoriti.</p>'
        hours_short = "Pozovite za informacije"
    phone_links = "".join(f'<div><a href="tel:{intl(p)}">{E(p)}</a></div>' for p in phones) or "Uskoro"

    # booking form
    opts = "".join(f"<option>{E(s)}</option>" for _, s, _ in b["services"]) + "<option>Drugo</option>"
    extra = ""
    if b.get("vehicle"):
        extra = '<label>Marka i model vozila<input name="extra" placeholder="npr. Golf 7, 2016" required></label>'
    elif b.get("pet"):
        extra = '<label>Ljubimac<input name="extra" placeholder="npr. pas, 3 godine"></label>'
    if mobile:
        btns = (f'<button class="btn" type="submit" value="sms">{icon("chat")} Pošalji SMS</button>'
                f'<button class="btn viber" type="submit" value="viber">Viber</button>')
        note = "Poruka se otvara na vašem telefonu – samo pritisnite Pošalji."
    elif primary:
        btns = f'<button class="btn" type="submit" value="call">{icon("phone")} Kopiraj i pozovi</button>'
        note = "Podaci se kopiraju, a zatim se otvara poziv."
    else:
        btns = ""; note = ""
    form = "" if not btns else f"""
<form id="book" class="form reveal" novalidate>
 <div class="two"><label>Ime i prezime<input name="name" autocomplete="name" required></label>
 <label>Telefon<input name="phone" type="tel" autocomplete="tel" placeholder="06x xxx xxxx" required></label></div>
 <label>{E(b['form_service_label'])}<select name="service">{opts}</select></label>
 {extra}
 <div class="two"><label>Datum<input name="date" type="date"></label><label>Vreme<input name="time" type="time"></label></div>
 <label>Poruka<textarea name="message" placeholder="Dodatne informacije (opciono)"></textarea></label>
 <div class="btns">{btns}</div>
 <p class="note">{note}</p><div id="toast" class="toast" role="status"></div>
</form>"""

    faq = "".join(f'<details class="reveal"><summary>{E(qq)}{icon("chev")}</summary><p>{E(a)}</p></details>' for qq, a in b["faq"])
    data = {"hours": b["hours"], "mobile": intl(mobile) if mobile else None,
            "phone": intl(primary) if primary else None, "phoneLabel": primary, "formTitle": b["form_title"]}
    ld = {"@context": "https://schema.org", "@type": "LocalBusiness", "name": b["name"],
          "address": {"@type": "PostalAddress", "streetAddress": b["address"], "addressLocality": "Beograd", "addressCountry": "RS"},
          **({"telephone": intl(primary)} if primary else {})}
    if b["hours"]:
        en = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
        ld["openingHours"] = [f"{en[i]} {r}" for i, rs in enumerate(b["hours"]) for r in rs]

    vars_ = (f"--bg:{t['bg']};--ink:{t['ink']};--accent:{t['accent']};--soft:{t['soft']};"
             f"--card:{t['soft'] if dark else '#fff'};--on-accent:{t.get('on_accent', '#111' if dark else '#fff')};"
             f"--line:color-mix(in srgb,{t['ink']} 10%,transparent);--line2:color-mix(in srgb,{t['ink']} 20%,transparent);"
             f"--fh:'{fh}',Georgia,serif;--fb:'{fb}',system-ui,sans-serif")
    call_bar = ""
    if primary:
        call_bar = f'<div class="callbar"><a class="btn" href="tel:{intl(primary)}">{icon("phone")} Pozovite</a>' + \
                   (f'<a class="btn ghost" style="background:var(--bg)" href="#rezervacija">{E(b["cta"])}</a>' if form else "") + '</div>'

    return f"""<!doctype html>
<html lang="sr">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(b['name'])} | {E(b['kind'])} – {E(b['area'])}, Beograd</title>
<meta name="description" content="{E(b['tagline'])} {E(b['address'])}.">
<meta property="og:title" content="{E(b['name'])}"><meta property="og:description" content="{E(b['tagline'])}">
<meta name="theme-color" content="{t['accent']}">
<link rel="icon" href="data:image/svg+xml,{urllib.parse.quote(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect width="24" height="24" rx="6" fill="{t["accent"]}"/><g transform="translate(4 4) scale(.67)" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONS[b["icon"]]}</g></svg>')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?{fonts}&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>:root{{{vars_}}}{CSS}</style>
</head>
<body>
<header><div class="wrap"><nav>
 <a class="logo" href="#"><span class="mark">{icon(b['icon'])}</span><span>{E(b['name'])}</span></a>
 <div class="links"><a href="#usluge">Usluge</a><a href="#o-nama">O nama</a>{'<a href="#rezervacija">Zakazivanje</a>' if form else ''}<a href="#kontakt">Kontakt</a></div>
 <a class="btn sm" href="{'#rezervacija' if form else cta_href}">{E(b['cta'])}</a>
</nav></div></header>
<main>
<section class="hero"><div class="wrap hero-grid">
 <div>
  <span class="eyebrow">{icon('pin')} {E(b['kind'])} · {E(b['area'])}</span>
  <h1>{E(b['name'])}</h1>
  <p class="lead">{E(b['tagline'])}</p>
  <div class="actions">
   <a class="btn" href="{'#rezervacija' if form else cta_href}">{E(b['cta'])}</a>
   {f'<a class="btn ghost" href="tel:{intl(primary)}">{icon("phone")} {E(primary)}</a>' if primary else f'<a class="btn ghost" href="{maps}" target="_blank" rel="noopener">{icon("pin")} Kako do nas</a>'}
  </div>
 </div>
 <aside class="info reveal">
  <div class="big">{icon(b['icon'])}</div>
  <div id="status" class="status"><i></i><span>Radno vreme</span></div>
  <div class="row">{icon('pin')}<div><small>Adresa</small><a href="{maps}" target="_blank" rel="noopener">{E(b['address'])}</a></div></div>
  <div class="row">{icon('phone')}<div><small>Telefon</small>{phone_links}</div></div>
  <div class="row">{icon('clock')}<div><small>Radno vreme</small>{hours_short}</div></div>
 </aside>
</div></section>

<section id="usluge"><div class="wrap">
 <div class="head reveal"><span class="eyebrow">Usluge</span><h2>Šta vam nudimo</h2></div>
 <div class="grid">{services}</div>
</div></section>

<section id="o-nama" class="about"><div class="wrap split">
 <div class="reveal"><span class="eyebrow">O nama</span><h2>Dobrodošli u {E(b['name'])}</h2><p style="margin-top:20px">{E(b['about'])}</p></div>
 <div class="stats reveal">
  <div class="stat">{icon('pin')}<b>{E(b['area'])}</b><span>Lako nas je pronaći</span></div>
  <div class="stat">{icon('phone')}<b>{'Jedan poziv' if primary else 'Svratite'}</b><span>{'i sve je dogovoreno' if primary else 'i upoznajte nas'}</span></div>
  <div class="stat">{icon('clock')}<b>{'Radno vreme' if b['hours'] else 'Dogovor'}</b><span>{'prilagođeno vama' if b['hours'] else 'termina telefonom'}</span></div>
  <div class="stat">{icon('heart')}<b>Posvećenost</b><span>svakom klijentu</span></div>
 </div>
</div></section>

{f'''<section id="rezervacija"><div class="wrap split" style="align-items:start">
 <div class="reveal"><span class="eyebrow">Zakazivanje</span><h2>{E(b['form_title'])}</h2>
  <p style="margin:20px 0 28px;opacity:.75;font-size:1.08rem">Popunite kratku formu i pošaljite nam poruku – javićemo vam se u najkraćem roku.</p>
  {faq}</div>
 {form}
</div></section>''' if form else f'<section><div class="wrap"><div class="head reveal"><span class="eyebrow">Pitanja</span><h2>Česta pitanja</h2></div>{faq}</div></section>'}

<section id="kontakt" class="about"><div class="wrap">
 <div class="head reveal"><span class="eyebrow">Kontakt</span><h2>Posetite nas</h2></div>
 <div class="split" style="align-items:start">
  <div class="reveal"><div class="row">{icon('pin')}<div><small>Adresa</small>{E(b['address'])}</div></div>
   <div class="row">{icon('phone')}<div><small>Telefon</small>{phone_links}</div></div>
   <div class="actions" style="margin-top:24px"><a class="btn" href="{maps}" target="_blank" rel="noopener">{icon('pin')} Otvori u mapama</a></div></div>
  <div class="reveal"><h3 style="margin-bottom:12px">Radno vreme</h3>{hours_block}</div>
 </div>
 <iframe class="map" loading="lazy" title="Mapa – {E(b['name'])}" src="https://maps.google.com/maps?q={q}&output=embed"></iframe>
</div></section>
</main>
<footer><div class="wrap"><span>© <span id="y">2026</span> {E(b['name'])}</span><span>{E(b['address'])}</span></div></footer>
{call_bar}
<script type="application/json" id="biz">{json.dumps(data, ensure_ascii=False)}</script>
<script>{JS}</script>
</body>
</html>
"""

if __name__ == "__main__":
    links = []
    for b in BUSINESSES:
        out = ROOT / "sites" / b["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render(b), encoding="utf-8")
        links.append(f'<li><a href="sites/{b["slug"]}/">{E(b["name"])}</a> – {E(b["kind"])}</li>')
        print("wrote", out.relative_to(ROOT))
    (ROOT / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Demo sajtovi</title><style>body{font:16px/1.7 system-ui;max-width:640px;margin:60px auto;padding:0 20px}</style>'
        '<h1>Demo sajtovi</h1><ul>' + "".join(links) + "</ul>", encoding="utf-8")
