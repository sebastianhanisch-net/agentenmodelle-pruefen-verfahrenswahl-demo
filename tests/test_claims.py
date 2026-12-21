"""Aussagen der README: jede Zahl steht in einem Ausschnitt aus den Quell-READMEs oder ist hier aus dem Code gezählt.

Die Zitate selbst prüft test_zitate.py gegen die Nachbar-READMEs, die nachgerechneten Zahlen test_oracle_zahlen.py."""

import re

import apv_constants as C
import apv_evaluation as ev
import apv_protokoll as P
import apv_regeln as R
import apv_zitate as Z
from conftest import ROOT
from test_oracle_regeln import WERTE
from test_zitate import zahlen

README = (ROOT / "README.md").read_text(encoding="utf-8")


def geprueft() -> str:
    """README ohne Codeblöcke, Literatur (Jahr, Band, Seiten), Dateistruktur, Footer und Testzahl."""
    text = re.sub(r"```.*?```", "", README, flags=re.S)
    for titel in ("Literatur", "Dateistruktur"):
        text = re.sub(rf"\n## {titel}\n.*?(?=\n## )", "\n", text, flags=re.S)
    text = text.split("\n---\n")[0]
    return re.sub(r"Die Suite hat \d+ Tests\.", "", text)


def test_jede_zahl_der_readme_steht_in_einem_zitat_oder_ist_gezaehlt():
    quellen = zahlen(" ".join(Z.zitat(i) for i in Z.ids()))
    kombinationen = 1
    for werte in WERTE.values():
        kombinationen *= len(werte)
    gezaehlt = {f"{kombinationen:,}".replace(",", " "), "0", "1", "2", "3", "4", "5"}   # Kombinationen, Zählungen der Aufzählungen, I0 1 bis 5
    fehlt = zahlen(geprueft()) - quellen - gezaehlt
    assert not fehlt, sorted(fehlt)


def test_zaehlungen_des_aufbaus():
    assert len(R.REGELN) == 7 and "Sieben Regeln" in README
    assert len(P.FELDER) == 9 and "neun Feldern" in README
    assert len(C.FRAGEN) == 4 and "vier Fragen" in README
    assert len(ev.TABELLE_A) == 8


def test_footer_und_port():
    assert "--server.port 9664" in README
    assert "port" not in (ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8")  # die Cloud erwartet 8501


def test_genannte_testdateien_gibt_es():
    for name in re.findall(r"tests/[a-z_]+\.py", README):
        assert (ROOT / name).exists(), name
