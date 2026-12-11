"""Wanneer gaat je kerstverlichting aan: zonsondergang per dag van 15 december tot Driekoningen, voor het midden van Nederland."""

from __future__ import annotations

import math
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

AMSTERDAM = ZoneInfo("Europe/Amsterdam")
# Utrecht: het midden van het land; in Groningen of Zeeland scheelt het hooguit een kwartier.
BREEDTE, LENGTE = 52.09, 5.12
EERSTE_DAG = (12, 15)
LAATSTE_DAG = (1, 6)


def zonsondergang(dag: date) -> datetime:
    """Zonsondergang (NOAA-benadering, zon op -0,833 graden) in lokale tijd."""
    n = dag.timetuple().tm_yday
    g = 2 * math.pi / 365 * (n - 1 + (12 - 12) / 24)
    tijdvergelijking = 229.18 * (
        0.000075
        + 0.001868 * math.cos(g)
        - 0.032077 * math.sin(g)
        - 0.014615 * math.cos(2 * g)
        - 0.040849 * math.sin(2 * g)
    )
    decl = (
        0.006918
        - 0.399912 * math.cos(g)
        + 0.070257 * math.sin(g)
        - 0.006758 * math.cos(2 * g)
        + 0.000907 * math.sin(2 * g)
        - 0.002697 * math.cos(3 * g)
        + 0.00148 * math.sin(3 * g)
    )
    b = math.radians(BREEDTE)
    cos_uur = math.cos(math.radians(90.833)) / (
        math.cos(b) * math.cos(decl)
    ) - math.tan(b) * math.tan(decl)
    uurhoek = math.degrees(math.acos(cos_uur))
    minuten_utc = 720 - 4 * (LENGTE - uurhoek) - tijdvergelijking
    middernacht = datetime(dag.year, dag.month, dag.day, tzinfo=timezone.utc)
    return (middernacht + timedelta(minutes=minuten_utc)).astimezone(AMSTERDAM)


def dagen(vandaag: date) -> list[date]:
    """Van vandaag (of 15 december als dat later is) tot en met 6 januari; na Driekoningen het seizoen van volgend jaar."""
    jaar = (
        vandaag.year - 1
        if vandaag <= date(vandaag.year, *LAATSTE_DAG)
        else vandaag.year
    )
    begin = max(vandaag, date(jaar, *EERSTE_DAG))
    einde = date(jaar + 1, *LAATSTE_DAG)
    if begin > einde:
        begin = date(jaar + 1, *EERSTE_DAG)
        einde = date(jaar + 2, *LAATSTE_DAG)
    return [begin + timedelta(days=i) for i in range((einde - begin).days + 1)]


_DAGNAAM = ("ma", "di", "wo", "do", "vr", "za", "zo")
_MAAND = (
    "",
    "jan",
    "feb",
    "mrt",
    "apr",
    "mei",
    "jun",
    "jul",
    "aug",
    "sep",
    "okt",
    "nov",
    "dec",
)


def tabel(vandaag: date) -> str:
    regels = []
    for d in dagen(vandaag):
        zon = zonsondergang(d)
        uren = 22 - (zon.hour + zon.minute / 60)
        klasse = ' class="vandaag"' if d == vandaag else ""
        regels.append(
            f"<tr{klasse}><td>{_DAGNAAM[d.weekday()]} {d.day} {_MAAND[d.month]}</td>"
            f"<td>{zon:%H:%M}</td><td>{uren:.1f}".replace(".", ",")
            + " uur</td></tr>"
        )
    return "".join(regels)


def eerste_tijd(vandaag: date) -> str:
    return f"{zonsondergang(dagen(vandaag)[0]):%H:%M}"


def agenda(vandaag: date) -> str:
    """Agendabestand: per dag een herinnering "kerstverlichting aan" op het moment van zonsondergang."""
    regels = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Clardale//Kerstlicht zonsondergang//NL",
        "CALSCALE:GREGORIAN",
        "X-WR-CALNAME:Kerstverlichting aan bij zonsondergang",
    ]
    for d in dagen(vandaag):
        zon = zonsondergang(d)
        begin = zon.astimezone(timezone.utc)
        einde = begin + timedelta(minutes=15)
        regels += [
            "BEGIN:VEVENT",
            f"UID:kerstlicht-zon-{d:%Y%m%d}@clardale.com",
            f"DTSTAMP:{d:%Y%m%d}T000000Z",
            f"DTSTART:{begin:%Y%m%dT%H%M%S}Z",
            f"DTEND:{einde:%Y%m%dT%H%M%S}Z",
            f"SUMMARY:Kerstverlichting aan (zon onder {zon:%H:%M})",
            "DESCRIPTION:Pas als het donker wordt hoeft je kerstverlichting aan. https://kerstlicht.clardale.com/aan-en-uit",
            "BEGIN:VALARM",
            "ACTION:DISPLAY",
            "DESCRIPTION:Kerstverlichting aan",
            "TRIGGER:PT0S",
            "END:VALARM",
            "END:VEVENT",
        ]
    regels.append("END:VCALENDAR")
    return "\r\n".join(regels) + "\r\n"
