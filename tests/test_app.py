"""Rauchtest über Streamlits AppTest: Standardlauf, jeder Button, jede Auswahl jedes Reglers, Permalink, Protokoll und PDF."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import apv_constants as C
import apv_evaluation as ev
import apv_presets as P
import apv_protokoll as Prot
import apv_regeln as R
from conftest import FREIGABE, ROOT

APP = str(ROOT / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))
ARTEN = ("radio", "selectbox", "toggle")


def app(**query) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def regler(at, key):
    for art in ARTEN:
        try:
            return getattr(at.sidebar, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(key)


def meldungen(at) -> list:
    return [(art, m.value) for art in ("success", "warning", "info") for m in getattr(at, art)]


def test_standardlauf_zeigt_die_vier_verdikte():
    at = app()
    alle = meldungen(at)
    assert ("success", ev.verdict_plan(R.pruefplan(R.Eingaben()))[1]) in alle
    assert ("warning", ev.verdict_paar("A", "gleiche_endgroesse", "endgroesse")[1]) in alle
    assert ("info", ev.verdict_laeufe("alle_phasen")[1]) in alle
    assert ("warning", Prot.verdict_protokoll(Prot.LEER)[1]) in alle
    assert len(at.get("plotly_chart")) == 1 and len(at.dataframe) == 1
    ueberschriften = [s.value for s in at.subheader]
    assert [u for u in ueberschriften if u.startswith("🔬 Experiment")] and "🚧 Wo die Annahmen enden" in ueberschriften
    assert [e.label for e in at.expander if e.label.startswith("📐")]


def test_jedes_preset_zeigt_seine_verdikte():
    at = app()
    for name in C.PRESETS:
        at.sidebar.button(key=f"preset_{name}").click().run()
        assert not at.exception, (name, [str(e) for e in at.exception])
        s = {key: C.PRESETS[name].get(key, P.SETTING_SPECS[state].default) for key, state in P.PRESET_KEYS.items()}
        e = R.Eingaben(s["frage"], s["ausgabe"], s["bereich"], s["n"], s["dauer"], s["simulation"], s["anspruch"], s["lage"], s["wahrheit"], s["toleranz"], s["dt"], s["i0mode"],
                       s["nlaeufe"])
        alle = meldungen(at)
        for art, text in (ev.verdict_plan(R.pruefplan(e)), ev.verdict_paar(s["tab"], s["paar"], s["kennzahl2"]), ev.verdict_laeufe(s["urteil"])):
            assert (art, text) in alle, (name, text)


def test_jede_auswahl_jedes_reglers():
    at = app()
    for state_key in P.SETTING_SPECS:
        start = FREIGABE.get(state_key, next(iter(C.PRESETS)))       # ein Preset, in dem der Regler nicht gesperrt ist
        at.sidebar.button(key=f"preset_{start}").click().run()
        assert not regler(at, state_key).disabled, state_key
        for wert in P.options(state_key):
            regler(at, state_key).set_value(wert).run()
            assert not at.exception, (state_key, wert, [str(e) for e in at.exception])
            assert regler(at, state_key).value == wert, (state_key, wert)


@pytest.mark.parametrize("frage", C.FRAGEN)
def test_jede_frage_bei_kleiner_und_grosser_agentenzahl_und_offener_dauer(frage):
    at = app(frage=frage)
    for agenten, dauer in ((100, "exp"), (3000, "exp"), (100, "offen")):
        at.sidebar.radio(key="agenten_radio").set_value(agenten)
        at.sidebar.radio(key="dauer_radio").set_value(dauer)
        at.run()
        assert not at.exception, [str(e) for e in at.exception]
        e = R.Eingaben(frage=frage, agenten=agenten, dauer=dauer)
        assert ev.verdict_plan(R.pruefplan(e)) in meldungen(at), (frage, agenten, dauer)


def test_permalink_wird_uebernommen_und_unsinn_faellt_auf_den_standard():
    at = app(frage="raster", anspruch="raenge", n="1000", urteil="raenge", sim="1", tab="B", k2="anteil", dt="0.1")
    assert at.sidebar.radio(key="frage_radio").value == "raster" and at.sidebar.selectbox(key="urteil_select").value == "raenge"
    assert at.sidebar.toggle(key="simulation_toggle").value is True and at.sidebar.radio(key="dt_radio").value == 0.1
    at = app(frage="x", n="abc", dt="nan", sim="vielleicht", paar="../..", toleranz="1e400")
    assert at.sidebar.radio(key="frage_radio").value == "regler" and at.sidebar.radio(key="agenten_radio").value == 1000
    assert at.sidebar.radio(key="dt_radio").value == 0.25 and at.sidebar.radio(key="toleranz_radio").value == 0.05


def test_gesperrte_regler():
    at = app()
    assert at.sidebar.radio(key="anspruch_radio").disabled and at.sidebar.radio(key="dt_radio").disabled and not at.sidebar.selectbox(key="bereich_select").disabled
    at = app(frage="gleich")
    assert not at.sidebar.radio(key="dt_radio").disabled and at.sidebar.radio(key="toleranz_radio").disabled   # Ausgabe ist die Endgröße
    at = app(frage="gleich", ausgabe="anteil")
    assert not at.sidebar.radio(key="toleranz_radio").disabled
    at = app(tab="B")
    assert at.sidebar.selectbox(key="paar_select").disabled


def test_protokoll_uebernehmen_ausfuellen_leeren():
    at = app(frage="raster")
    at.button[[b.label for b in at.button].index("📋 Aus dem Fragebogen übernehmen")].click().run()
    assert not at.exception
    assert at.text_input(key="p_laeufe").value == "100" and at.selectbox(key="p_einheit").value == "Läufe je Zelle"
    assert any(art == "warning" and "Zufall" in text and "Vergleich" in text for art, text in meldungen(at))
    at.selectbox(key="p_vergleich").set_value("exakt")
    at.text_input(key="p_zufall").set_value("Zufalls-Seeds 1 bis 100 und 101 bis 200")
    at.checkbox(key="p_getrennt").check()
    at.multiselect(key="p_gegenprobe").select(C.GEGENPROBEN[0])
    at.text_area(key="p_grenzen").set_value("nur das Standardraster")
    at.run()
    assert not at.exception
    assert any(art == "info" and text.startswith("**Ausgefüllt.**") for art, text in meldungen(at))
    at.button[[b.label for b in at.button].index("🧹 Felder leeren")].click().run()
    assert at.text_input(key="p_laeufe").value == "" and at.text_area(key="p_grenzen").value == ""


def test_toleranzfeld_erscheint_nur_bei_gleichheitsfrage():
    at = app()
    assert at.text_input(key="p_toleranz_entfaellt").value == Prot.ENTFAELLT and at.text_input(key="p_toleranz_entfaellt").disabled
    at.checkbox(key="p_gleichheit").check().run()
    assert not at.exception and at.text_input(key="p_toleranz").value == ""


def test_pdf_wird_erst_auf_klick_erzeugt_und_verfaellt_nach_einer_aenderung():
    at = app()
    assert not at.get("download_button")
    at.button[[b.label for b in at.button].index("📄 PDF erstellen")].click().run()
    assert not at.exception and at.get("download_button")
    assert at.session_state["pdf"][1].startswith(b"%PDF")
    at.sidebar.radio(key="frage_radio").set_value("raster").run()
    assert not at.get("download_button")


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_pdf_fuer_jedes_preset(name):
    """Sonderzeichen in Karten und Verdikten dürfen den PDF-Export nicht brechen."""
    from apv_pdf_export import erzeuge_pdf, latin1

    s = {key: C.PRESETS[name].get(key, P.SETTING_SPECS[state].default) for key, state in P.PRESET_KEYS.items()}
    karten = R.pruefplan(R.Eingaben(s["frage"], s["ausgabe"], s["bereich"], s["n"], s["dauer"], s["simulation"], s["anspruch"], s["lage"], s["wahrheit"], s["toleranz"], s["dt"],
                                    s["i0mode"], s["nlaeufe"]))
    texte = [ev.verdict_plan(karten)[1], ev.verdict_paar(s["tab"], s["paar"], s["kennzahl2"])[1], ev.verdict_laeufe(s["urteil"])[1]]
    texte += [t for k in karten for t in (k.titel, k.text, k.bedingung, k.gegenfall)]
    assert all("?" not in latin1(t).replace("?", "", t.count("?")) for t in texte), "ein Zeichen wurde durch ? ersetzt"
    pdf = erzeuge_pdf(C.FRAGE_TEXT[s["frage"]], texte[0], karten, [("E2", texte[1]), ("E3", texte[2])], Prot.protokoll_zeilen(Prot.LEER), Prot.verdict_protokoll(Prot.LEER)[1])
    assert pdf.startswith(b"%PDF")
