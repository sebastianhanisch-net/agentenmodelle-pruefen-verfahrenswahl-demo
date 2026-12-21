"""Orakel für zitierte Zahlen: ein eigener Rechenweg ohne Simulation und ohne die Module der Vorgänger-Demos.

Sprungkette des Modells (gut durchmischt, exponentielle Dauer 1, Ansteckungsrate R0/N je Paar): Bei s Anfälligen ist das nächste Ereignis mit Wahrscheinlichkeit
p = (R0 s/N) / (R0 s/N + 1) eine Ansteckung und sonst eine Genesung, unabhängig von der Zahl i der Infizierten. Daraus folgt die exakte Verteilung der Endgröße.
Dazu die Binomialformeln der Tests und die Grenzwertgleichung der synchronen Fassung."""

import math
from functools import lru_cache

import pytest


@lru_cache(maxsize=None)
def endgroesse(n: int, r0: float, i0: int) -> tuple:
    """dist[z] = P(Endgröße z), z einschließlich der I0."""
    dist = [0.0] * (n + 1)
    rein = [0.0] * (i0 + 1)
    rein[i0] = 1.0
    for k in range(n - i0 + 1):               # k Ansteckungen sind geschehen
        s = n - i0 - k
        p = (r0 * s / n) / (r0 * s / n + 1.0)
        q = 1.0 - p
        hoch = 0.0
        weiter = [0.0] * (len(rein) + 1)
        for i in range(len(rein) - 1, 0, -1):     # mit i Infizierten auf dieser Stufe: angekommen oder nach Genesung von i+1
            hoch = rein[i] + q * hoch
            weiter[i + 1] = p * hoch
        dist[i0 + k] += q * hoch                  # von i = 1 aus genesen: Ende
        rein = weiter
    return tuple(dist)


def kennzahlen(n, r0, i0, theta=0.10):
    dist = endgroesse(n, r0, i0)
    ab = math.ceil(theta * n)
    anteil = sum(dist[ab:])
    ende = sum(z * dist[z] for z in range(ab, n + 1)) / anteil / n
    return anteil, ende


def test_verteilung_ist_wahrscheinlichkeit_und_stimmt_bei_drei_agenten_mit_der_handrechnung():
    # N = 3, I0 = 1, R0 = 3: erste Ansteckung p1 = 2/(2+1) = 2/3, zweite p2 = 1/(1+1) = 1/2.
    # Z = 1: Genesung zuerst (1/3). Z = 3: beide Ansteckungen, bevor niemand mehr infiziert ist.
    # Nach der ersten Ansteckung (i = 2, s = 1): sofort 1/2, oder Genesung (i = 1) und dann 1/2: zusammen 3/4.
    dist = endgroesse(3, 3.0, 1)
    assert dist == pytest.approx((0.0, 1 / 3, 2 / 3 * 1 / 4, 2 / 3 * 3 / 4))
    for args in ((100, 2.0, 1), (300, 1.4181, 2), (1000, 2.4, 5)):
        assert sum(endgroesse(*args)) == pytest.approx(1.0, abs=1e-12)


def test_i0_eins_und_zwei_gleiche_endgroesse_aber_verschiedene_anteile():
    a1, e1 = kennzahlen(1000, 2.0, 1)
    a2, e2 = kennzahlen(1000, 2.0, 2)
    assert f"{a1:.3f}" == "0.498" and f"{100 * a2:.1f}" == "74.7"      # Zelle „I0 = 1 gegen I0 = 2“ in Experiment 2
    assert e1 == pytest.approx(e2, abs=1e-9)


def test_paare_aus_experiment_zwei_treffen_die_gemeinte_gleichheit():
    anteil_bezug, ende_bezug = kennzahlen(300, 2.0, 1)
    assert kennzahlen(300, 1.9986, 3)[1] == pytest.approx(ende_bezug, abs=5e-5)      # gleiche Endgröße im Ausbruch (I0 = 3)
    assert kennzahlen(300, 1.9986, 3)[0] == pytest.approx(0.8660, abs=5e-5)
    assert kennzahlen(300, 1.4181, 2)[0] == pytest.approx(anteil_bezug, abs=5e-5)    # gleicher Ausbruchsanteil (I0 = 2)
    assert abs(kennzahlen(300, 1.4181, 2)[1] - ende_bezug) > 0.25


# ------------------------------------------------------------------ Raster: Phasen aus r Läufen


def p_mindestens(n: int, p: float, k: int) -> float:
    """P(Binomial(n, p) >= k), in Logarithmen gerechnet."""
    basis = math.lgamma(n + 1)
    lp, lq = math.log(p), math.log1p(-p)
    return math.fsum(math.exp(basis - math.lgamma(j + 1) - math.lgamma(n - j + 1) + j * lp + (n - j) * lq) for j in range(k, n + 1))


def falsch_je_zelle(p: float, r: int) -> float:
    """Wahrscheinlichkeit, dass die aus r Läufen geschätzte Phase (Anteil >= 0,5) falsch ist."""
    oben = p_mindestens(r, p, math.ceil(r / 2))
    return 1.0 - oben if p >= 0.5 else oben


@pytest.fixture(scope="module")
def raster():
    return [kennzahlen(1000, r0, i0)[0] for r0 in (1.2, 1.5, 1.8, 2.1, 2.4) for i0 in (1, 2, 3, 4, 5)]


def test_raster_erwartete_falsche_zellen(raster):
    for r, zahl in ((5, 3.79), (20, 2.29), (100, 1.18), (500, 0.49), (2000, 0.17), (5000, 0.046)):
        assert sum(falsch_je_zelle(p, r) for p in raster) == pytest.approx(zahl, abs=0.006 if zahl > 0.1 else 0.0006), r
    assert 1 - sum(falsch_je_zelle(p, 100) for p in raster) / 25 == pytest.approx(0.95, abs=0.005)   # „im Mittel 95 % der Zellen richtig“


def test_raster_alle_phasen_richtig(raster):
    def alle(r):
        return math.prod(1.0 - falsch_je_zelle(p, r) for p in raster)

    for r, prozent in ((5, 0.9), (20, 5.9), (100, 25.0), (500, 57.0), (2000, 84.0), (5000, 95.0)):
        assert 100 * alle(r) == pytest.approx(prozent, abs=0.6 if prozent > 10 else 0.06), r
    assert alle(4700) < 0.95 <= alle(4800)


def test_raster_weit_von_der_grenze():
    zellen = [kennzahlen(1000, r0, i0)[0] for r0 in (1.1, 3.0) for i0 in (2, 3)]
    assert [f"{p:.2f}" for p in zellen] == ["0.18", "0.26", "0.89", "0.96"]
    assert 100 * math.prod(1.0 - falsch_je_zelle(p, 20) for p in zellen) == pytest.approx(98.0, abs=0.5)


# ------------------------------------------------------------------ zwei Umsetzungen: Läufe für „verschieden“ und „gleich“

Z_ZWEI = 1.959964
Z_EIN = 1.644854


def binomial(n: int, p: float) -> dict:
    """Werte mit nennenswerter Masse: Anzahl -> Wahrscheinlichkeit (Mittel ± 7 Standardabweichungen)."""
    mitte, sd = n * p, math.sqrt(n * p * (1 - p))
    basis = math.lgamma(n + 1)
    return {j: math.exp(basis - math.lgamma(j + 1) - math.lgamma(n - j + 1) + j * math.log(p) + (n - j) * math.log1p(-p))
            for j in range(max(0, int(mitte - 7 * sd) - 1), min(n, int(mitte + 7 * sd) + 2) + 1)}


def macht_verschieden(n: int, p1: float, p2: float) -> float:
    a, b = binomial(n, p1), binomial(n, p2)
    summe = 0.0
    for x, wx in a.items():
        for y, wy in b.items():
            m = (x + y) / (2 * n)
            streuung = math.sqrt(2 * m * (1 - m) / n)
            if streuung > 0 and abs(x - y) / n > Z_ZWEI * streuung:
                summe += wx * wy
    return summe


def macht_gleich_gegen_zahl(n: int, p: float, p0: float, delta: float) -> float:
    """Zwei einseitige Tests mit einer Stichprobe gegen die bekannte Zahl p0."""
    summe = 0.0
    for x, w in binomial(n, p).items():
        q = x / n
        s = math.sqrt(q * (1 - q) / n)
        if s > 0 and (q - p0 + delta) / s > Z_EIN and (delta - q + p0) / s > Z_EIN:
            summe += w
    return summe


def test_verschieden_melden_synchron_gegen_zufaellig():
    # die zwei Anteile sind auf eine Stelle gerundet zitiert, deshalb eine Toleranz von gut einem Punkt
    for n, prozent in ((10, 4.1), (100, 18.3), (1000, 91.4)):
        assert 100 * macht_verschieden(n, 0.810, 0.749) == pytest.approx(prozent, abs=1.2), n
    assert macht_verschieden(713, 0.810, 0.749) == pytest.approx(0.80, abs=0.02)


def test_gleich_gegen_die_exakte_zahl():
    p0 = kennzahlen(1000, 2.0, 2)[0]
    assert f"{100 * p0:.1f}" == "74.7"
    assert 100 * macht_gleich_gegen_zahl(300, 0.749, p0, 0.05) == pytest.approx(25.9, abs=1.2)
    assert 100 * macht_gleich_gegen_zahl(1000, 0.749, p0, 0.05) == pytest.approx(95.5, abs=1.2)
    assert macht_gleich_gegen_zahl(650, 0.749, p0, 0.05) == pytest.approx(0.80, abs=0.02)
    assert macht_gleich_gegen_zahl(4136, 0.749, p0, 0.02) == pytest.approx(0.80, abs=0.02)


def grenzwert_synchron(dt: float, r0: float = 2.0) -> float:
    """q = Aussterbewahrscheinlichkeit der Linie eines Infizierten im Grenzwert N -> unendlich: je Zeitschritt Poisson(R0 dt) neue Fälle, dann Genesung mit Wahrscheinlichkeit dt."""
    q = 0.0
    for _ in range(100_000):
        neu = math.exp(-r0 * dt * (1 - q)) * (dt + (1 - dt) * q)
        if abs(neu - q) < 1e-13:
            return neu
        q = neu
    raise AssertionError("Iteration ohne Ergebnis")


def test_grenzwerte_der_synchronen_fassung():
    for dt, prozent in ((1.0, 95.9), (0.25, 81.3), (0.1, 77.5), (0.01, 75.3)):
        assert 100 * (1 - grenzwert_synchron(dt) ** 2) == pytest.approx(prozent, abs=0.07), dt
    exakt = 1 - (1 / 2.0) ** 2                                        # zeitstetig: 1 - (1/R0)^I0
    assert exakt == 0.75
    for dt in (0.5, 0.25, 0.1, 0.01):
        assert (1 - grenzwert_synchron(dt) ** 2 - exakt) / dt == pytest.approx(0.25, abs=0.01), dt


# ------------------------------------------------------------------ Rauschabzug und Zurückrechnen


@pytest.mark.parametrize("k", [2, 4, 16])
@pytest.mark.parametrize("p", [0.1, 0.5, 0.87])
def test_abzug_ist_erwartungstreu_fuer_die_varianz_des_anteils(p, k):
    erwartung = sum(math.comb(k, x) * p**x * (1 - p) ** (k - x) * (x / k) * (1 - x / k) / (k - 1) for x in range(k + 1))
    assert erwartung == pytest.approx(p * (1 - p) / k, rel=1e-12)


def test_masse_beim_wahren_i0_mittel_ueber_i0():
    alle = (1.00, 0.82, 0.53, 0.40, 0.47)
    beide = (0.80, 0.45, 0.31, 0.31, 0.41)
    assert sum(alle) / 5 == pytest.approx(0.64, abs=0.006) and sum(beide) / 5 == pytest.approx(0.46, abs=0.006)
    assert 1 / 5 == 0.20                                                # ohne Daten: fünf gleich wahrscheinliche Werte
