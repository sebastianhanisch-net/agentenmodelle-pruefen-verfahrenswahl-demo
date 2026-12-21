"""Orakel für die Regeln: eine zweite, von Hand geschriebene Entscheidungstabelle gegen die Regelfunktionen, über ALLE Eingaben des Fragebogens.

Die Tabelle unten ist anders aufgebaut als apv_regeln (Zeilen mit erlaubten Werten, die erste passende Zeile gilt) und nennt zu jedem Zweig auch das Urteil."""

from itertools import product

import pytest

import apv_constants as C
import apv_regeln as R

WERTE = {
    "frage": C.FRAGEN, "ausgabe": C.AUSGABEN, "bereich": C.BEREICHE, "agenten": C.AGENTEN, "dauer": C.DAUERN, "simulation": (False, True),
    "anspruch": C.ANSPRUECHE, "lage": C.LAGEN, "wahrheit": C.WAHRHEITEN, "toleranz": C.TOLERANZEN, "dt": C.SCHRITTE, "i0mode": C.I0MODI, "nlaeufe": C.LAEUFE_BEOB,
}
EXP = ["exp"]
G, D, Q, O, Z = "genuegt", "dazu", "quote", "offen", "zusatz"
TABELLEN = {
    "R1": (dict(frage=["regler"]), [
        (dict(dauer=["offen"]), "r1_dauer", O),
        (dict(agenten=[3000]), "r1_agenten", O),
        (dict(bereich=["anderer"]), "r1_bereich", O),
        (dict(simulation=[True]), "r1_simulation", O),
        (dict(ausgabe=["endgroesse"], bereich=["voll"]), "r1_end_voll", G),
        (dict(ausgabe=["anteil"], bereich=["voll"]), "r1_anteil_voll", D),
        (dict(ausgabe=["endgroesse"], bereich=["hoch"]), "r1_end_hoch", Q),
        (dict(ausgabe=["anteil"], bereich=["hoch"]), "r1_anteil_hoch", G),
        (dict(ausgabe=["endgroesse"], bereich=["nahe1"]), "r1_end_nahe1", Q),
        (dict(ausgabe=["anteil"], bereich=["nahe1"]), "r1_anteil_nahe1", Q),
    ]),
    "R2": (dict(frage=["regler"], simulation=[True]), [
        (dict(dauer=EXP, ausgabe=["anteil"], bereich=["voll"], agenten=[100, 300, 1000]), "r2_abzug", Z),
        (dict(dauer=EXP, ausgabe=["endgroesse"], bereich=["voll"], agenten=[100, 300, 1000]), "r2_end", Z),
        (dict(), "r2_offen", O),
    ]),
    "R3": (dict(frage=["raster"]), [
        (dict(dauer=["offen"]), "r3_offen", O),
        (dict(agenten=[100, 300, 3000]), "r3_offen", O),
        (dict(lage=["weit"], anspruch=["raenge"]), "r3_weit_raenge", O),
        (dict(lage=["weit"]), "r3_weit", G),
        (dict(anspruch=["phase"]), "r3_phase", G),
        (dict(anspruch=["alle_phasen"]), "r3_alle", D),
        (dict(anspruch=["raenge"]), "r3_raenge", D),
    ]),
    "R4": (dict(frage=["gleich", "zurueck"]), [(dict(), "r4", Z)]),
    "R5": (dict(frage=["gleich"]), [
        (dict(dauer=["offen"]), "r5_offen", O),
        (dict(agenten=[100, 300, 3000]), "r5_offen", O),
        (dict(dt=[0.01], ausgabe=["anteil"]), "r5_ohne", D),
        (dict(dt=[0.1, 0.01]), "r5_offen_dt", O),
        (dict(ausgabe=["anteil"], wahrheit=["bekannt"]), "r5_wahrheit", D),
        (dict(ausgabe=["anteil"]), "r5_zwei", D),
        (dict(wahrheit=["bekannt"]), "r5_end_wahrheit", O),
        (dict(), "r5_end", D),
    ]),
    "R6": (dict(frage=["zurueck"]), [
        (dict(agenten=[3000]), "r6_offen_n", O),
        (dict(i0mode=["bekannt"], agenten=[300]), "r6_bekannt_300", G),
        (dict(i0mode=["bekannt"], agenten=[1000], nlaeufe=[20]), "r6_bekannt_1000", G),
        (dict(i0mode=["bekannt"], agenten=[1000]), "r6_offen_n100", O),
        (dict(i0mode=["bekannt"]), "r6_bekannt_100", Q),
        (dict(nlaeufe=[100]), "r6_offen_n100", O),
        (dict(agenten=[300]), "r6_offen_300", D),
        (dict(agenten=[100]), "r6_offen_100", Q),
        (dict(), "r6_offen_1000", O),
    ]),
    "R7": (dict(frage=["zurueck"], dauer=["offen"]), [
        (dict(agenten=[300, 1000, 3000]), "r7_offen", O),
        (dict(nlaeufe=[100]), "r7_n100", D),
        (dict(), "r7_n20", D),
    ]),
}


def passt(bedingung: dict, e: dict) -> bool:
    return all(e[name] in erlaubt for name, erlaubt in bedingung.items())


def erwartet(e: dict) -> list:
    out = []
    for regel, (wann, zeilen) in TABELLEN.items():
        if passt(wann, e):
            zweig, status = next((z, s) for bedingung, z, s in zeilen if passt(bedingung, e))
            out.append((regel, zweig, status))
    return out


def alle_eingaben():
    namen = list(WERTE)
    for kombi in product(*(WERTE[n] for n in namen)):
        yield dict(zip(namen, kombi))


def test_alle_eingaben_wie_in_der_entscheidungstabelle_und_jeder_zweig_wird_erreicht():
    erreicht, n = set(), 0
    for e in alle_eingaben():
        karten = R.pruefplan(R.Eingaben(**e))
        ist = [(k.regel, k.zweig, k.status) for k in karten]
        assert ist == erwartet(e), e
        erreicht |= {z for _, z, _ in ist}
        n += 1
    assert n == 147_456
    assert erreicht == set(R.ZWEIGE)


@pytest.mark.parametrize("status,stufe", [
    ([G], G), ([Q], Q), ([O], O), ([D], D), ([G, Q], Q), ([Q, O], O), ([O, D], D), ([G, D, Q], D), ([Z], O), ([Z, G], G),
])
def test_gesamturteil_reihenfolge(status, stufe):
    karten = [R.Karte("R0", "t", "z", s, "k", "x", "b", "g", "faktor", ()) for s in status]
    assert R.gesamturteil(karten) == stufe
