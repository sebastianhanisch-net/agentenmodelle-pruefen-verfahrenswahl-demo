"""Konstanten: Auswahllisten der Regler, Beschriftungen und Presets."""

FRAGEN = ("regler", "raster", "gleich", "zurueck")
FRAGE_TEXT = {
    "regler": "Welcher Regler zählt?",
    "raster": "Wie viele Läufe je Zelle im Parameterraster?",
    "gleich": "Sind zwei Umsetzungen gleich?",
    "zurueck": "Parameter aus Beobachtungen zurückrechnen",
}
AUSGABEN = ("endgroesse", "anteil")
AUSGABE_TEXT = {"endgroesse": "Endgröße im Ausbruch", "anteil": "Ausbruchsanteil"}
BEREICHE = ("voll", "hoch", "nahe1", "anderer")
BEREICH_TEXT = {"voll": "R0 1,2 bis 4", "hoch": "R0 2,5 bis 4", "nahe1": "R0 1,02 bis 1,4", "anderer": "ein anderer Bereich"}
AGENTEN = (100, 300, 1000, 3000)
DAUERN = ("exp", "offen")
DAUER_TEXT = {"exp": "zufällig (exponentiell)", "offen": "kann anders sein, etwa fest"}
ANSPRUECHE = ("phase", "alle_phasen", "raenge")
ANSPRUCH_TEXT = {"phase": "Phase je Zelle (im Mittel)", "alle_phasen": "alle Phasen richtig", "raenge": "alle Ränge richtig"}
LAGEN = ("nahe", "weit")
LAGE_TEXT = {"nahe": "Zellen nahe der Phasengrenze", "weit": "alle Zellen weit von der Grenze"}
WAHRHEITEN = ("unbekannt", "bekannt")
WAHRHEIT_TEXT = {"unbekannt": "nein, zwei Umsetzungen", "bekannt": "ja, exakte Zahl"}
TOLERANZEN = (0.05, 0.02)
SCHRITTE = (0.25, 0.1, 0.01)
I0MODI = ("bekannt", "offen")
I0MODUS_TEXT = {"bekannt": "bekannt", "offen": "offen (1 bis 5)"}
LAEUFE_BEOB = (20, 100)

TABELLEN = ("A", "B")
TABELLE_TEXT = {"A": "A: zwei Paare mit gleichem Muster", "B": "B: synchron gegen zufällige Reihenfolge"}
PAARE = ("gleiche_endgroesse", "gleicher_anteil", "nullprobe", "i0_gleich")
PAAR_TEXT = {
    "gleiche_endgroesse": "gleiche Endgröße im Ausbruch (I0 = 3)",
    "gleicher_anteil": "gleicher Ausbruchsanteil (I0 = 2)",
    "nullprobe": "Bezug gegen sich selbst (Nullprobe)",
    "i0_gleich": "I0 = 1 gegen I0 = 2 bei gleichem R0",
}
URTEILE = ("alle_phasen", "phase", "weit", "raenge", "verschieden", "gleich_wahrheit", "gleich_endgroesse", "abc")
URTEIL_TEXT = {
    "alle_phasen": "Alle Phasen eines Rasters richtig",
    "phase": "Phase je Zelle richtig",
    "weit": "Phasen, Raster weit von der Grenze",
    "raenge": "Alle Ränge der Zellen richtig",
    "verschieden": "Zwei Umsetzungen als „verschieden“ melden",
    "gleich_wahrheit": "„Gleich“ gegen die exakte Zahl belegen",
    "gleich_endgroesse": "„Gleich“ in der Endgröße belegen",
    "abc": "Eine angenommene Probe beim Zurückrechnen (ABC)",
}

VERGLEICHE = ("", "exakt", "Grenzwert", "zweite Umsetzung", "Daten")
EINHEITEN = ("", "Läufe je Zelle", "Läufe je Seite", "Läufe auf der Messseite", "Läufe je akzeptierte Probe", "Läufe je Beobachtung", "Auswertungen", "Agent-Läufe")
GEGENPROBEN = ("Nullprobe (Bezug gegen sich selbst)", "eingebauter Unterschied")

COLOR_WERT = "#2F6B65"
COLOR_ZWEIT = "#4c78a8"

# Grundeinstellung = „Standardfall“; jedes Preset nennt nur, was davon abweicht.
PRESETS = {
    "Standardfall: eine Zeile genügt": {},
    "Ausbruchsanteil: eine Zeile genügt nicht": {"ausgabe": "anteil"},
    "Die Auswertung würfelt selbst": {"ausgabe": "anteil", "simulation": True},
    "Großes R0: Zeile genügt wieder": {"ausgabe": "anteil", "bereich": "hoch"},
    "R0 nahe 1: nur eine Quote": {"ausgabe": "anteil", "bereich": "nahe1"},
    "Raster: alle Phasen": {"frage": "raster", "anspruch": "alle_phasen"},
    "Raster weit von der Grenze": {"frage": "raster", "lage": "weit", "urteil": "weit"},
    "Zwei Umsetzungen: gleich?": {"frage": "gleich", "ausgabe": "anteil", "tab": "B", "kennzahl2": "anteil", "urteil": "verschieden"},
    "Ohne Effekt: feine Schritte": {"frage": "gleich", "ausgabe": "anteil", "dt": 0.01, "paar": "nullprobe", "urteil": "gleich_wahrheit"},
    "Zurückrechnen: I0 offen": {"frage": "zurueck", "i0mode": "offen", "n": 300, "paar": "gleicher_anteil", "kennzahl2": "anteil", "urteil": "abc"},
    "Falsches Dauermodell": {"frage": "zurueck", "n": 100, "nlaeufe": 100, "dauer": "offen", "paar": "i0_gleich"},
    "Außerhalb der Messungen": {"frage": "raster", "n": 3000},
}
PRESET_HELP = {
    "Standardfall: eine Zeile genügt": "Endgröße im Ausbruch, R0 1,2 bis 4: eine Ein-Faktor-Zeile nennt den führenden Regler.",
    "Ausbruchsanteil: eine Zeile genügt nicht": "Dieselbe Frage für den Ausbruchsanteil.",
    "Die Auswertung würfelt selbst": "Jede Auswertung ist selbst eine Simulation: Für die Zeile ist nichts gemessen; wer die Indizes der Zerlegung liest, zieht das Rauschen ab.",
    "Großes R0: Zeile genügt wieder": "Gegenfall zum Ausbruchsanteil: R0 2,5 bis 4.",
    "R0 nahe 1: nur eine Quote": "Nahe an R0 = 1 gibt es eine Quote, aber kein Urteil.",
    "Raster: alle Phasen": "Alle Zellen eines Rasters sollen auf der richtigen Seite der Schwelle liegen.",
    "Raster weit von der Grenze": "Gegenfall: Im Raster aus vier Zellen weit von der Grenze genügten wenige Läufe; für mehr Zellen ist nichts gemessen.",
    "Zwei Umsetzungen: gleich?": "Synchron gegen zufällige Reihenfolge; dazu, was eine Kennzahl zeigt.",
    "Ohne Effekt: feine Schritte": "Schrittweite 0,01: die Fassungen liegen dicht beieinander, „nicht verschieden“ reicht trotzdem nicht (gilt für Experiment 1).",
    "Zurückrechnen: I0 offen": "Zwei Muster und eine unbekannte Zahl von Anfangsinfizierten.",
    "Falsches Dauermodell": "Die angenommene Ansteckungsdauer kann falsch sein.",
    "Außerhalb der Messungen": "N = 3000 im Raster: dafür wurde nichts gemessen.",
}
