"""Verdikte als reine Funktionen und die Daten der Experimente 2 und 3 (zitierte Zahlen, keine Rechnung)."""

from dataclasses import dataclass

import apv_constants as C
import apv_regeln as R

# ------------------------------------------------------------------ Experiment 1: der Prüfplan


def verdict_plan(karten: list) -> tuple:
    """(Art, Text) aus den Karten eines Prüfplans; die App ruft st.<Art>(Text)."""
    stufe = R.gesamturteil(karten)
    zusatz = [k for k in karten if k.status == R.ZUSATZ]
    vorher = "".join(f" Außerdem: {k.kurz}" for k in zusatz)
    gemessen = [k for k in karten if k.status != R.ZUSATZ]
    if stufe == R.DAZU:
        tun = " Und: ".join(k.kurz for k in gemessen if k.status == R.DAZU)
        rest = "".join(f" {'Nicht gemessen' if k.zitiert else 'Hier nicht zitiert'} ({k.regel}): {k.kurz}" for k in gemessen if k.status == R.OFFEN)
        return "warning", f"**Die einfache Prüfung genügt nicht, dazu:** {tun}{rest}{vorher}"
    if stufe == R.OFFEN:
        offen = [k for k in gemessen if k.status == R.OFFEN]
        kopf = "Nicht gemessen." if any(k.zitiert for k in offen) or not offen else "Hier nicht zitiert."
        warum = " ".join(k.kurz for k in offen)
        return "info", f"**{kopf}** {warum}{vorher}"
    if stufe == R.QUOTE:
        quote = " ".join(k.kurz for k in gemessen if k.status == R.QUOTE)
        return "info", f"**Kein Urteil, nur eine Quote.** {quote}{vorher}"
    return "success", f"**Einfache Prüfung genügt.** {' '.join(k.kurz for k in gemessen)}{vorher}"


# ------------------------------------------------------------------ Experiment 2: welche Kennzahl trennt welches Paar


@dataclass(frozen=True)
class Zelle:
    art: str          # Art des Verdikts
    kurz: str         # Eintrag in der Tabelle
    satz: str         # Verdikt
    belege: tuple


TABELLE_A = {
    ("gleiche_endgroesse", "anteil"): Zelle(
        "success", "trennt: 76 % (n = 20), 98,5 % (n = 50)",
        "Gleiche Endgröße im Ausbruch: der Ausbruchsanteil trennt, in 76 % der Wiederholungen bei n = 20 und in 98,5 % bei n = 50.", ("ka_trennung_end",)),
    ("gleiche_endgroesse", "endgroesse"): Zelle(
        "warning", "lehnt 4,5 bis 8,1 % ab (n = 10 bis 5000)",
        "Gleiche Endgröße im Ausbruch: der Test auf die Endgröße im Ausbruch lehnt bei n = 10 bis 5000 in 4,5 bis 8,1 % ab, das Maximum liegt unter dem der Nullprobe (8,9 %); "
        "der Ausbruchsanteil trennt mit n = 50 in 98,5 %.", ("ka_trennung_end",)),
    ("gleicher_anteil", "anteil"): Zelle(
        "warning", "trennt nicht: 4,0 bis 6,1 %",
        "Gleicher Ausbruchsanteil: der Test auf den Ausbruchsanteil trennt nicht (Ablehnung 4,0 bis 6,1 %), die Endgröße im Ausbruch trennt ab n = 50 in 100 %.", ("ka_trennung_anteil",)),
    ("gleicher_anteil", "endgroesse"): Zelle(
        "success", "trennt: 100 % ab n = 50",
        "Gleicher Ausbruchsanteil: die Endgröße im Ausbruch trennt ab n = 50 in 100 % der Wiederholungen.", ("ka_trennung_anteil",)),
    ("nullprobe", "anteil"): Zelle(
        "info", "keine eigene Zahl",
        "Nullprobe (Bezug gegen sich selbst): für den Test auf den Ausbruchsanteil ist hier keine eigene Zahl gezeigt.", ("ka_nullprobe",)),
    ("nullprobe", "endgroesse"): Zelle(
        "warning", "8,9 % bei n = 10 statt 5 %",
        "Ohne Unterschied meldet der Test auf die Endgröße im Ausbruch bei n = 10 in 8,9 % der Wiederholungen „verschieden“, erlaubt sind 5 %: Er hält sein Niveau dort nicht.", ("ka_nullprobe",)),
    ("i0_gleich", "anteil"): Zelle(
        "info", "exakt 0,498 gegen 74,7 % (nicht getestet)",
        "I0 = 1 gegen I0 = 2 bei R0 = 2 und N = 1000: Die Ausbruchsanteile sind verschieden (exakt 0,498 gegen 74,7 %); ein Test dazu ist nicht gemessen.", ("ra_exakt_i1", "zw_anteil", "zw_std")),
    ("i0_gleich", "endgroesse"): Zelle(
        "warning", "exakt gleich: kein n trennt sie",
        "Ohne Effekt: Bei gleichem R0 ist die Endgröße im Ausbruch für I0 = 1 und I0 = 2 exakt gleich; kein Test auf diese Kennzahl kann sie trennen.", ("ra_i0_gleich", "ra_standard")),
}
TABELLE_A_BEDINGUNG = ("Paare bei N = 300, Ausbruch ab 10 % von N, Bezug R0 = 2 mit I0 = 1; Tests zweiseitig 5 %, 4000 Wiederholungen, n Läufe je Seite "
                       "(Zeile I0 = 1 gegen I0 = 2: exakte Werte bei N = 1000).")
TABELLE_A_BELEGE = ("ka_modell", "ka_trennung_bed", "ra_standard", "ka_paare")

TABELLE_B = {
    "anteil": Zelle(
        "success", "verschieden: 91,4 % bei 1000 Läufen je Seite",
        "Synchron gegen zufällig, Ausbruchsanteil (81,0 % gegen 74,9 %): „verschieden“ melden 100 Läufe je Seite in 18,3 %, 1000 in 91,4 % der Wiederholungen. "
        "Die Anteile liegen weiter auseinander als die Toleranz 0,05, also ist „gleich“ hier nicht zu erwarten.", ("zw_anteil", "zw_verschieden", "zw_toleranz")),
    "endgroesse": Zelle(
        "info", "gleich: 86,7 %; verschieden: 36,4 %",
        "Synchron gegen zufällig, Endgröße im Ausbruch (0,13 Prozentpunkte Abstand, Toleranz 0,005): „gleich innerhalb der Toleranz“ belegen 1000 Läufe je Seite in 86,7 %, "
        "„verschieden“ meldet der Test auch bei 3000 nur in 36,4 %. Messbar verschieden und gleich innerhalb der Toleranz schließen sich nicht aus.", ("zw_end", "zw_endgleich", "zw_toleranz")),
}
TABELLE_B_BEDINGUNG = ("N = 1000, R0 = 2, I0 = 2, dt = 0,25, Ausbruch ab 100 Agenten; z-Test „verschieden“ und Äquivalenztest „gleich innerhalb δ“; die Toleranzen sind Setzungen.")
TABELLE_B_BELEGE = ("zw_std", "zw_toleranz")


def zelle_paar(tab: str, paar: str, kennzahl: str) -> Zelle:
    return TABELLE_B[kennzahl] if tab == "B" else TABELLE_A[(paar, kennzahl)]


def verdict_paar(tab: str, paar: str, kennzahl: str) -> tuple:
    z = zelle_paar(tab, paar, kennzahl)
    return z.art, z.satz


def tabelle_zeilen(tab: str) -> list:
    """Die Tabelle A bzw. B als Zeilen (Spaltentitel = Schlüssel)."""
    if tab == "B":
        return [{"Kennzahl (Toleranz)": "Ausbruchsanteil (0,05)", "Abstand der Fassungen": "81,0 % gegen 74,9 %",
                 "Test meldet „verschieden“": "91,4 % bei 1000 Läufen", "„Gleich innerhalb Toleranz“ belegt": "nicht zu erwarten: Abstand über der Toleranz"},
                {"Kennzahl (Toleranz)": "Endgröße im Ausbruch (0,005)", "Abstand der Fassungen": "0,13 Prozentpunkte",
                 "Test meldet „verschieden“": "36,4 % bei 3000 Läufen", "„Gleich innerhalb Toleranz“ belegt": "86,7 % bei 1000 Läufen"}]
    return [{"Paar gegen den Bezug": C.PAAR_TEXT[p], "Test auf den Ausbruchsanteil": TABELLE_A[(p, "anteil")].kurz,
             "Test auf die Endgröße im Ausbruch": TABELLE_A[(p, "endgroesse")].kurz} for p in C.PAARE]


# ------------------------------------------------------------------ Experiment 3: Läufe je Urteil


@dataclass(frozen=True)
class Eintrag:
    einheit: str
    satz: str
    bedingung: str
    demo: str
    belege: tuple
    x: tuple          # Beschriftungen der x-Achse
    y: tuple          # Werte (Prozent oder Zahl)
    x_titel: str
    y_titel: str
    log_y: bool = False


RASTER_BEDINGUNG = "Standardraster N = 1000, θ = 10 %, R0 1,2 bis 2,4 (5 Werte), I0 1 bis 5, Phasenschwelle 0,5, unabhängige Läufe."
UMSETZUNG_BEDINGUNG = "N = 1000, R0 = 2, I0 = 2, dt = 0,25, Ausbruch ab 100 Agenten; Test zweiseitig 5 % bzw. Äquivalenztest."

LAEUFE = {
    "alle_phasen": Eintrag(
        "Läufe je Zelle", "Alle 25 Phasen: ab r ≈ 4800 (95 % der Zufalls-Seeds).", RASTER_BEDINGUNG, "raster", ("ra_standard", "ra_alle_phasen"),
        ("5", "20", "100", "500", "2000", "5000"), (0.9, 5.9, 25.0, 57.0, 84.0, 95.0), "Läufe je Zelle r", "Zufalls-Seeds mit allen Phasen richtig (%)"),
    "phase": Eintrag(
        "Läufe je Zelle", "Phase je Zelle: bei r = 100 sind im Mittel 95 % der Zellen richtig (1,18 falsche von 25).", RASTER_BEDINGUNG, "raster",
        ("ra_standard", "ra_phase_r100", "ra_falsch_r", "ra_theta_n"), ("5", "20", "100", "500", "2000", "5000"), (3.79, 2.29, 1.18, 0.49, 0.17, 0.046),
        "Läufe je Zelle r", "im Mittel falsche Zellen (von 25)"),
    "weit": Eintrag(
        "Läufe je Zelle", "Gegenfall: Im Raster aus vier Zellen weit von der Schwelle genügten r = 20 (alle vier richtig in 98 % der Zufalls-Seeds); für mehr Zellen ist nichts gemessen.",
        "Raster R0 1,1 / 3, I0 2 / 3, N = 1000 (Ausbruchsanteil 0,18 / 0,26 / 0,89 / 0,96).", "raster", ("ra_standard", "ra_gegenfall"),
        ("20",), (98.0,), "Läufe je Zelle r", "Zufalls-Seeds mit allen vier Zellen richtig (%)"),
    "raenge": Eintrag(
        "Läufe je Zelle", "Alle 25 Ränge: bei r = 5000 erst in 29 % (Mittel aller Läufe) bzw. 22 % (Ausbruchsanteil).", RASTER_BEDINGUNG + " Beim Ausbruchsanteil sind es 67 % bei 100 000 und 99 % bei 2 000 000 Läufen je Zelle.",
        "raster", ("ra_standard", "ra_raenge", "ra_raenge_viele"), ("Mittel, r = 5000", "Anteil, r = 5000", "Anteil, r = 100 000", "Anteil, r = 2 000 000"), (29.0, 22.0, 67.0, 99.0),
        "Ausgabe und Läufe je Zelle", "Alle 25 Ränge richtig (%)"),
    "verschieden": Eintrag(
        "Läufe je Seite", "Synchron gegen zufällig als „verschieden“ melden: rund 713 Läufe je Seite für Macht 0,8.", UMSETZUNG_BEDINGUNG + " Wahre Anteile 81,0 und 74,9 %.", "umsetzungen",
        ("zw_std", "zw_anteil", "zw_verschieden"), ("10", "100", "1000"), (4.1, 18.3, 91.4), "Läufe je Seite", "„verschieden“ gemeldet (%)"),
    "gleich_wahrheit": Eintrag(
        "Läufe auf der Messseite", "„Gleich innerhalb 0,05“ gegen die exakte Zahl: rund 650 Läufe (Macht 0,8), innerhalb 0,02 rund 4100 bis 5500.",
        UMSETZUNG_BEDINGUNG + " Zufällige Reihenfolge gegen die exakte zeitstetige Zahl, Ausbruchsanteil.", "umsetzungen", ("zw_std", "zw_wahrheit", "zw_toleranz"),
        ("300", "1000"), (25.9, 95.5), "Läufe", "„gleich innerhalb 0,05“ belegt (%)"),
    "gleich_endgroesse": Eintrag(
        "Läufe je Seite", "„Gleich innerhalb 0,005“ in der Endgröße im Ausbruch: 1000 Läufe je Seite belegen es in 86,7 % der Wiederholungen.",
        UMSETZUNG_BEDINGUNG + " Synchron gegen zufällig.", "umsetzungen", ("zw_std", "zw_endgleich", "zw_toleranz"), ("300", "1000"), (24.0, 86.7),
        "Läufe je Seite", "„gleich innerhalb 0,005“ belegt (%)"),
    "abc": Eintrag(
        "Läufe je akzeptierte Probe", "ABC (Rückweisung): rund 19 000 Läufe je akzeptierte Probe bei Annahmeanteil 0,1 % und n = 20; dort streut R0 1,03-fach (I0 bekannt) bzw. 1,05-fach (offen) wie aus allen Läufen.",
        "N = 300, n = 20, beide Muster, 200 000 Proben, 2000 Beobachtungen, Ausbruch ab 10 % von N.", "kalibrieren", ("ka_modell", "ka_abc_laeufe", "ka_abc", "ka_abc_bed"),
        ("10 %", "1 %", "0,1 %"), (200.0, 2000.0, 19000.0), "Annahmeanteil", "Läufe je akzeptierte Probe", True),
}
HINWEIS_EINHEITEN = "Jeder Eintrag beantwortet eine andere Frage unter eigenen Bedingungen; die Zahlen werden nicht miteinander verglichen."


def verdict_laeufe(urteil: str) -> tuple:
    e = LAEUFE[urteil]
    return ("warning" if urteil == "raenge" else "info"), f"{e.satz} Einheit: {e.einheit}."
