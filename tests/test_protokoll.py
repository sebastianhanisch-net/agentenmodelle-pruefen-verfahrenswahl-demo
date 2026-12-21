"""Das Prüfprotokoll: Lücken, Vorschlag aus dem Fragebogen, Zeilen für Anzeige und PDF."""

import pytest

import apv_constants as C
import apv_protokoll as P
import apv_regeln as R

VOLL = dict(P.LEER, p_frage="f", p_kennzahl="k", p_vergleich="exakt", p_bedingungen="N = 1000", p_laeufe="100", p_einheit="Läufe je Zelle",
            p_zufall="1 und 2", p_getrennt=True, p_gegenprobe=[C.GEGENPROBEN[0]], p_grenzen="nur dieses Raster")


def test_ausgefuellt_heisst_nicht_bestanden():
    art, text = P.verdict_protokoll(VOLL)
    assert art == "info" and text.startswith("**Ausgefüllt.**") and "bestanden" not in text.lower()


def test_leeres_protokoll_nennt_alle_pflichtfelder():
    assert P.luecken(P.LEER) == ["Frage", "Kennzahl", "Vergleich", "Bedingungen", "Läufe mit Einheit", "Zufall", "Gegenprobe", "Grenzen"]
    art, text = P.verdict_protokoll(P.LEER)
    assert art == "warning" and text.startswith("**Lücken:**")


@pytest.mark.parametrize("feld,leer,name", [
    ("p_frage", "  ", "Frage"), ("p_kennzahl", "", "Kennzahl"), ("p_vergleich", "", "Vergleich"), ("p_bedingungen", "", "Bedingungen"),
    ("p_laeufe", "viele", "Läufe mit Einheit"), ("p_einheit", "", "Läufe mit Einheit"), ("p_zufall", "", "Zufall"),
    ("p_getrennt", False, "Zufall (Abstimmen und Messen nicht getrennt)"), ("p_gegenprobe", [], "Gegenprobe"), ("p_grenzen", "", "Grenzen"),
])
def test_jede_einzelne_luecke_wird_genannt(feld, leer, name):
    assert P.luecken(dict(VOLL, **{feld: leer})) == [name]


def test_toleranz_nur_bei_gleichheitsfrage():
    assert P.luecken(dict(VOLL, p_gleichheit=True)) == ["Toleranz (eine Gleichheitsfrage braucht eine Zahl)"]
    assert P.luecken(dict(VOLL, p_gleichheit=True, p_toleranz="klein")) != []
    assert P.luecken(dict(VOLL, p_gleichheit=True, p_toleranz="0,05")) == []
    assert P.luecken(dict(VOLL, p_toleranz="")) == []


def test_zeilen_fuer_pdf_und_anzeige():
    zeilen = dict(P.protokoll_zeilen(VOLL))
    assert list(zeilen) == [P.NAMEN[f] for f in P.FELDER]
    assert zeilen["Toleranz"] == P.ENTFAELLT and zeilen["Läufe mit Einheit"] == "100 Läufe je Zelle"
    assert zeilen["Zufall"].endswith("Abstimmen und Messen getrennt")
    mit = dict(P.protokoll_zeilen(dict(VOLL, p_gleichheit=True, p_toleranz="0,02")))
    assert mit["Toleranz"] == "0,02"
    assert dict(P.protokoll_zeilen(P.LEER))["Frage"] == "-"


def test_vorschlag_laesst_zufall_gegenprobe_und_grenzen_leer():
    for frage in C.FRAGEN:
        e = R.Eingaben(frage=frage)
        f = P.vorschlag(e, R.pruefplan(e))
        assert set(f) == set(P.LEER)
        assert not f["p_zufall"] and not f["p_gegenprobe"] and not f["p_grenzen"] and f["p_frage"] == C.FRAGE_TEXT[frage]
        assert f["p_vergleich"] in C.VERGLEICHE and f["p_einheit"] in C.EINHEITEN
        assert "Zufall" in P.luecken(f) and "Gegenprobe" in P.luecken(f)


@pytest.mark.parametrize("angaben,laeufe,einheit", [
    (dict(frage="raster"), "100", "Läufe je Zelle"),
    (dict(frage="raster", anspruch="alle_phasen"), "4800", "Läufe je Zelle"),
    (dict(frage="raster", lage="weit"), "20", "Läufe je Zelle"),
    (dict(frage="gleich", ausgabe="anteil", wahrheit="bekannt"), "650", "Läufe auf der Messseite"),
    (dict(frage="gleich", ausgabe="anteil", wahrheit="bekannt", toleranz=0.02), "4100 bis 5500", "Läufe auf der Messseite"),
    (dict(frage="gleich", ausgabe="endgroesse"), "1000", "Läufe je Seite"),
    (dict(frage="raster", agenten=3000), "", ""),
    (dict(frage="raster", anspruch="raenge"), "", ""),
])
def test_vorschlag_uebernimmt_nur_gemessene_laeufezahlen(angaben, laeufe, einheit):
    e = R.Eingaben(**angaben)
    f = P.vorschlag(e, R.pruefplan(e))
    assert (f["p_laeufe"], f["p_einheit"]) == (laeufe, einheit)


def test_vorschlag_beim_raster_laesst_den_vergleich_offen():
    e = R.Eingaben(frage="raster")
    assert P.vorschlag(e, R.pruefplan(e))["p_vergleich"] == ""          # der Fragebogen fragt beim Raster nicht nach einer exakten Zahl


def test_vorschlag_gleichheit_bringt_die_toleranz():
    e = R.Eingaben(frage="gleich", ausgabe="anteil", toleranz=0.02, dt=0.1)
    f = P.vorschlag(e, R.pruefplan(e))
    assert f["p_gleichheit"] and f["p_toleranz"] == "0,02" and "Schrittweite 0,1" in f["p_bedingungen"]
    e = R.Eingaben(frage="gleich", ausgabe="endgroesse")
    assert P.vorschlag(e, R.pruefplan(e))["p_toleranz"] == "0,005"
