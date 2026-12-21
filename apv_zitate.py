"""Zugriff auf apv_baender.json: wörtliche Ausschnitte aus den READMEs der vier Vorgänger-Demos, dazu die Links auf die Demos."""

import json
from functools import lru_cache
from pathlib import Path

PFAD = Path(__file__).with_name("apv_baender.json")


@lru_cache(maxsize=1)
def daten() -> dict:
    return json.loads(PFAD.read_text(encoding="utf-8"))


def normal(text: str) -> str:
    """Fettdruck entfernen und Leerraum zusammenziehen: so werden Ausschnitt und README verglichen."""
    return " ".join(text.replace("**", "").split())


def ids() -> tuple:
    return tuple(daten()["zitate"])


def zitat(zid: str) -> str:
    return daten()["zitate"][zid]["zitat"]


def quelle_von(zid: str) -> str:
    return daten()["zitate"][zid]["quelle"]


def titel(demo: str) -> str:
    return daten()["quellen"][demo]["titel"]


def ordner(demo: str) -> str:
    return daten()["quellen"][demo]["ordner"]


def link(demo: str) -> str:
    """Markdown-Link auf die laufende Demo."""
    return f"[{titel(demo)}](https://sebastianhanisch-{ordner(demo)}.streamlit.app/)"


def nachbar(name: str, text: str) -> str:
    """Markdown-Link auf eine Nachbar-Demo außerhalb der Reihe (Ordnername ohne „-demo“)."""
    return f"[{text}](https://sebastianhanisch-{name}-demo.streamlit.app/)"
