"""Permalink (nur erlaubte Werte), Presets und Schnellstart. Alle Regler sind Auswahlfelder; die Demo würfelt nicht, deshalb gibt es keinen Zufalls-Seed."""

import math
from dataclasses import dataclass

import streamlit as st

import apv_constants as C


def wahr(text: str) -> bool:
    """Wahrheitswert aus der Adresszeile; alles andere als die bekannten Schreibweisen ist ein Fehler."""
    if text in ("True", "true", "1"):
        return True
    if text in ("False", "false", "0"):
        return False
    raise ValueError(text)


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: object
    default: object
    options: tuple


SETTING_SPECS = {
    "frage_radio": SettingSpec("frage", str, "regler", C.FRAGEN),
    "ausgabe_radio": SettingSpec("ausgabe", str, "endgroesse", C.AUSGABEN),
    "bereich_select": SettingSpec("bereich", str, "voll", C.BEREICHE),
    "agenten_radio": SettingSpec("n", int, 1000, C.AGENTEN),
    "dauer_radio": SettingSpec("dauer", str, "exp", C.DAUERN),
    "simulation_toggle": SettingSpec("sim", wahr, False, (False, True)),
    "anspruch_radio": SettingSpec("anspruch", str, "phase", C.ANSPRUECHE),
    "lage_radio": SettingSpec("lage", str, "nahe", C.LAGEN),
    "wahrheit_radio": SettingSpec("wahrheit", str, "unbekannt", C.WAHRHEITEN),
    "toleranz_radio": SettingSpec("toleranz", float, 0.05, C.TOLERANZEN),
    "dt_radio": SettingSpec("dt", float, 0.25, C.SCHRITTE),
    "i0mode_radio": SettingSpec("i0mode", str, "bekannt", C.I0MODI),
    "nlaeufe_radio": SettingSpec("nlaeufe", int, 20, C.LAEUFE_BEOB),
    "tab_radio": SettingSpec("tab", str, "A", C.TABELLEN),
    "paar_select": SettingSpec("paar", str, "gleiche_endgroesse", C.PAARE),
    "kennzahl2_radio": SettingSpec("k2", str, "endgroesse", C.AUSGABEN),
    "urteil_select": SettingSpec("urteil", str, "alle_phasen", C.URTEILE),
}
PRESET_KEYS = {
    "frage": "frage_radio", "ausgabe": "ausgabe_radio", "bereich": "bereich_select", "n": "agenten_radio", "dauer": "dauer_radio", "simulation": "simulation_toggle",
    "anspruch": "anspruch_radio", "lage": "lage_radio", "wahrheit": "wahrheit_radio", "toleranz": "toleranz_radio", "dt": "dt_radio", "i0mode": "i0mode_radio",
    "nlaeufe": "nlaeufe_radio", "tab": "tab_radio", "paar": "paar_select", "kennzahl2": "kennzahl2_radio", "urteil": "urteil_select",
}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def options(state_key):
    return list(SETTING_SPECS[state_key].options)


def einrasten(spec: SettingSpec, value):
    """Ein Wert aus der Adresszeile gilt nur, wenn er erlaubt ist; Zahlen rasten auf die nächste Option ein, alles andere fällt auf den Standard."""
    if spec.caster in (int, float):
        if not math.isfinite(value):
            return spec.default
        return min(spec.options, key=lambda o: (abs(o - value), o))
    return value if value in spec.options else spec.default


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                value = spec.caster(qp[spec.url_param])
            except (ValueError, TypeError, OverflowError):
                continue
            st.session_state[state_key] = einrasten(spec, value)
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt JEDEN Regler: ein Preset ohne Eintrag für einen Regler meint dessen Standardwert (wie `aktives_preset`)."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None (zustandslos; jeder Regler aus SETTING_SPECS zählt)."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )
