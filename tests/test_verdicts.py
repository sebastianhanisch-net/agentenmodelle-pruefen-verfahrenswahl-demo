"""Verdikte: jede Art, der Fall ohne Effekt, und die Daten der Experimente 2 und 3."""

import pytest

import apv_constants as C
import apv_evaluation as ev
import apv_regeln as R


def plan(**angaben):
    return ev.verdict_plan(R.pruefplan(R.Eingaben(**angaben)))


def test_standardfall_genuegt():
    art, text = plan()
    assert art == "success"
    assert text == "**Einfache Prüfung genügt.** Die Ein-Faktor-Zeile genügte für den ersten Platz an allen 200 gezogenen Basispunkten (drei Ziehungen)."


def test_ausbruchsanteil_braucht_mehr():
    art, text = plan(ausgabe="anteil")
    assert art == "warning" and "genügt nicht, dazu:" in text and "globale Zerlegung" in text


def test_wuerfelnde_auswertung_nennt_abzug_und_die_ungemessene_zeile():
    art, text = plan(ausgabe="anteil", simulation=True)
    assert art == "info" and "k = 2" in text and text.startswith("**Nicht gemessen.**") and "Außerdem: für die Indizes" in text


def test_wuerfelnde_auswertung_heisst_nie_genuegt_nicht():
    """Ob die Ein-Faktor-Zeile mit verrauschter Auswertung genügt, ist nicht gemessen; der erste Platz stimmte laut Gegenfall auch bei k = 1. R2 ist deshalb ein Zusatz, kein Urteil."""
    for ausgabe in ("anteil", "endgroesse"):
        karten = R.pruefplan(R.Eingaben(ausgabe=ausgabe, simulation=True))
        assert [k.status for k in karten if k.regel == "R2"] == [R.ZUSATZ], ausgabe
        assert R.gesamturteil(karten) == R.OFFEN and "genügt nicht" not in ev.verdict_plan(karten)[1], ausgabe
    r2 = next(k for k in R.pruefplan(R.Eingaben(simulation=True)) if k.regel == "R2")
    assert "0,05" in r2.text and "0,01" in r2.text          # auch für die Endgröße hat die Quelle den Abzug gemessen


def test_raster_weit_nennt_die_eigene_bedingung():
    for anspruch, zweig in (("phase", "r3_weit"), ("raenge", "r3_weit_raenge")):
        karte = next(k for k in R.pruefplan(R.Eingaben(frage="raster", lage="weit", anspruch=anspruch)) if k.regel == "R3")
        assert karte.zweig == zweig and "R0 1,1 / 3, I0 2 / 3" in karte.bedingung and "1,2 / 1,5" not in karte.bedingung, zweig
    nahe = next(k for k in R.pruefplan(R.Eingaben(frage="raster")) if k.regel == "R3")
    assert "1,2 / 1,5" in nahe.bedingung


@pytest.mark.parametrize("ausgabe,dt", [("endgroesse", 0.01), ("endgroesse", 0.1), ("anteil", 0.1)])
def test_andere_schrittweite_nennt_anteile_nur_beim_ausbruchsanteil_und_dt_richtig(ausgabe, dt):
    karte = next(k for k in R.pruefplan(R.Eingaben(frage="gleich", ausgabe=ausgabe, dt=dt)) if k.regel == "R5")
    assert karte.zweig == "r5_offen_dt"
    if ausgabe == "endgroesse":
        assert "%" not in karte.text and "dt = 0,1 " not in karte.text and "Endgröße im Ausbruch" in karte.text
    else:
        assert "Ausbruchsanteils" in karte.text and "dt = 0,1 77,5 %" in karte.text


@pytest.mark.parametrize("angaben", [
    dict(frage="zurueck", i0mode="offen", agenten=1000), dict(frage="zurueck", i0mode="offen", agenten=300, nlaeufe=100),
    dict(frage="zurueck", i0mode="offen", agenten=100, nlaeufe=100), dict(frage="gleich", ausgabe="endgroesse", wahrheit="bekannt"),
])
def test_gemessen_aber_nicht_zitiert_heisst_nicht_nicht_gemessen(angaben):
    karten = R.pruefplan(R.Eingaben(**angaben))
    offen = [k for k in karten if k.status == R.OFFEN]
    assert offen and not any(k.zitiert for k in offen)
    art, text = ev.verdict_plan(karten)
    assert art == "info" and text.startswith("**Hier nicht zitiert.**") and "nicht gemessen" not in text.lower()


def test_ungemessen_bleibt_nicht_gemessen():
    for angaben in (dict(frage="zurueck", i0mode="offen", agenten=1000, nlaeufe=100), dict(frage="zurueck", agenten=3000), dict(frage="raster", agenten=3000)):
        karten = R.pruefplan(R.Eingaben(**angaben))
        assert all(k.zitiert for k in karten) and ev.verdict_plan(karten)[1].startswith("**Nicht gemessen.**"), angaben


def test_quote_und_nicht_gemessen():
    art, text = plan(ausgabe="anteil", bereich="nahe1")
    assert art == "info" and text.startswith("**Kein Urteil, nur eine Quote.**") and "171 bis 175" in text
    art, text = plan(frage="raster", agenten=3000)
    assert art == "info" and text.startswith("**Nicht gemessen.**")


def test_ohne_effekt_heisst_nicht_gleich():
    """Bei dt = 0,01 liegen die Fassungen fast aufeinander: das Verdikt sagt trotzdem nicht „gleich“, sondern verlangt Toleranz und Äquivalenztest."""
    art, text = plan(frage="gleich", ausgabe="anteil", dt=0.01)
    assert art == "warning" and "auch ohne Effekt" in text and "„nicht verschieden“ belegt nicht „gleich“" in text
    karte = next(k for k in R.pruefplan(R.Eingaben(frage="gleich", ausgabe="anteil", dt=0.01)) if k.regel == "R5")
    assert "5,2 %" in karte.text and "Fehlalarm" in karte.text


def test_zusatz_wird_genannt_und_aendert_das_urteil_nicht():
    art, text = plan(frage="zurueck", agenten=300)
    assert art == "success" and "Außerdem: vor dem Test die Kennzahl" in text


def test_falsches_dauermodell():
    art, text = plan(frage="zurueck", agenten=100, dauer="offen", nlaeufe=100)
    assert art == "warning" and "Abdeckung auch unter der anderen" in text
    karten = R.pruefplan(R.Eingaben(frage="zurueck", agenten=100, dauer="offen", nlaeufe=100))
    r6 = next(k for k in karten if k.regel == "R6")
    assert r6.text.startswith("Gilt nur unter der angenommenen zufälligen Dauer")
    assert "0,893 / 0,817 / 0,721" in next(k for k in karten if k.regel == "R7").text


def test_frage_gleich_ohne_messung_ist_nicht_genuegt():
    for angaben, kopf in ((dict(frage="gleich", dauer="offen"), "Nicht gemessen"), (dict(frage="gleich", dt=0.1), "Nicht gemessen"),
                          (dict(frage="gleich", ausgabe="endgroesse", wahrheit="bekannt"), "Hier nicht zitiert")):
        art, text = plan(**angaben)
        assert art == "info" and kopf in text, angaben


# ------------------------------------------------------------------ Experiment 2


@pytest.mark.parametrize("paar,kennzahl,art,wort", [
    ("gleiche_endgroesse", "anteil", "success", "98,5 %"),
    ("gleiche_endgroesse", "endgroesse", "warning", "unter dem der Nullprobe (8,9 %)"),
    ("gleicher_anteil", "anteil", "warning", "trennt nicht"),
    ("gleicher_anteil", "endgroesse", "success", "ab n = 50"),
    ("nullprobe", "anteil", "info", "keine eigene Zahl"),
    ("nullprobe", "endgroesse", "warning", "8,9 %"),
    ("i0_gleich", "anteil", "info", "74,7 %"),
    ("i0_gleich", "endgroesse", "warning", "Ohne Effekt"),
])
def test_verdikt_tabelle_a(paar, kennzahl, art, wort):
    ist_art, satz = ev.verdict_paar("A", paar, kennzahl)
    assert ist_art == art and wort in satz


def test_verdikt_tabelle_b_und_beide_kennzahlen_sind_abgedeckt():
    assert ev.verdict_paar("B", "nullprobe", "anteil")[0] == "success"           # das Paar aus Tabelle A spielt in B keine Rolle
    art, satz = ev.verdict_paar("B", "gleiche_endgroesse", "endgroesse")
    assert art == "info" and "86,7 %" in satz and "schließen sich nicht aus" in satz
    assert set(ev.TABELLE_A) == {(p, k) for p in C.PAARE for k in C.AUSGABEN}
    assert set(ev.TABELLE_B) == set(C.AUSGABEN)


def test_tabellenzeilen():
    a = ev.tabelle_zeilen("A")
    assert [z["Paar gegen den Bezug"] for z in a] == [C.PAAR_TEXT[p] for p in C.PAARE]
    assert len(ev.tabelle_zeilen("B")) == 2


# ------------------------------------------------------------------ Experiment 3


def test_jedes_urteil_hat_eintrag_einheit_und_verdikt():
    assert set(ev.LAEUFE) == set(C.URTEILE)
    for urteil, e in ev.LAEUFE.items():
        art, text = ev.verdict_laeufe(urteil)
        assert art in ("info", "warning") and f"Einheit: {e.einheit}." in text
        assert e.einheit in C.EINHEITEN and len(e.x) == len(e.y) and e.bedingung
    assert ev.verdict_laeufe("raenge")[0] == "warning"
    assert "4800" in ev.verdict_laeufe("alle_phasen")[1]
