"""Die sieben Regeln als reine Funktionen: aus den Angaben des Fragebogens wird ein Prüfplan.

Die Regeln fassen Messungen der vier Vorgänger-Demos zusammen (apv_baender.json); an neuen Bedingungen ist keine davon geprüft. Bei den abgefragten Bedingungen
heißt die Antwort „nicht gemessen“, wenn die Quelle dort nichts gemessen hat; hat sie gemessen und diese Demo zitiert die Zahl nicht, ist die Karte mit `zitiert=False` markiert.
Jede Regel ist eine Funktion `regel_rN(e) -> Karte | None`; es wird nichts gerechnet und nichts gewürfelt."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Eingaben:
    frage: str = "regler"
    ausgabe: str = "endgroesse"
    bereich: str = "voll"
    agenten: int = 1000
    dauer: str = "exp"
    simulation: bool = False
    anspruch: str = "phase"
    lage: str = "nahe"
    wahrheit: str = "unbekannt"
    toleranz: float = 0.05
    dt: float = 0.25
    i0mode: str = "bekannt"
    nlaeufe: int = 20


# Urteil einer Karte
GENUEGT = "genuegt"     # die einfache Prüfung genügt
DAZU = "dazu"           # sie genügt nicht, es braucht mehr
QUOTE = "quote"         # nur eine Quote, kein Urteil
OFFEN = "offen"         # nicht gemessen
ZUSATZ = "zusatz"       # eine Handlung zusätzlich, ändert das Urteil nicht


@dataclass(frozen=True)
class Karte:
    regel: str
    titel: str
    zweig: str
    status: str
    kurz: str            # ein Satz für das Verdikt
    text: str            # Zahlen
    bedingung: str       # Geltungsbereich
    gegenfall: str
    demo: str            # Schlüssel in apv_baender.json („raster“, „faktor“, „kalibrieren“, „umsetzungen“)
    belege: tuple        # IDs der Ausschnitte, aus denen die Zahlen stammen
    zitiert: bool = True  # False: die Quelle hat gemessen, diese Demo zitiert die Zahl aber nicht


TITEL = {
    "R1": "Welcher Regler zählt?",
    "R2": "Die Auswertung ist selbst eine Simulation",
    "R3": "Läufe je Zelle: erst den Anspruch nennen",
    "R4": "Kann die Kennzahl den Unterschied zeigen?",
    "R5": "„Gleich“ braucht Toleranz, Läufezahl und Äquivalenztest",
    "R6": "Zurückrechnen: was bestimmen die Muster?",
    "R7": "Stimmt das angenommene Dauermodell?",
}
R1_BEDINGUNG = ("Gemessen für den ersten Platz an vier Eingaben: R0 (1,2 bis 4, 2,5 bis 4 oder 1,02 bis 1,4), N 100 bis 1000, I0 1 bis 10 und θ 1 bis 20 %, mit exakt berechneter Ausgabe "
                "und zufälliger (exponentieller) Dauer. „Genügt“ heißt hier: 200 von 200 Basispunkten; diese Grenze ist eine Setzung dieser Demo.")
R1_GEGENFALL = {
    "anteil": ("„Genügt“ betrifft nur den ersten Platz. Ein Regler mit kleinem Anteil ist nicht wirkungslos: in einem Raster von R0 und I0 wechselt die Phase bei 8 von 25 Paaren "
               "mit θ oder N (andere Demo, anderes Raster, θ bis 30 %)."),
    "endgroesse": ("„Genügt“ betrifft nur den ersten Platz. Ein Regler mit kleinem Anteil ist nicht wirkungslos: θ 20 % gegen 1 % ändert die Endgröße im Ausbruch bei R0 = 1,2 "
                   "um 15,4 Punkte (N = 550, I0 = 5)."),
}


def _karte(regel, zweig, status, kurz, text, bedingung, gegenfall, demo, belege, zitiert=True):
    return Karte(regel, TITEL[regel], zweig, status, kurz, text, bedingung, gegenfall, demo, tuple(belege), zitiert)


def regel_r1(e: Eingaben):
    if e.frage != "regler":
        return None
    belege = ["ef_eingaben", "ra_theta_n" if e.ausgabe == "anteil" else "ef_theta", "ef_voll_end"]

    def k(zweig, status, kurz, text, extra=()):
        return _karte("R1", zweig, status, kurz, text, R1_BEDINGUNG, R1_GEGENFALL[e.ausgabe], "faktor", belege + list(extra))

    if e.dauer != "exp":
        return k("r1_dauer", OFFEN, "Die Zählungen gelten nur für zufällige (exponentielle) Dauer.", "Mit anderer Dauer ist nichts gezählt.")
    if not 100 <= e.agenten <= 1000:
        return k("r1_agenten", OFFEN, "Gezählt wurde mit N 100 bis 1000.", "Für diese Agentenzahl ist nichts gezählt.")
    if e.bereich == "anderer":
        return k("r1_bereich", OFFEN, "Gezählt wurde nur für R0 1,2 bis 4, 2,5 bis 4 und 1,02 bis 1,4.", "Für Ihren R0-Bereich ist nichts gezählt.")
    if e.simulation:
        return k("r1_simulation", OFFEN, "Die Ein-Faktor-Zeile wurde nur mit exakter Ausgabe gezählt.",
                 "Mit eigenem Rauschen sind die Zählungen der Zeile nicht gemessen; zur globalen Zerlegung siehe Regel R2.")
    zelle = (e.ausgabe, e.bereich)
    if zelle == ("endgroesse", "voll"):
        return k("r1_end_voll", GENUEGT, "Die Ein-Faktor-Zeile genügte für den ersten Platz an allen 200 gezogenen Basispunkten (drei Ziehungen).",
                 "Die Zeile nennt den global führenden Regler R0 an 200 von 200 Basispunkten (in allen drei Ziehungen der Basispunkte).", ["ef_voll_end"])
    if zelle == ("anteil", "voll"):
        return k("r1_anteil_voll", DAZU, "die globale Zerlegung rechnen (alle Eingaben gleichzeitig ziehen).",
                 "Die Zeile nennt den global führenden Regler I0 nur an 134 von 200 Basispunkten (R0 1,2 bis 4; in drei Ziehungen 127 bis 134).", ["ef_voll_anteil"])
    if zelle == ("endgroesse", "hoch"):
        return k("r1_end_hoch", QUOTE, "Die Zeile nennt den führenden Regler an 196 bis 200 von 200 Basispunkten (drei Ziehungen): Quote zeigen, nicht urteilen.",
                 "R0 2,5 bis 4: 196 bis 200 von 200 Basispunkten.", ["ef_andere"])
    if zelle == ("anteil", "hoch"):
        return k("r1_anteil_hoch", GENUEGT, "Bei R0 2,5 bis 4 genügt die Ein-Faktor-Zeile auch für den Ausbruchsanteil.",
                 "R0 2,5 bis 4: 200 von 200 Basispunkten. Das ist der Gegenfall zum Ergebnis im Bereich 1,2 bis 4.", ["ef_andere"])
    if zelle == ("endgroesse", "nahe1"):
        return k("r1_end_nahe1", QUOTE, "Die Zeile nennt den führenden Regler an 194 bis 195 von 200 Basispunkten (drei Ziehungen): Quote zeigen, nicht urteilen.",
                 "R0 1,02 bis 1,4: 194 bis 195 von 200 Basispunkten.", ["ef_andere"])
    return k("r1_anteil_nahe1", QUOTE, "Die Zeile nennt den führenden Regler an 171 bis 175 von 200 Basispunkten (drei Ziehungen): Quote zeigen, nicht urteilen.",
             "R0 1,02 bis 1,4: 171 bis 175 von 200 Basispunkten.", ["ef_andere"])


R2_BEDINGUNG = ("Gemessen für den Gesamtindex ST des Ausbruchsanteils, R0 1,2 bis 4, N 100 bis 1000, I0 1 bis 10, θ 1 bis 20 %, bei gleichem Budget (Ns · k = 10 240) und 8 Wiederholungen je k.")
R2_GEGENFALL = "Ist nur der führende Regler gefragt: I0 stand bei jedem k in 8 von 8 Wiederholungen vorn, auch bei k = 1. Bei nahen Indizes kann Rauschen den ersten Platz tauschen."
R2_END_BEDINGUNG = ("Gemessen für den Gesamtindex ST der Endgröße im Ausbruch, R0 1,2 bis 4, N 100 bis 1000, I0 1 bis 10, θ 1 bis 20 %, bei gleichem Budget (Ns · k = 10 240) und 8 Wiederholungen je k.")
R2_END_GEGENFALL = "Eine Zeile entfällt, wenn eine ihrer sechs Auswertungen keinen Ausbruchslauf hat: bei k = 1 bleiben 64 % der Zeilen."


def regel_r2(e: Eingaben):
    if e.frage != "regler" or not e.simulation:
        return None
    belege = ["ef_eingaben", "ef_rausch_budget", "ef_abzug", "ef_formel", "ef_rausch_vorn"]
    if e.dauer != "exp" or e.bereich != "voll" or not 100 <= e.agenten <= 1000:
        return _karte("R2", "r2_offen", OFFEN, "Der Abzug des Rauschens ist nur für R0 1,2 bis 4, N 100 bis 1000 und zufällige Dauer gemessen.",
                      "Für diese Angaben ist nicht gemessen, wie man das Rauschen am besten behandelt.", R2_BEDINGUNG, R2_GEGENFALL, "faktor", belege)
    if e.ausgabe == "endgroesse":
        return _karte("R2", "r2_end", ZUSATZ, "für die Indizes der Endgröße im Ausbruch das Rauschen abziehen (Gesamtindex von N, I0 und θ bei k = 4 im Mittel 0,05, mit Abzug 0,01).",
                      "Die Ein-Faktor-Demo hat den Abzug auch für die Endgröße im Ausbruch gemessen: Bei k = 4 liegt der Gesamtindex von N, I0 und θ im Mittel bei 0,05, mit Abzug bei 0,01 "
                      "(stichprobenfrei höchstens 0,005).", R2_END_BEDINGUNG, R2_END_GEGENFALL, "faktor", ["ef_eingaben", "ef_rausch_budget", "ef_abzug_end"])
    # Zusatz statt „genügt nicht“: ob die Ein-Faktor-Zeile mit verrauschter Auswertung genügt, ist nicht gemessen (R1); der Abzug betrifft die Indizes der Zerlegung.
    return _karte("R2", "r2_abzug", ZUSATZ, "für die Indizes der globalen Zerlegung je Punkt mindestens k = 2 Läufe machen und p̂(1 − p̂)/(k − 1) als Rauschvarianz von Zähler und Nenner abziehen.",
                  "Im Mittel über 8 Wiederholungen liegt der Gesamtindex von N / θ dann bei 0,004 / 0,046 (k = 2) und 0,002 / 0,034 (k = 4), stichprobenfrei sind es 0,007 und 0,018. "
                  "Eine einzelne Wiederholung streut weiter: Standardabweichung des ST von I0 0,044 (k = 2), 0,020 (k = 4), 0,085 (k = 16), 0,155 (k = 64).",
                  R2_BEDINGUNG, R2_GEGENFALL, "faktor", belege)


R3_BEDINGUNG = "Gemessen am Standardraster N = 1000, θ = 10 %, R0 1,2 / 1,5 / 1,8 / 2,1 / 2,4, I0 1 bis 5, Phasenschwelle 0,5, zufällige (exponentielle) Dauer, unabhängige Läufe."
R3_GEGENFALL = ("Weit von der Schwelle braucht es weniger: im Raster R0 1,1 / 3 und I0 2 / 3 (vier Zellen) sind bei r = 20 alle vier Zellen in 98 % der Zufalls-Seeds richtig. "
                "„Phase je Zelle“, „alle Phasen“ und „alle Ränge“ sind verschiedene Ansprüche.")
R3_WEIT_BEDINGUNG = "Gemessen am Raster N = 1000, θ = 10 %, R0 1,1 / 3, I0 2 / 3 (vier Zellen), Phasenschwelle 0,5, zufällige (exponentielle) Dauer, unabhängige Läufe."
R3_WEIT_GEGENFALL = "„Weit“ ist nicht definiert: Gemessen ist dieses eine Raster, nicht eine Regel über den Abstand zur Schwelle oder über die Zahl der Zellen."


def regel_r3(e: Eingaben):
    if e.frage != "raster":
        return None
    belege = ["ra_standard", "ra_gegenfall", "ra_geltung"]

    def k(zweig, status, kurz, text, extra=(), bedingung=R3_BEDINGUNG, gegenfall=R3_GEGENFALL):
        return _karte("R3", zweig, status, kurz, text, bedingung, gegenfall, "raster", belege + list(extra))

    if e.dauer != "exp" or e.agenten != 1000:
        return k("r3_offen", OFFEN, "Die Läufezahlen wurden nur bei N = 1000 und zufälliger Dauer gemessen.", "Für diese Angaben ist keine Läufezahl gemessen.")
    if e.lage == "weit":
        if e.anspruch == "raenge":
            return k("r3_weit_raenge", OFFEN, "Für die Ränge eines Rasters weit von der Grenze ist nichts gemessen.",
                     "Gemessen sind dort nur die Phasen: bei r = 20 sind alle vier Zellen in 98 % der Zufalls-Seeds richtig.", bedingung=R3_WEIT_BEDINGUNG, gegenfall=R3_WEIT_GEGENFALL)
        return k("r3_weit", GENUEGT, "Im Raster R0 1,1 / 3, I0 2 / 3 (vier Zellen) genügten r = 20 Läufe je Zelle.",
                 "Raster R0 1,1 / 3, I0 2 / 3 (Ausbruchsanteil 0,18 / 0,26 / 0,89 / 0,96, also höchstens 0,26 oder mindestens 0,89): bei r = 20 sind alle vier Zellen in 98 % der "
                 "Zufalls-Seeds auf der richtigen Seite. Für mehr Zellen oder kleineren Abstand ist nichts gemessen.", bedingung=R3_WEIT_BEDINGUNG, gegenfall=R3_WEIT_GEGENFALL)
    if e.anspruch == "phase":
        return k("r3_phase", GENUEGT, "Am Standardraster sind bei r = 100 Läufen je Zelle im Mittel 95 % der Zellen richtig.",
                 "Bei r = 100 sind im Mittel 95 % der Zellen auf der richtigen Seite der Schwelle (1,18 falsche Zellen von 25).", ["ra_phase_r100", "ra_falsch_r", "ra_theta_n"])
    if e.anspruch == "alle_phasen":
        return k("r3_alle", DAZU, "für alle Phasen am Standardraster rund 4800 Läufe je Zelle rechnen.",
                 "Alle 25 Phasen sind bei r = 100 nur in 25 % der Zufalls-Seeds richtig; 95 % werden bei rund 4800 erreicht.", ["ra_alle_phasen"])
    return k("r3_raenge", DAZU, "für alle 25 Ränge weit mehr Läufe je Zelle rechnen als Tausende: am Standardraster sind sie beim Ausbruchsanteil bei 100 000 in 67 % und bei 2 000 000 in 99 % richtig.",
             "Alle 25 Ränge sind bei r = 5000 nur in 29 % (Mittel aller Läufe) bzw. 22 % (Ausbruchsanteil) der Fälle richtig.", ["ra_raenge", "ra_raenge_viele"])


R4_BEDINGUNG = "Gemessen an zwei Paaren bei N = 300, Ausbruch ab 10 % von N, Tests zweiseitig 5 %, 4000 Wiederholungen."
R4_GEGENFALL = ("Beim Paar mit gleicher Endgröße im Ausbruch genügt der Test auf den Ausbruchsanteil allein, aber er braucht Läufe: er trennt bei n = 20 in 76 % "
                "und bei n = 50 in 98,5 % der Wiederholungen.")


def regel_r4(e: Eingaben):
    if e.frage not in ("gleich", "zurueck"):
        return None
    return _karte("R4", "r4", ZUSATZ, "vor dem Test die Kennzahl zum vermuteten Unterschied wählen und eine Nullprobe (Bezug gegen sich selbst) mitlaufen lassen.",
                  "Ein Test trennt nur, was seine Kennzahl unterscheidet: bei gleicher Endgröße im Ausbruch trennt nur der Test auf den Ausbruchsanteil, "
                  "bei gleichem Ausbruchsanteil nur der Test auf die Endgröße. Bei n = 10 hält der Test auf die Endgröße sein Niveau nicht (Nullprobe 8,9 % statt 5 %).",
                  R4_BEDINGUNG, R4_GEGENFALL, "kalibrieren",
                  ["ka_modell", "ka_trennung_bed", "ka_trennung_end", "ka_trennung_anteil", "ka_nullprobe"])


R5_BEDINGUNG = ("Gemessen bei N = 1000, R0 = 2, I0 = 2, dt = 0,25, Ausbruch ab 100 Agenten (zeitdiskret, geometrische Dauer), Vergleich der synchronen mit der zufälligen Reihenfolge "
                "bzw. mit der exakten Zahl der zeitstetigen Rechnung.")
R5_GEGENFALL = ("Takt, Schrittweite und Anfang sind drei Angaben: mit dem Anfang am Schrittanfang gibt die zufällige Reihenfolge 74,9 %, mit verteiltem Anfang 81,0 %; der synchrone Überschuss "
                "ist bis dt = 0,5 rund 0,25 · dt (N → ∞). Die Toleranzen sind Setzungen, keine Messungen.")


def regel_r5(e: Eingaben):
    if e.frage != "gleich":
        return None
    belege = ["zw_std", "zw_anfang", "zw_dt", "zw_toleranz"]

    def k(zweig, status, kurz, text, extra=(), zitiert=True):
        return _karte("R5", zweig, status, kurz, text, R5_BEDINGUNG, R5_GEGENFALL, "umsetzungen", belege + list(extra), zitiert)

    if e.dauer != "exp" or e.agenten != 1000:
        return k("r5_offen", OFFEN, "Läufezahlen für „verschieden“ und „gleich“ wurden nur bei N = 1000 und zufälliger (hier: geometrischer) Dauer gemessen.",
                 "Für diese Angaben ist keine Läufezahl gemessen.")
    if e.dt == 0.01 and e.ausgabe == "anteil":
        return k("r5_ohne", DAZU, "auch ohne Effekt Toleranz, Läufezahl und Äquivalenztest: „nicht verschieden“ belegt nicht „gleich“.",
                 "Bei dt = 0,01 liegen die Grenzwerte für N → ∞ bei 75,3 % (synchron) und 75,0 % (zufällig). Mit 1000 Läufen meldet der Test in 5,2 % „verschieden“, kaum mehr als der Fehlalarm von 5 %.",
                 ["zw_ohne"])
    if e.dt != 0.25:
        if e.ausgabe == "anteil":       # hier ist dt = 0,1 (dt = 0,01 liegt im Zweig r5_ohne)
            text = "Für diese Schrittweite ist keine Läufezahl gemessen. Die Grenzwerte des Ausbruchsanteils für N → ∞ sind bei dt = 0,1 77,5 % (synchron) und 75,0 % (zufällig)."
        else:
            text = "Für diese Schrittweite ist bei der Endgröße im Ausbruch keine Läufezahl gemessen."
        return k("r5_offen_dt", OFFEN, "Die Tests sind nur bei dt = 0,25 gemessen (dazu dt = 0,01 für den Ausbruchsanteil).", text)
    if e.ausgabe == "anteil" and e.wahrheit == "bekannt":
        return k("r5_wahrheit", DAZU, "eine Toleranz setzen und gegen die exakte Zahl mit einem Äquivalenztest (eine Stichprobe) prüfen.",
                 "Zufällige Reihenfolge gegen die exakte Zahl: rund 650 Läufe für „gleich innerhalb 0,05“ mit Macht 0,8, rund 4100 bis 5500 für „gleich innerhalb 0,02“ (je nach gemessenem Anteil). "
                 "Mit 300 Läufen wird „gleich innerhalb 0,05“ in 25,9 % belegt, mit 1000 in 95,5 %. Diese Läufezahlen gelten, wenn die Umsetzung so nah an der exakten Zahl liegt wie die "
                 "zufällige Reihenfolge; synchron liegt 6,3 Prozentpunkte darüber, dort ist „gleich“ nicht zu erwarten.",
                 ["zw_wahrheit", "zw_anteil_abstand"])
    if e.ausgabe == "anteil":
        return k("r5_zwei", DAZU, "Toleranz, Läufezahl und Äquivalenztest festlegen, bevor man „gleich“ sagt.",
                 "Synchron 81,0 % gegen zufällig 74,9 %: „verschieden“ melden 10 Läufe je Seite in 4,1 %, 100 in 18,3 %, 1000 in 91,4 % der Wiederholungen; für Macht 0,8 rund 713 Läufe je Seite.",
                 ["zw_anteil", "zw_verschieden"])
    if e.wahrheit == "bekannt":
        return k("r5_end_wahrheit", OFFEN, "Für den Test der Endgröße gegen die exakte Zahl zitiert diese Demo keine Läufezahl; bei Toleranz 0,005 ist „gleich“ dort nicht zu erwarten.",
                 "Alle drei Fassungen liegen in der Endgröße im Ausbruch 1,5 bis 1,7 Prozentpunkte über der exakten Zahl, also außerhalb der Toleranz 0,005.", ["zw_end"], zitiert=False)
    return k("r5_end", DAZU, "Toleranz, Läufezahl und Äquivalenztest: „verschieden“ und „gleich“ schließen sich nicht aus.",
             "Endgröße im Ausbruch, Toleranz 0,005: „gleich“ wird mit 300 Läufen je Seite in 24,0 % belegt, mit 1000 in 86,7 %; „verschieden“ meldet der Test auch bei 3000 Läufen nur in 36,4 %. "
             "Synchron und zufällig liegen 0,13 Prozentpunkte auseinander.", ["zw_endgleich", "zw_end"])


R6_BEDINGUNG = ("Gemessen mit Vorwissen R0 gleichverteilt auf 1,20 bis 4,00 (71 Werte) und I0 1 bis 5, Ausbruch ab 10 % von N, zufällige (exponentielle) Dauer. "
                "Die Muster sind Ausbruchsanteil und Endgröße im Ausbruch; „Streuung ×“ vergleicht mit der Verteilung aus allen Läufen.")
R6_GEGENFALL = "Ist I0 = 1 bekannt, holen beide Muster R0 fast so genau wie alle Läufe (Streuung × 1,01 bei N = 300, n = 20; bei N = 100 aber 1,12)."


def regel_r6(e: Eingaben):
    if e.frage != "zurueck":
        return None
    belege = ["ka_modell", "ka_vorwissen", "ka_streuung"]
    vorweg = "" if e.dauer == "exp" else "Gilt nur unter der angenommenen zufälligen Dauer; ob sie stimmt, behandelt R7. "

    def k(zweig, status, kurz, text, extra=(), zitiert=True):
        return _karte("R6", zweig, status, kurz, vorweg + text, R6_BEDINGUNG, R6_GEGENFALL, "kalibrieren", belege + list(extra), zitiert)

    if e.agenten not in (100, 300, 1000):
        return k("r6_offen_n", OFFEN, "Gemessen ist nur bei N = 100, 300 und 1000.", "Für diese Agentenzahl ist nichts gemessen.")
    if e.i0mode == "bekannt":
        if e.agenten == 300:
            wert = "1,01" if e.nlaeufe == 20 else "1,02"
            return k("r6_bekannt_300", GENUEGT, "Ist I0 = 1 bekannt, genügen die beiden Muster für R0.",
                     f"I0 = 1 bekannt, N = 300, n = {e.nlaeufe}: Streuung von R0 × {wert} gegenüber allen Läufen.")
        if e.agenten == 1000:
            if e.nlaeufe != 20:
                return k("r6_offen_n100", OFFEN, "Für N = 1000 ist nur n = 20 gemessen.", "Für diese Läufezahl ist nichts gemessen.")
            return k("r6_bekannt_1000", GENUEGT, "Ist I0 = 1 bekannt, genügen die beiden Muster für R0.", "I0 = 1 bekannt, N = 1000, n = 20: Streuung von R0 × 1,00 gegenüber allen Läufen.")
        wert = "1,12" if e.nlaeufe == 20 else "1,34"
        return k("r6_bekannt_100", QUOTE, f"Bei N = 100 und bekanntem I0 = 1 verlieren die beiden Muster Genauigkeit (Streuung von R0 × {wert}): Zahl zeigen, nicht urteilen.",
                 f"I0 = 1 bekannt, N = 100, n = {e.nlaeufe}: Streuung von R0 × {wert} gegenüber allen Läufen.")
    if e.nlaeufe != 20:
        if e.agenten == 1000:
            return k("r6_offen_n100", OFFEN, "Für N = 1000 und n = 100 Läufe je Beobachtung ist nichts gemessen.", "Für diese Läufezahl ist nichts gemessen.")
        return k("r6_offen_n100", OFFEN, "Bei offenem I0 zitiert diese Demo nur n = 20 Läufe je Beobachtung.",
                 "Die Kalibrieren-Demo hat auch n = 100 gemessen; diese Demo zitiert die Werte nicht.", zitiert=False)
    if e.agenten == 300:
        return k("r6_offen_300", DAZU, "die einzelnen Endgrößen aller Läufe behalten, auch der kleinen: die beiden Muster holen I0 nur teilweise zurück.",
                 "N = 300, n = 20: R0 bleibt fast so genau (Streuung × 1,02), aber beim wahren I0 liegt im Mittel nur 0,46 der Masse (beide Muster) gegen 0,64 mit allen Läufen "
                 "(ohne Daten 0,20). Wie viel verloren geht, hängt am wahren I0: bei I0 = 1 / 2 / 3 / 4 / 5 mit allen Läufen 1,00 / 0,82 / 0,53 / 0,40 / 0,47, "
                 "mit beiden Mustern 0,80 / 0,45 / 0,31 / 0,31 / 0,41.", ["ka_r0_offen", "ka_masse_bed", "ka_masse", "ka_masse_i0"])
    if e.agenten == 100:
        return k("r6_offen_100", QUOTE, "Bei N = 100 und offenem I0 ist R0 mit den Mustern ungenauer (Streuung × 1,26); wie viel Masse beim wahren I0 liegt, zitiert diese Demo für N = 100 nicht.",
                 "N = 100, I0 offen: Streuung von R0 × 1,26 gegenüber allen Läufen. Wie viel Masse bei N = 100 beim wahren I0 liegt, wird hier nicht zitiert.", ["ka_r0_offen"])
    return k("r6_offen_1000", OFFEN, "Für N = 1000 und offenes I0 nennt die README der Kalibrieren-Demo für die beiden Muster keine Zahl.",
             "Die Kalibrieren-Demo hat dafür Messwerte in ihren Tabellen; diese Demo zitiert sie nicht.", zitiert=False)


R7_BEDINGUNG = ("Gemessen bei N = 100, I0 = 1, R0 1,6 / 2 / 2,96: Wahrheit ist eine feste Ansteckungsdauer, das Modell nimmt eine zufällige an; beide Verteilungen sind exakt "
                "(1000 Beobachtungen). Das Verfahren ABC ist bei falschem Modell nicht gemessen.")
R7_GEGENFALL = "Die Prüfung selbst kann blind sein: bei n = 20 liegt die Abdeckung bei 0,962 / 0,938 / 0,902, obwohl R0 im Mittel zu hoch geschätzt wird."


def regel_r7(e: Eingaben):
    if e.frage != "zurueck" or e.dauer == "exp":
        return None
    belege = ["ka_falsch_bed", "ka_falsch", "ka_abdeckung"]

    def k(zweig, status, kurz, text):
        return _karte("R7", zweig, status, kurz, text, R7_BEDINGUNG, R7_GEGENFALL, "kalibrieren", belege)

    if e.agenten != 100:
        return k("r7_offen", OFFEN, "Was ein falsches Dauermodell bewirkt, ist nur bei N = 100 gemessen.",
                 "Für diese Agentenzahl ist nicht gemessen, wie weit die Abdeckung fällt. Die Dauerverteilung gehört trotzdem ins Protokoll.")
    if e.nlaeufe == 100:
        return k("r7_n100", DAZU, "die Dauerverteilung ins Protokoll schreiben und die Abdeckung auch unter der anderen rechnen.",
                 "n = 100: Die Abdeckung des 90-%-Intervalls fällt auf 0,893 / 0,817 / 0,721 (R0 1,6 / 2 / 2,96), beim passenden Modell sind es 0,907 / 0,910 / 0,891.")
    return k("r7_n20", DAZU, "die Dauerverteilung ins Protokoll schreiben; bei wenigen Läufen fällt die Abdeckung nicht unter die des passenden Modells und zeigt die Verzerrung nicht.",
             "n = 20: Die Abdeckung liegt bei 0,962 / 0,938 / 0,902 (passendes Modell 0,906 / 0,902 / 0,899), R0 aber im Mittel um +0,029 / +0,046 / +0,078 zu hoch.")


REGELN = (regel_r1, regel_r2, regel_r3, regel_r4, regel_r5, regel_r6, regel_r7)

# Alle Zweig-Kennungen; der Test verlangt, dass jede von den Eingaben erreicht wird.
ZWEIGE = (
    "r1_dauer", "r1_agenten", "r1_bereich", "r1_simulation", "r1_end_voll", "r1_anteil_voll", "r1_end_hoch", "r1_anteil_hoch", "r1_end_nahe1", "r1_anteil_nahe1",
    "r2_offen", "r2_end", "r2_abzug",
    "r3_offen", "r3_weit_raenge", "r3_weit", "r3_phase", "r3_alle", "r3_raenge",
    "r4",
    "r5_offen", "r5_ohne", "r5_offen_dt", "r5_wahrheit", "r5_zwei", "r5_end_wahrheit", "r5_end",
    "r6_offen_n", "r6_bekannt_300", "r6_offen_n100", "r6_bekannt_1000", "r6_bekannt_100", "r6_offen_300", "r6_offen_100", "r6_offen_1000",
    "r7_offen", "r7_n100", "r7_n20",
)


def pruefplan(e: Eingaben) -> list:
    """Alle Regeln, die auf die Frage passen, in der Reihenfolge R1 bis R7."""
    return [k for k in (regel(e) for regel in REGELN) if k is not None]


def gesamturteil(karten: list) -> str:
    """„dazu“ geht vor „offen“ vor „quote“ vor „genügt“; Zusätze (R4, R2 mit Abzug) ändern das Urteil nicht."""
    status = [k.status for k in karten if k.status != ZUSATZ]
    for stufe in (DAZU, OFFEN, QUOTE):
        if stufe in status:
            return stufe
    return GENUEGT if status else OFFEN
