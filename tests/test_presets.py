"""Presets und Permalink: nur erlaubte Werte, jedes Preset ergibt die erwarteten Zweige und Verdikte."""

import math

import pytest

import apv_constants as C
import apv_evaluation as ev
import apv_presets as P
import apv_regeln as R

FRAGEBOGEN = ("frage", "ausgabe", "bereich", "agenten", "dauer", "simulation", "anspruch", "lage", "wahrheit", "toleranz", "dt", "i0mode", "nlaeufe")


def einstellungen(name: str) -> dict:
    preset = C.PRESETS[name]
    return {key: preset.get(key, P.SETTING_SPECS[state].default) for key, state in P.PRESET_KEYS.items()}


def eingaben(name: str) -> R.Eingaben:
    s = einstellungen(name)
    return R.Eingaben(**{f: s["n" if f == "agenten" else f] for f in FRAGEBOGEN})


# Name -> (Zweige in Experiment 1, Art des Plan-Verdikts, Art Experiment 2, Eintrag Experiment 3)
ERWARTET = {
    "Standardfall: eine Zeile genügt": (["r1_end_voll"], "success", "warning", "alle_phasen"),
    "Ausbruchsanteil: eine Zeile genügt nicht": (["r1_anteil_voll"], "warning", "warning", "alle_phasen"),
    "Die Auswertung würfelt selbst": (["r1_simulation", "r2_abzug"], "info", "warning", "alle_phasen"),
    "Großes R0: Zeile genügt wieder": (["r1_anteil_hoch"], "success", "warning", "alle_phasen"),
    "R0 nahe 1: nur eine Quote": (["r1_anteil_nahe1"], "info", "warning", "alle_phasen"),
    "Raster: alle Phasen": (["r3_alle"], "warning", "warning", "alle_phasen"),
    "Raster weit von der Grenze": (["r3_weit"], "success", "warning", "weit"),
    "Zwei Umsetzungen: gleich?": (["r4", "r5_zwei"], "warning", "success", "verschieden"),
    "Ohne Effekt: feine Schritte": (["r4", "r5_ohne"], "warning", "warning", "gleich_wahrheit"),
    "Zurückrechnen: I0 offen": (["r4", "r6_offen_300"], "warning", "warning", "abc"),
    "Falsches Dauermodell": (["r4", "r6_bekannt_100", "r7_n100"], "warning", "warning", "alle_phasen"),
    "Außerhalb der Messungen": (["r3_offen"], "info", "warning", "alle_phasen"),
}


def test_jedes_preset_hat_eine_erwartung_und_hilfetext():
    assert list(ERWARTET) == list(C.PRESETS) == list(C.PRESET_HELP)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_preset_werte_sind_erlaubt(name):
    for key, wert in C.PRESETS[name].items():
        assert wert in P.options(P.PRESET_KEYS[key]), (name, key, wert)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_preset_ergibt_die_erwarteten_zweige_und_verdikte(name):
    zweige, art_plan, art_paar, urteil = ERWARTET[name]
    karten = R.pruefplan(eingaben(name))
    assert [k.zweig for k in karten] == zweige
    assert ev.verdict_plan(karten)[0] == art_plan
    s = einstellungen(name)
    assert ev.verdict_paar(s["tab"], s["paar"], s["kennzahl2"])[0] == art_paar
    assert s["urteil"] == urteil


def test_presets_sind_paarweise_verschieden():
    bilder = [tuple(sorted(einstellungen(n).items())) for n in C.PRESETS]
    assert len(set(bilder)) == len(bilder)


def test_standardpreset_ist_die_grundeinstellung():
    assert C.PRESETS["Standardfall: eine Zeile genügt"] == {}
    assert R.Eingaben() == eingaben("Standardfall: eine Zeile genügt")


def test_settings_haben_gueltige_standardwerte_und_eindeutige_url_namen():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)
    urls = [s.url_param for s in P.SETTING_SPECS.values()]
    assert len(urls) == len(set(urls))
    for spec in P.SETTING_SPECS.values():
        assert spec.default in spec.options


def test_einrasten():
    n = P.SETTING_SPECS["agenten_radio"]
    assert P.einrasten(n, 90) == 100 and P.einrasten(n, 10**9) == 3000 and P.einrasten(n, 650) == 300
    dt = P.SETTING_SPECS["dt_radio"]
    assert P.einrasten(dt, 0.2) == 0.25 and P.einrasten(dt, math.nan) == 0.25 and P.einrasten(dt, math.inf) == 0.25
    frage = P.SETTING_SPECS["frage_radio"]
    assert P.einrasten(frage, "raster") == "raster" and P.einrasten(frage, "<script>") == "regler"


@pytest.mark.parametrize("text,wert", [("True", True), ("true", True), ("1", True), ("False", False), ("0", False)])
def test_wahr(text, wert):
    assert P.wahr(text) is wert


def test_wahr_lehnt_anderes_ab():
    with pytest.raises(ValueError):
        P.wahr("ja")
