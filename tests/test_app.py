import html

from fastapi.testclient import TestClient

from kerstlicht.app import INDEXNOW_SLEUTEL, PAGINAS, SOORTEN, UMAMI, maak_app

klant = TestClient(maak_app())


def test_gezond():
    assert klant.get("/gezond").text == "ok"


def test_elke_pagina_heeft_titel_meetcode_en_geen_open_plaatshouders():
    for slug, (titel, kop, *_rest) in PAGINAS.items():
        r = klant.get(f"/{slug}")
        assert r.status_code == 200, slug
        assert f"<title>{html.escape(titel)}</title>" in r.text
        assert html.escape(kop) in r.text
        assert UMAMI in r.text
        assert "@" not in r.text.replace("@media", "").replace(
            "hallo@clardale.com", ""
        ), slug


def test_onbekende_pagina_is_404():
    assert klant.get("/bestaat-niet").status_code == 404


def test_soorten_js_bevat_elke_soort():
    js = klant.get("/soorten.js").text
    for sleutel, (_, watt, _) in SOORTEN.items():
        assert f'"{sleutel}"' in js and f'"watt":{watt}' in js


def test_sitemap_robots_indexnow_en_agenda():
    sitemap = klant.get("/sitemap.xml").text
    for slug in PAGINAS:
        assert f"https://kerstlicht.clardale.com/{slug}</loc>" in sitemap
    assert "Sitemap:" in klant.get("/robots.txt").text
    assert klant.get(f"/{INDEXNOW_SLEUTEL}.txt").text.strip() == INDEXNOW_SLEUTEL
    ics = klant.get("/kerstlicht.ics")
    assert ics.headers["content-type"].startswith("text/calendar")
    assert ics.text.count("BEGIN:VEVENT") == 2


def test_witte_kerst_pagina_en_sitemap() -> None:
    from fastapi.testclient import TestClient

    klant = TestClient(maak_app())
    antwoord = klant.get("/witte-kerst")
    assert antwoord.status_code == 200
    assert "Hoe vaak is het witte kerst" in antwoord.text
    assert "De Bilt" in antwoord.text
    assert "/witte-kerst" in klant.get("/sitemap.xml").text


def test_aan_en_uit_toont_zonsondergang_per_dag():
    r = klant.get("/aan-en-uit")
    assert r.status_code == 200
    assert UMAMI in r.text
    assert "@" not in r.text.replace("@media", "").replace("hallo@clardale.com", "")
    assert "<tr" in r.text and "uur</td>" in r.text
    assert "/aan-en-uit</loc>" in klant.get("/sitemap.xml").text


def test_zonsondergang_op_kortste_dag_rond_half_vijf():
    from datetime import date

    from kerstlicht.zonsondergang import zonsondergang

    z = zonsondergang(date(2026, 12, 21))
    assert (z.hour, 25 <= z.minute <= 35) == (16, True)


def test_pagina_noemt_zonsondergang_van_vandaag():
    r = klant.get("/")
    assert "Vandaag gaat de zon onder om " in r.text
    assert "@VANDAAG@" not in r.text


def test_aftelregel():
    from datetime import date

    from kerstlicht.app import aftelregel

    assert aftelregel(date(2026, 12, 11)) == "Nog 14 dagen tot eerste kerstdag."
    assert aftelregel(date(2026, 12, 24)).startswith("Morgen")
    assert aftelregel(date(2026, 12, 25)).startswith("Vandaag")
    assert "Driekoningen" in aftelregel(date(2026, 12, 30))
    assert aftelregel(date(2026, 6, 1)).startswith("Nog")
    assert "oud en nieuw" in aftelregel(date(2026, 12, 31))
    assert aftelregel(date(2027, 1, 6)).startswith("Vandaag is het Driekoningen")


def test_zonsondergang_agenda_heeft_een_afspraak_per_dag():
    from datetime import datetime

    from kerstlicht.zonsondergang import AMSTERDAM, dagen

    r = klant.get("/zonsondergang.ics")
    assert r.headers["content-type"].startswith("text/calendar")
    # Het seizoen loopt tot en met 6 januari, dus het aantal dagen krimpt elke dag.
    aantal = len(dagen(datetime.now(AMSTERDAM).date()))
    assert r.text.count("BEGIN:VEVENT") == r.text.count("END:VEVENT") == aantal >= 1
    assert "TRIGGER:PT0S" in r.text and r.text.endswith("END:VCALENDAR\r\n")


def test_wanneer_weghalen_pagina_en_sitemap() -> None:
    from fastapi.testclient import TestClient

    klant = TestClient(maak_app())
    antwoord = klant.get("/wanneer-weghalen")
    assert antwoord.status_code == 200
    assert "Wanneer haal je de kerstverlichting weg?" in antwoord.text
    assert "/wanneer-weghalen" in klant.get("/sitemap.xml").text


def test_timer_besparing_pagina_en_sitemap() -> None:
    from fastapi.testclient import TestClient

    klant = TestClient(maak_app())
    antwoord = klant.get("/timer-besparing")
    assert antwoord.status_code == 200
    assert "Wat bespaart een timer op kerstverlichting?" in antwoord.text
    assert "/timer-besparing" in klant.get("/sitemap.xml").text


def test_kerstboom_lampjes_pagina_en_sitemap() -> None:
    from fastapi.testclient import TestClient

    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstboom-lampjes")
    assert antwoord.status_code == 200
    assert "Hoeveel lampjes heb je nodig voor een kerstboom?" in antwoord.text
    assert "/kerstboom-lampjes" in klant.get("/sitemap.xml").text


def test_snoeren_koppelen_pagina_en_sitemap() -> None:
    from fastapi.testclient import TestClient

    klant = TestClient(maak_app())
    antwoord = klant.get("/snoeren-koppelen")
    assert antwoord.status_code == 200
    assert "één stopcontact of verlengsnoer" in antwoord.text
    assert "/snoeren-koppelen" in klant.get("/sitemap.xml").text


def test_teller_pagina_en_sitemap() -> None:
    from fastapi.testclient import TestClient

    klant = TestClient(maak_app())
    antwoord = klant.get("/teller")
    assert antwoord.status_code == 200
    assert "Tot nu toe gekost" in antwoord.text
    assert "/teller" in klant.get("/sitemap.xml").text


def test_feed_is_atom_met_een_bericht_per_dag():
    r = klant.get("/feed.xml")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("application/atom+xml")
    assert "<entry>" in r.text and "Kerstlicht vandaag aan om" in r.text
    assert "https://kerstlicht.clardale.com/" in r.text
    assert 'href="/feed.xml"' in klant.get("/").text


def test_nacht_aan_pagina_en_sitemap() -> None:
    from fastapi.testclient import TestClient

    klant = TestClient(maak_app())
    antwoord = klant.get("/nacht-aan")
    assert antwoord.status_code == 200
    assert "de hele nacht aan" in antwoord.text
    assert "<table" in antwoord.text
    assert "/nacht-aan" in klant.get("/sitemap.xml").text


def test_kopjes_hebben_broodkruimels():
    import json
    import re
    from pathlib import Path

    for pad in (Path(__file__).parent.parent / "kerstlicht" / "static").glob("*.html"):
        if pad.name == "pagina.html":
            continue
        m = re.search(r'ld\+json">(.*?)</script>', pad.read_text(encoding="utf-8"))
        assert m, pad.name
        assert json.loads(m.group(1))["@type"] == "BreadcrumbList"


def test_hele_huis_pagina_en_sitemap():
    klant = TestClient(maak_app())
    antwoord = klant.get("/hele-huis")
    assert antwoord.status_code == 200
    assert "<h1>" in antwoord.text
    assert "/hele-huis" in klant.get("/sitemap.xml").text


def test_oud_naar_led_pagina_en_sitemap():
    klant = TestClient(maak_app())
    antwoord = klant.get("/oud-naar-led-terugverdienen")
    assert antwoord.status_code == 200
    assert "<h1>" in antwoord.text
    assert "/oud-naar-led-terugverdienen" in klant.get("/sitemap.xml").text


def test_zonnepanelen_pagina_en_sitemap():
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-zonnepanelen")
    assert antwoord.status_code == 200
    assert "<h1>" in antwoord.text
    assert "/kerstverlichting-zonnepanelen" in klant.get("/sitemap.xml").text


def test_kosten_per_uur_pagina_en_sitemap():
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-kosten-per-uur")
    assert antwoord.status_code == 200
    assert "<h1>" in antwoord.text
    assert "/kerstverlichting-kosten-per-uur" in klant.get("/sitemap.xml").text


def test_opblaasfiguur_pagina_en_sitemap():
    klant = TestClient(maak_app())
    antwoord = klant.get("/opblaasfiguur-stroomverbruik")
    assert antwoord.status_code == 200
    assert "<h1>" in antwoord.text
    assert "/opblaasfiguur-stroomverbruik" in klant.get("/sitemap.xml").text


def test_batterijen_pagina_en_sitemap():
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-op-batterijen")
    assert antwoord.status_code == 200
    assert "<h1>" in antwoord.text
    assert "/kerstverlichting-op-batterijen" in klant.get("/sitemap.xml").text


def test_dynamisch_contract_pagina_en_sitemap():
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-dynamisch-contract")
    assert antwoord.status_code == 200
    assert "<h1>" in antwoord.text
    assert "/kerstverlichting-dynamisch-contract" in klant.get("/sitemap.xml").text


def test_doet_het_niet_pagina_en_sitemap() -> None:
    from fastapi.testclient import TestClient

    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-doet-het-niet")
    assert antwoord.status_code == 200
    assert "Kerstverlichting doet het niet of half" in antwoord.text
    assert "/kerstverlichting-doet-het-niet" in klant.get("/sitemap.xml").text
    assert "/kerstverlichting-doet-het-niet" in klant.get("/").text


def test_buiten_ophangen_pagina_en_sitemap() -> None:
    from fastapi.testclient import TestClient

    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-buiten-ophangen")
    assert antwoord.status_code == 200
    assert "<h1>" in antwoord.text
    assert "/kerstverlichting-buiten-ophangen" in klant.get("/sitemap.xml").text


def test_terugregel_stopt_bij_driekoningen() -> None:
    html = TestClient(maak_app()).get("/ledsnoer").text
    assert "Het kerstseizoen is voorbij (Driekoningen)" in html
    assert "Math.min(dagen, 60)" not in html


def test_pagina_opbergen() -> None:
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-opbergen")
    assert antwoord.status_code == 200
    assert "<h1>Kerstverlichting opbergen" in antwoord.text
    assert "/kerstverlichting-opbergen" in klant.get("/sitemap.xml").text


def test_pagina_veilig() -> None:
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-veilig")
    assert antwoord.status_code == 200
    assert "<h1>Kerstverlichting veilig gebruiken" in antwoord.text
    assert "/kerstverlichting-veilig" in klant.get("/sitemap.xml").text
    assert "/kerstverlichting-veilig" in klant.get("/").text


def test_pagina_lichtgordijn() -> None:
    klant = TestClient(maak_app())
    antwoord = klant.get("/lichtgordijn-stroomverbruik")
    assert antwoord.status_code == 200
    assert "<h1>Lichtgordijn" in antwoord.text
    assert "/lichtgordijn-stroomverbruik" in klant.get("/sitemap.xml").text
    assert "/lichtgordijn-stroomverbruik" in klant.get("/").text


def test_pagina_aan_als_je_weg_bent() -> None:
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-aan-als-je-weg-bent")
    assert antwoord.status_code == 200
    assert "<h1>Kerstverlichting aan laten" in antwoord.text
    assert "/kerstverlichting-aan-als-je-weg-bent" in klant.get("/sitemap.xml").text
    assert "/kerstverlichting-aan-als-je-weg-bent" in klant.get("/").text


def test_pagina_hoeveel_meter() -> None:
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-hoeveel-meter")
    assert antwoord.status_code == 200
    assert "<h1>Hoeveel meter kerstverlichting" in antwoord.text
    assert "/kerstverlichting-hoeveel-meter" in klant.get("/sitemap.xml").text
    assert "/kerstverlichting-hoeveel-meter" in klant.get("/").text


def test_pagina_huur_appartement() -> None:
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-huur-appartement")
    assert antwoord.status_code == 200
    assert "<h1>Kerstverlichting in een huurwoning" in antwoord.text
    assert "/kerstverlichting-huur-appartement" in klant.get("/sitemap.xml").text
    assert "/kerstverlichting-huur-appartement" in klant.get("/").text


def test_pagina_warm_of_koud_wit() -> None:
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-warm-of-koud-wit")
    assert antwoord.status_code == 200
    assert "<h1>Warm wit of koud wit" in antwoord.text
    assert "/kerstverlichting-warm-of-koud-wit" in klant.get("/sitemap.xml").text
    assert "/kerstverlichting-warm-of-koud-wit" in klant.get("/").text


def test_adapter_stand_by_pagina_en_sitemap() -> None:
    from fastapi.testclient import TestClient

    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-adapter-stand-by")
    assert antwoord.status_code == 200
    assert "<h1>" in antwoord.text
    assert "/kerstverlichting-adapter-stand-by" in klant.get("/sitemap.xml").text


def test_pagina_huisdieren():
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-huisdieren")
    assert antwoord.status_code == 200
    assert "<h1>Kerstverlichting en huisdieren" in antwoord.text
    assert "/kerstverlichting-huisdieren" in klant.get("/sitemap.xml").text
    assert "/kerstverlichting-huisdieren" in klant.get("/").text


def test_pagina_ip44() -> None:
    klant = TestClient(maak_app())
    antwoord = klant.get("/ip44-kerstverlichting")
    assert antwoord.status_code == 200
    assert "<h1>IP44 kerstverlichting" in antwoord.text
    assert "/ip44-kerstverlichting" in klant.get("/sitemap.xml").text


def test_pagina_regen_vorst_sneeuw() -> None:
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-regen-vorst-sneeuw")
    assert antwoord.status_code == 200
    assert "<h1>Kerstverlichting in regen, vorst en sneeuw" in antwoord.text
    assert "/kerstverlichting-regen-vorst-sneeuw" in klant.get("/sitemap.xml").text
    assert "/kerstverlichting-regen-vorst-sneeuw" in klant.get("/").text


def test_pagina_tot_driekoningen() -> None:
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-tot-driekoningen")
    assert antwoord.status_code == 200
    assert "<h1>Kerstverlichting laten branden tot Driekoningen" in antwoord.text
    assert "/kerstverlichting-tot-driekoningen" in klant.get("/sitemap.xml").text


def test_pagina_slimme_stekker() -> None:
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-slimme-stekker")
    assert antwoord.status_code == 200
    assert "<h1>Slimme stekker voor kerstverlichting" in antwoord.text
    assert "/kerstverlichting-slimme-stekker" in klant.get("/sitemap.xml").text


def test_pagina_oud_en_nieuw() -> None:
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-oud-en-nieuw")
    assert antwoord.status_code == 200
    assert "<h1>Kerstverlichting en oud en nieuw" in antwoord.text
    assert "/kerstverlichting-oud-en-nieuw" in klant.get("/sitemap.xml").text
    assert "/kerstverlichting-oud-en-nieuw" in klant.get("/").text


def test_pagina_verlengsnoer() -> None:
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-verlengsnoer")
    assert antwoord.status_code == 200
    assert "<h1>Hoeveel kerstverlichting kan aan één verlengsnoer?" in antwoord.text
    assert "/kerstverlichting-verlengsnoer" in klant.get("/sitemap.xml").text
    assert "/kerstverlichting-verlengsnoer" in klant.get("/").text


def test_pagina_zonne_energie() -> None:
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-op-zonne-energie")
    assert antwoord.status_code == 200
    assert "<h1>Zonne-energie kerstverlichting" in antwoord.text
    assert "/kerstverlichting-op-zonne-energie" in klant.get("/sitemap.xml").text
    assert "/kerstverlichting-op-zonne-energie" in klant.get("/").text


def test_pagina_groep_valt_uit() -> None:
    klant = TestClient(maak_app())
    antwoord = klant.get("/kerstverlichting-groep-valt-uit")
    assert antwoord.status_code == 200
    assert "<h1>Kerstverlichting laat de groep" in antwoord.text
    assert "/kerstverlichting-groep-valt-uit" in klant.get("/sitemap.xml").text
    assert "/kerstverlichting-groep-valt-uit" in klant.get("/").text
