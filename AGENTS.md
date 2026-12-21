# kerstlicht

Lees DESIGN.md voor je iets bouwt dat bezoekers zien.

Wat kost kerstverlichting aan stroom: rekenhulp per soort verlichting. Een proefballon van het bedrijf (Beertie/bedrijf, besluit 0003): echte waarde, geen dunne
pagina's; telefoon eerst en een echte desktopversie. De bouw, meetdoelen en het meetmoment staan op
het bord van het bedrijf.

## Ontwerp eerst

Een site gaat niet live zonder ontwerpvraag. Vóór de uitrol: bezoekers, moodboards en huisstijl in
`docs/huisstijl/`, op `merken.clardale.com/kerstlicht/`, en in Beertie/bedrijf een
`docs/ontwerpen/kerstlicht-<onderwerp>/ontwerpvraag.md` die Floor met `scripts/ontwerp.sh` in Claude Design ontwerpt
(telefoon eerst én echte desktop, elk scherm en elke toestand). De stappen: `docs/nieuwe-site.md`
stap 1a in Beertie/bedrijf; de CI daar faalt als de ontwerpvraag ontbreekt.

## Regels

1. Alles in het Nederlands: namen, commentaar, documentatie, commits (`<type>: <beschrijving>`).
2. Geen bestand boven 800 regels. Geheimen alleen via 0600-bestanden, nooit in argv, logs of commits.

## Commando's (uv)

```bash
uv sync --extra dev
uv run pytest -q -n 4
uv run ruff format --check . && uv run ruff check .
```

CI (`.github/workflows/controle.yml`, job `controle`) draait bij elke push. `het-bedrijf-uitrol kerstlicht`
rolt de nieuwste commit op `main` uit waarvan die job groen is (zie Beertie/bedrijf, `docs/nieuwe-site.md`).

## De lat hoger (docs/lat-hoger.md in Beertie/bedrijf)

Tam plafond: één rekenhulp "wat kost kerstverlichting" met een invulveld; een paar tientallen bezoekers per week, geen terugkomers.
Hefboom: één pagina per soort verlichting en per situatie (ledsnoer, lichtgordijn, buitenverlichting, kerstboom, opblaasfiguur, hele huis), elk met een eigen antwoord in euro's, een deelbare uitkomst en een agenda-herinnering om de lampjes op de timer te zetten; zo vangt de site de vele losse zoekvragen van december in plaats van één.
Harde regel: geen mail buiten besluit 0005, geen account op Peters naam, geen kosten, geen geheimen; de stroomprijs is een duidelijk benoemde aanname die de bezoeker zelf aanpast.
Bewijs: 17 december `echte-bezoekers --alle` voor kerstlicht.clardale.com, en de verwijzer-hosts in de Caddy-log na de mails van deze week.

De repo is openbaar sinds 10 december 2026: de Actions-minuten voor privé-repo's van de organisatie waren op, en de code bevat geen geheimen.
