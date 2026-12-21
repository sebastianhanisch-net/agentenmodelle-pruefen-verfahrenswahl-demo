"""Die zitierten Zahlen: (1) jeder Ausschnitt in apv_baender.json steht wörtlich im README seiner Demo (Fettdruck und Zeilenumbrüche ausgenommen);
(2) jede Zahl in den Karten, Tabellen und Verdikten steht in den Ausschnitten, die dort als Beleg genannt sind.

Teil (1) braucht die Nachbarordner und wird übersprungen, wenn sie fehlen (in der CI dieses Repos)."""

import re

import pytest

import apv_evaluation as ev
import apv_regeln as R
import apv_zitate as Z
from conftest import ROOT
from test_oracle_regeln import alle_eingaben

ZAHL = re.compile(r"(?<![A-Za-zÄÖÜäöüß0-9,.])\d+(?:[  ]\d{3})*(?:,\d+)?")
# Zahlen, die kein Messwert sind: Zählungen der Aufzählung selbst oder aus dem Aufbau dieser Demo
ERLAUBT = {
    "1", "2", "3", "4", "5",   # Zahlenwerte der Regler und Aufzählungen (I0 1 bis 5, zwei Paare, R0 2)
}


def zahlen(text: str) -> set:
    return {z.replace(" ", " ") for z in ZAHL.findall(text)}


def als_zahl(z: str) -> float:
    return float(z.replace(" ", "").replace("\u00a0", "").replace(",", "."))


def readme(demo: str):
    pfad = ROOT.parent / Z.ordner(demo) / "README.md"
    return Z.normal(pfad.read_text(encoding="utf-8")) if pfad.exists() else None


@pytest.mark.parametrize("zid", Z.ids())
def test_ausschnitt_steht_woertlich_im_readme_der_quelle(zid):
    text = readme(Z.quelle_von(zid))
    if text is None:
        pytest.skip("Nachbarordner der Quelle nicht vorhanden")
    assert Z.normal(Z.zitat(zid)) in text, zid


def alle_karten():
    karten = {}
    for e in alle_eingaben():
        for k in R.pruefplan(R.Eingaben(**e)):
            karten.setdefault((k.zweig, k.text), k)
    return list(karten.values())


def pruefe(text: str, belege, wo: str):
    quelle = " ".join(Z.zitat(b) for b in belege)
    fehlt = zahlen(text) - zahlen(quelle) - ERLAUBT
    assert not fehlt, (wo, sorted(fehlt))


def test_jede_zahl_einer_karte_steht_in_ihren_belegen():
    for k in alle_karten():
        pruefe(" ".join((k.kurz, k.text, k.bedingung, k.gegenfall)), k.belege, k.zweig)


def test_jede_zahl_der_tabellen_und_urteile_steht_in_ihren_belegen():
    for schluessel, z in ev.TABELLE_A.items():
        pruefe(f"{z.kurz} {z.satz}", z.belege + ev.TABELLE_A_BELEGE, str(schluessel))
    for kennzahl, z in ev.TABELLE_B.items():
        pruefe(f"{z.kurz} {z.satz}", z.belege + ev.TABELLE_B_BELEGE, kennzahl)
    pruefe(ev.TABELLE_A_BEDINGUNG, ev.TABELLE_A_BELEGE + ("zw_std", "ra_standard"), "Bedingung A")
    pruefe(ev.TABELLE_B_BEDINGUNG, ev.TABELLE_B_BELEGE, "Bedingung B")
    for urteil, e in ev.LAEUFE.items():
        pruefe(f"{e.satz} {e.bedingung}", e.belege, urteil)
        # Beschriftungen und Balkenwerte der Abbildung als Zahlen vergleichen (24 und 24,0 sind dieselbe Zahl, „19 000“ ist 19000)
        belegt = {als_zahl(z) for z in zahlen(" ".join(Z.zitat(b) for b in e.belege))}
        x = {als_zahl(z) for stueck in e.x for z in zahlen(stueck)}
        fehlt = (x | {float(v) for v in e.y}) - belegt - {als_zahl(z) for z in ERLAUBT}
        assert not fehlt, (urteil, "Abbildung", sorted(fehlt))


def test_jeder_ausschnitt_wird_irgendwo_als_beleg_genannt():
    genannt = {b for k in alle_karten() for b in k.belege}
    for z in list(ev.TABELLE_A.values()) + list(ev.TABELLE_B.values()) + list(ev.LAEUFE.values()):
        genannt |= set(z.belege)
    genannt |= set(ev.TABELLE_A_BELEGE) | set(ev.TABELLE_B_BELEGE)
    assert genannt == set(Z.ids()), (sorted(set(Z.ids()) - genannt), sorted(genannt - set(Z.ids())))


def test_zahlen_der_tabelle_b_stehen_auch_im_satz():
    for zeile, kennzahl in zip(ev.tabelle_zeilen("B"), ("anteil", "endgroesse")):
        satz = ev.TABELLE_B[kennzahl].satz
        for spalte, wert in zeile.items():
            if spalte.startswith("Kennzahl"):
                continue
            for z in zahlen(wert):
                assert z in zahlen(satz) | zahlen(" ".join(Z.zitat(b) for b in ev.TABELLE_B[kennzahl].belege)), (kennzahl, z)
