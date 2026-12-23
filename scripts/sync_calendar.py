"""Legge il calendario iCal di Airbnb e salva solo le notti occupate in availability.json.
Non salva nessun dato degli ospiti."""
import datetime, json, os, re, sys, urllib.request

url = os.environ.get("ICAL_URL", "").strip()
if not url:
    sys.exit("ICAL_URL mancante: aggiungi il segreto AIRBNB_ICAL_URL su GitHub.")
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
text = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
text = re.sub(r"\r?\n[ \t]", "", text)  # unisce le righe spezzate
blocked = set()
for ev in text.split("BEGIN:VEVENT")[1:]:
    s = re.search(r"DTSTART[^:]*:(\d{8})", ev)
    e = re.search(r"DTEND[^:]*:(\d{8})", ev)
    if not (s and e):
        continue
    d = datetime.datetime.strptime(s.group(1), "%Y%m%d").date()
    end = datetime.datetime.strptime(e.group(1), "%Y%m%d").date()
    while d < end:
        blocked.add(d.isoformat())
        d += datetime.timedelta(days=1)
new = sorted(blocked)
try:
    old = json.load(open("availability.json")).get("blocked")
except Exception:
    old = None
if old != new:
    json.dump({"updated": datetime.date.today().isoformat(), "blocked": new}, open("availability.json", "w"), indent=1)
    print("Aggiornato:", len(new), "notti occupate")
else:
    print("Nessuna modifica")
