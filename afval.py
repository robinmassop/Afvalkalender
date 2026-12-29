"""Haalt de ROVA-afvalkalender op en schrijft afval.ics (dit jaar + volgend jaar)."""
import json
import os
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone

MELDING_UREN = 5  # uren voor middernacht: 5 = 19:00 de avond ervoor, 0 = geen melding
NAMEN = {"PMD": "PMD", "GFT": "GFT", "PAP": "Oud papier en karton"}
UIT = "afval.ics"


def haal_op(jaar):
    q = urllib.parse.urlencode({
        "postalcode": os.environ["POSTCODE"].replace(" ", "").upper(),
        "houseNumber": os.environ["HUISNUMMER"].strip(),
        "addition": os.environ.get("TOEVOEGING", "").strip(),
        "year": jaar,
    })
    req = urllib.request.Request(
        "https://www.rova.nl/api/waste-calendar/year/?" + q,
        headers={"Accept": "application/json", "User-Agent": "afvalkalender-ics/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def tekst(s):
    for a, b in (("\\", "\\\\"), (";", "\\;"), (",", "\\,"), ("\r", ""), ("\n", " ")):
        s = s.replace(a, b)
    return s


def maak_ics(items):
    stempel = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    regels = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Afvalkalender//NL",
              "CALSCALE:GREGORIAN", "X-WR-CALNAME:Afval",
              "REFRESH-INTERVAL;VALUE=DURATION:P1D", "X-PUBLISHED-TTL:P1D"]
    for i in sorted(items, key=lambda i: (i["date"], i["wasteType"]["code"])):
        d = date.fromisoformat(i["date"][:10])
        code = i["wasteType"]["code"]
        naam = tekst(NAMEN.get(code, i["wasteType"]["title"]))
        regels += ["BEGIN:VEVENT", f"UID:afval-{d:%Y%m%d}-{code.lower()}@afvalkalender",
                   f"DTSTAMP:{stempel}", f"DTSTART;VALUE=DATE:{d:%Y%m%d}",
                   f"DTEND;VALUE=DATE:{d + timedelta(1):%Y%m%d}",
                   f"SUMMARY:Afval: {naam}", "TRANSP:TRANSPARENT"]
        if i.get("isIrregular"):
            regels.append("DESCRIPTION:Let op: afwijkende ophaaldag")
        if MELDING_UREN:
            regels += ["BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:Morgen afval: {naam}",
                       f"TRIGGER:-PT{MELDING_UREN}H", "END:VALARM"]
        regels.append("END:VEVENT")
    return "\r\n".join(regels + ["END:VCALENDAR", ""])


def main():
    if not os.environ.get("POSTCODE") or not os.environ.get("HUISNUMMER"):
        raise SystemExit("De secrets POSTCODE en HUISNUMMER ontbreken nog in de repository.")
    jaar = date.today().year
    dit_jaar, volgend_jaar = haal_op(jaar), haal_op(jaar + 1)
    if not dit_jaar:  # nooit een goede agenda overschrijven met een lege
        raise SystemExit(f"ROVA gaf geen ophaaldagen voor {jaar}; afval.ics blijft ongewijzigd.")
    # ROVA stuurt soms ook dagen van het andere jaar mee: elke dag + soort telt maar een keer
    uniek = {(i["date"][:10], i["wasteType"]["code"]): i for i in dit_jaar + volgend_jaar}
    ics = maak_ics(uniek.values())
    with open(UIT, "w", encoding="utf-8", newline="") as f:
        f.write(ics)
    for j in (jaar, jaar + 1):
        print(f"{j}: {sum(d.startswith(str(j)) for d, _ in uniek)} ophaaldagen")


if __name__ == "__main__":
    main()
