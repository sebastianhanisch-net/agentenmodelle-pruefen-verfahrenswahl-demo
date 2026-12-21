"""Layout (DEMO-PLAYBOOK §2): fester Kopf, Schnellstart oben in der Seitenleiste, aktives Preset hervorgehoben.

Die Hervorhebung ist zustandslos (`aktives_preset` vergleicht jeden Regler aus SETTING_SPECS mit dem Preset). Der Test unten stellt
sicher, dass wirklich JEDER Regler der Seitenleiste dort steht: sonst bliebe das Preset trotz Änderung markiert."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import apv_constants as C
import apv_presets as P
from conftest import FREIGABE

APP = str(Path(__file__).resolve().parent.parent / "app.py")
REGLER_ARTEN = ("slider", "number_input", "select_slider", "selectbox", "radio", "toggle", "checkbox", "text_input")


def _app(**query) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=180)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _typen(at) -> dict:
    """Button-Typ je Preset-Name (die Preset-Buttons der Seitenleiste)."""
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def _regler(at, key):
    for art in REGLER_ARTEN:
        try:
            return getattr(at.sidebar, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(f"Regler {key} steht nicht in der Seitenleiste")


def anderer(spec, wert):
    """Ein erlaubter Wert, der vom aktuellen abweicht."""
    return next(o for o in spec.options if o != wert)


def test_presets_stehen_in_der_seitenleiste_und_nicht_im_hauptbereich():
    at = _app()
    assert [b.label for b in at.sidebar.button][: len(C.PRESETS)] == list(C.PRESETS)  # die ersten Buttons der Seitenleiste
    assert not [b for b in at.main.button if b.label in C.PRESETS]


def test_titel_steht_im_festen_kopf():
    at = _app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))  # das Stylesheet setzt an der Klasse des Containers an
    assert at.title[0].value


def test_beim_start_ist_genau_das_standard_preset_hervorgehoben():
    typen = _typen(_app())
    assert [name for name, typ in typen.items() if typ == "primary"] == [next(iter(C.PRESETS))]


def test_angeklicktes_preset_ist_hervorgehoben_und_bleibt_es_im_naechsten_lauf():
    at = _app()
    for name in C.PRESETS:
        at.sidebar.button(key=f"preset_{name}").click().run()
        assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]
        at.run()
        assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]


def test_jeder_regler_der_seitenleiste_steht_in_setting_specs():
    at = _app()
    schluessel = {w.key for art in REGLER_ARTEN for w in getattr(at.sidebar, art) if w.key}
    fehlt = schluessel - set(P.SETTING_SPECS)
    assert not fehlt, f"Regler {sorted(fehlt)} fehlen in SETTING_SPECS: ihre Änderung hebt das aktive Preset nicht auf"


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_ein_preset_setzt_jeden_regler_auch_den_ohne_eintrag(name):
    """Ein Preset ohne Eintrag für einen Regler meint dessen Standardwert (wie `aktives_preset`): alle Regler vorher über die Adresszeile verstellen
    (das geht auch für gesperrte), dann anklicken; danach muss jeder Regler den Wert des Presets bzw. den Standard haben und das Preset markiert sein."""
    verstellt = {spec.url_param: str(anderer(spec, spec.default)) for spec in P.SETTING_SPECS.values()}
    at = _app(**verstellt)
    for state_key, spec in P.SETTING_SPECS.items():
        assert _regler(at, state_key).value != spec.default, state_key
    assert "primary" not in _typen(at).values()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    preset_key_of = {state_key: key for key, state_key in P.PRESET_KEYS.items()}
    for state_key, spec in P.SETTING_SPECS.items():
        erwartet = C.PRESETS[name].get(preset_key_of.get(state_key), spec.default)
        assert _regler(at, state_key).value == erwartet, (name, state_key)
    assert _typen(at)[name] == "primary"


def test_jede_aenderung_eines_reglers_hebt_die_hervorhebung_auf():
    at = _app()
    for state_key, spec in P.SETTING_SPECS.items():
        start = FREIGABE.get(state_key, next(iter(C.PRESETS)))       # ein Preset, in dem der Regler nicht gesperrt ist
        at.sidebar.button(key=f"preset_{start}").click().run()
        assert _typen(at)[start] == "primary", state_key
        regler = _regler(at, state_key)
        assert not regler.disabled, state_key
        regler.set_value(anderer(spec, regler.value)).run()
        assert not at.exception
        assert _typen(at)[start] == "secondary", state_key
    # erneutes Anklicken markiert wieder
    name = next(iter(C.PRESETS))
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert _typen(at)[name] == "primary"
