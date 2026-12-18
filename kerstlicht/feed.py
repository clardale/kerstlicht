"""Atom-feed met een bericht per dag: hoe laat de zon ondergaat en wat je verlichting dan kost."""

from datetime import date, datetime, time
from xml.sax.saxutils import escape

from kerstlicht import zonsondergang

ADRES = "https://kerstlicht.clardale.com"
WATT_SNOER = 5  # een gewone ledsnoer van 10 meter, voor een rekenvoorbeeld
PRIJS_KWH = 0.28
IP44_DATUM = date(2026, 12, 18)
WEER_DATUM = date(2026, 12, 18)
WEER_TITEL = (
    "Kerstverlichting in regen, vorst en sneeuw: mag het buiten blijven hangen?"
)
WEER_TEKST = (
    "Kies het weer en zie wat veilig is: IP44-snoeren mogen blijven, adapters moeten droog, "
    "en sneeuw veeg je niet van het snoer."
)
STEKKER_DATUM = date(2026, 12, 18)
STEKKER_TITEL = "Slimme stekker voor kerstverlichting: loont hij?"
STEKKER_TEKST = (
    "Een wifi-stekker zet de lichtjes op tijd uit, maar trekt zelf ook stroom. "
    "Reken uit wat het per saldo oplevert."
)
DRIEKONINGEN_DATUM = date(2026, 12, 18)
DRIEKONINGEN_TITEL = "Kerstverlichting aan tot Driekoningen: wat kost dat?"
DRIEKONINGEN_TEKST = (
    "Laat je de lichtjes hangen tot 6 januari? Vul watt en uren in en zie wat de dagen "
    "vanaf vandaag aan stroom kosten."
)
IP44_TITEL = "Kerstverlichting buiten: welke IP-klasse heb je nodig?"
IP44_TEKST = (
    "Voor buiten kies je minstens IP44: beschermd tegen spatwater. Zo lees je de twee cijfers op de "
    "verpakking en zie je welke verlichting in de regen mag hangen."
)


def _bericht(dag: date) -> tuple[str, str, str]:
    zon = zonsondergang.zonsondergang(dag)
    uren = 22 - (zon.hour + zon.minute / 60)
    kosten = WATT_SNOER * uren / 1000 * PRIJS_KWH * 100
    titel = f"Kerstlicht vandaag aan om {zon:%H:%M}"
    uren_tekst, cent_tekst = (
        f"{uren:.1f}".replace(".", ","),
        f"{kosten:.1f}".replace(".", ","),
    )
    tekst = (
        f"De zon gaat vandaag onder om {zon:%H:%M}. Zet je kerstverlichting dan aan en om 22:00 uit: "
        f"dat is {uren_tekst} uur. Een ledsnoer van {WATT_SNOER} watt kost daarmee ongeveer "
        f"{cent_tekst} cent per dag. Reken je eigen verlichting door op {ADRES}/"
    )
    return titel, tekst, f"{ADRES}/aan-en-uit"


def feed(nu: datetime) -> str:
    """Atom voor de laatste drie dagen, nieuwste eerst. Buiten het seizoen: de eerste dagen van het volgende."""
    dagen = zonsondergang.dagen(nu.date())
    vandaag = nu.date()
    kies = [d for d in dagen if d <= vandaag][-3:][::-1]
    if not kies:  # vlak voor het seizoen: vandaag; na Driekoningen: de laatste dag, die al geplaatst is
        kies = [vandaag] if vandaag.month == 12 else [date(vandaag.year, 1, 6)]
    items = []
    for d in kies:
        titel, tekst, link = _bericht(d)
        stempel = datetime.combine(d, time(12), tzinfo=zonsondergang.AMSTERDAM)
        items.append(
            f"<entry><id>{ADRES}/dag/{d.isoformat()}</id><title>{escape(titel)}</title>"
            f'<link href="{link}"/><updated>{stempel.isoformat()}</updated>'
            f"<summary>{escape(tekst)}</summary></entry>"
        )
    if (
        vandaag >= IP44_DATUM
    ):  # een vast bericht naast de dagberichten, zodat de pagina ook gepost wordt
        stempel = datetime.combine(IP44_DATUM, time(9), tzinfo=zonsondergang.AMSTERDAM)
        items.append(
            f"<entry><id>{ADRES}/ip44-kerstverlichting</id>"
            f"<title>{escape(IP44_TITEL)}</title>"
            f'<link href="{ADRES}/ip44-kerstverlichting"/><updated>{stempel.isoformat()}</updated>'
            f"<summary>{escape(IP44_TEKST)}</summary></entry>"
        )
    if vandaag >= WEER_DATUM:
        stempel = datetime.combine(WEER_DATUM, time(10), tzinfo=zonsondergang.AMSTERDAM)
        items.append(
            f"<entry><id>{ADRES}/kerstverlichting-regen-vorst-sneeuw</id>"
            f"<title>{escape(WEER_TITEL)}</title>"
            f'<link href="{ADRES}/kerstverlichting-regen-vorst-sneeuw"/><updated>{stempel.isoformat()}</updated>'
            f"<summary>{escape(WEER_TEKST)}</summary></entry>"
        )
    if vandaag >= DRIEKONINGEN_DATUM:
        stempel = datetime.combine(
            DRIEKONINGEN_DATUM, time(11), tzinfo=zonsondergang.AMSTERDAM
        )
        items.append(
            f"<entry><id>{ADRES}/kerstverlichting-tot-driekoningen</id>"
            f"<title>{escape(DRIEKONINGEN_TITEL)}</title>"
            f'<link href="{ADRES}/kerstverlichting-tot-driekoningen"/><updated>{stempel.isoformat()}</updated>'
            f"<summary>{escape(DRIEKONINGEN_TEKST)}</summary></entry>"
        )
    if vandaag >= STEKKER_DATUM:
        stempel = datetime.combine(
            STEKKER_DATUM, time(12), tzinfo=zonsondergang.AMSTERDAM
        )
        items.append(
            f"<entry><id>{ADRES}/kerstverlichting-slimme-stekker</id>"
            f"<title>{escape(STEKKER_TITEL)}</title>"
            f'<link href="{ADRES}/kerstverlichting-slimme-stekker"/><updated>{stempel.isoformat()}</updated>'
            f"<summary>{escape(STEKKER_TEKST)}</summary></entry>"
        )
    bijgewerkt = datetime.combine(
        kies[0], time(12), tzinfo=zonsondergang.AMSTERDAM
    ).isoformat()
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<feed xmlns="http://www.w3.org/2005/Atom"><title>Kerstlicht: elke dag de tijd van zonsondergang</title>'
        f'<id>{ADRES}/feed.xml</id><link rel="self" href="{ADRES}/feed.xml"/><link href="{ADRES}/"/>'
        f"<updated>{bijgewerkt}</updated>{''.join(items)}</feed>\n"
    )
