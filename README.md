# Agentenmodelle prüfen: welche Prüfung wann? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-agentenmodelle-pruefen-verfahrenswahl-demo.streamlit.app/)**

Abschluss der Linie „Agentenmodelle prüfen“ in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Die Demo fasst vier Demos dieser Linie zu einem Fragebogen, einem Prüfplan und einem **Prüfprotokoll** zusammen:
[Parameterraster](https://sebastianhanisch-parameterraster-ausbreitung-demo.streamlit.app/), [ein Faktor gegen global](https://sebastianhanisch-ein-faktor-gegen-global-demo.streamlit.app/),
[Kalibrieren aus Mustern](https://sebastianhanisch-kalibrieren-aus-mustern-demo.streamlit.app/) und [zwei Umsetzungen](https://sebastianhanisch-zwei-umsetzungen-demo.streamlit.app/).
Gemessen wurde dort an einer Ansteckung unter N Agenten mit erfundener Population; über reale Seuchen wird nichts gesagt.

## Warum dieses Problem

Diese Demo behandelt vier Fragen beim Prüfen eines Agentenmodells: Welcher Regler zählt? Wie viele Läufe braucht ein Parameterraster? Tun zwei Programme dasselbe? Welche Parameter passen zu den Beobachtungen?
Die Antworten aus den vier Demos gelten nur unter ihren Bedingungen und hängen davon ab, was man genau fragt. Diese Demo ordnet sie der Frage zu und sagt bei den abgefragten Bedingungen auch, wann **nicht gemessen** ist oder sie eine Messung nicht zitiert.

## Modell

Die Demo rechnet kein Modell und würfelt nicht (deshalb gibt es keinen Zufalls-Seed). Sieben Regeln (`apv_regeln.py`) sind reine Funktionen der Angaben aus dem Fragebogen; jede Zahl in einer Regel, einer Tabelle oder einem Verdikt ist ein Ausschnitt aus dem README einer der vier Demos (`apv_baender.json`).
Der **Ausbruchsanteil** ist der Anteil der Läufe mit Ausbruch, die **Endgröße im Ausbruch** die mittlere Zahl der je Infizierten in diesen Läufen als Anteil an N. Die Formeln der Tests (Rauschabzug, „verschieden“, „gleich innerhalb δ“) stehen im 📐-Expander der App.

## Befunde (gemessen)

Die Zahlen stammen aus den READMEs der vier Demos; jede gilt nur unter den genannten Bedingungen.

| Frage | Befund |
|---|---|
| Welcher Regler zählt, Ausgabe Endgröße im Ausbruch? | Eine Ein-Faktor-Zeile genügte für den ersten Platz: R0 führt an 200 von 200 gezogenen Basispunkten (drei Ziehungen; R0 1,2 bis 4, N 100 bis 1000, I0 1 bis 10, θ 1 bis 20 %, exakt, exponentielle Dauer) |
| Dieselbe Frage, Ausgabe Ausbruchsanteil? | Sie genügt nicht: die Zeile nennt I0 nur an 134 von 200 Basispunkten (127 bis 134 in drei Ziehungen, R0 1,2 bis 4). Gegenfall: bei R0 2,5 bis 4 sind es 200 von 200 |
| Nahe an R0 = 1? | Bei R0 1,02 bis 1,4 nennt die Zeile den führenden Regler an 194 bis 195 (Endgröße) bzw. 171 bis 175 (Anteil) von 200: nur eine Quote, kein Urteil |
| Wie viele Läufe je Zelle im Raster? | Am Standardraster (N = 1000, θ = 10 %, R0 1,2 bis 2,4, I0 1 bis 5) sind bei r = 100 im Mittel 95 % der Zellen auf der richtigen Phasenseite; für alle 25 Phasen braucht es dort rund 4800, und alle 25 Ränge sind bei r = 5000 nur in 29 % (Mittel aller Läufe) bzw. 22 % (Ausbruchsanteil) richtig (beim Ausbruchsanteil 67 % bei 100 000 und 99 % bei 2 000 000 Läufen je Zelle) |
| Liegen alle Zellen weit von der Schwelle? | Im Raster R0 1,1 / 3, I0 2 / 3 (vier Zellen, Ausbruchsanteil höchstens 0,26 oder mindestens 0,89) genügten r = 20: alle vier richtig in 98 % der Zufalls-Seeds. Für mehr Zellen oder kleineren Abstand ist nichts gemessen |
| Sind zwei Umsetzungen gleich? | Synchron 81,0 % gegen zufällig 74,9 % Ausbruchsanteil (N = 1000, R0 = 2, I0 = 2, dt = 0,25): „verschieden“ braucht rund 713 Läufe je Seite (Macht 0,8); „gleich innerhalb 0,05“ gegen die exakte Zahl rund 650, innerhalb 0,02 rund 4100 bis 5500 (je nach gemessenem Anteil), wenn die Umsetzung so nah an der exakten Zahl liegt wie die zufällige Reihenfolge |
| Genügen die beiden Muster zum Zurückrechnen von R0 und I0? | Für R0 fast (Streuung × 1,02), für I0 nur teilweise: beim wahren I0 liegt im Mittel 0,46 der Masse (beide Muster) gegen 0,64 mit allen Läufen, ohne Daten 0,20 (N = 300, n = 20, I0 offen 1 bis 5) |
| Ist die angenommene Dauer falsch? | Bei N = 100, I0 = 1 und n = 100 fällt die Abdeckung des 90-%-Intervalls auf 0,893 / 0,817 / 0,721 (R0 1,6 / 2 / 2,96; passendes Modell 0,907 / 0,910 / 0,891); bei n = 20 fällt sie nicht unter die des passenden Modells und zeigt die Verzerrung nicht |
| Hält der Test auf die Endgröße sein Niveau? | Nicht bei wenigen Läufen: in der Nullprobe meldet er bei n = 10 in 8,9 % „verschieden“ (Sollwert 5 %, N = 300) |

## Methodik

Der Fragebogen (Seitenleiste) liefert die Angaben, `apv_regeln.pruefplan` gibt die passenden Karten zurück (Urteil: genügt, genügt nicht, nur Quote, nicht gemessen bzw. hier nicht zitiert; Zusatz). Das Gesamturteil: „genügt nicht“ geht vor „nicht gemessen“, dieses vor „nur Quote“, dieses vor „genügt“.
Experiment 2 zeigt, welche Kennzahl welches Paar trennt; Experiment 3 die Läufe je Urteil (jeder Eintrag mit eigener Frage und eigenen Bedingungen, nicht untereinander vergleichbar); Experiment 4 füllt das Protokoll mit neun Feldern (Frage, Kennzahl, Vergleich, Bedingungen, Toleranz, Läufe mit Einheit, Zufall, Gegenprobe, Grenzen) und lässt es als PDF speichern.
Das Protokoll sagt nur „ausgefüllt“ oder nennt Lücken. Ob die Prüfung gut ist, sagt es nicht.

## Ehrliche Grenzen

* **Die Regeln sind eine Zusammenfassung, keine geprüfte Vorhersage.** Sie sind aus denselben Zahlen abgeleitet, die sie zitieren; an neuen Bedingungen ist keine getestet.
* **Beim Reglervergleich heißt „genügt“ 200 von 200 Basispunkten**; diese Grenze ist eine Setzung dieser Demo, die anderen Regeln haben eigene, ebenfalls gesetzte Schwellen. Das Verdikt der Ein-Faktor-Demo steht schon ab 95 % der Basispunkte auf Grün.
* **„Genügt“ betrifft nur den ersten Platz.** Ein Regler mit kleinem Anteil ist nicht wirkungslos.
* **Ein Modell, gut durchmischt, erfundene Population.** Netze, Raum und andere Dauerverteilungen als die genannten sind nicht gemessen; ABC beim falschen Modell ebenfalls nicht.
* **Nicht jede Zahl ist hier nachgerechnet.** Die Tests rechnen die Phasen-Zahlen des Rasters, die Läufezahlen 713 und 650, die Grenzwerte und die Paare unabhängig nach (`tests/test_oracle_zahlen.py`); die übrigen Zahlen sind nur gegen den Wortlaut der Quelle geprüft.
* **Die Toleranzen** (0,05, 0,02 und 0,005) sind Setzungen, keine Messungen.
* **Der Wortlaut-Vergleich** der Quellen braucht die vier Nachbarordner und wird in der CI dieses Repos übersprungen.

## Bewusst nicht enthalten

Keine eigene Simulation, kein Vergleich mit Daten, keine automatische Bewertung „bestanden“, keine Rechenverfahrenswahl. Ähnliches zeigen Nachbar-Demos und wird hier nicht wiederholt:

* [Sobol-Indizes](https://sebastianhanisch-sobol-indizes-demo.streamlit.app/): wie man globale Indizes schätzt und was das kostet.
* [Mein Simulator besteht alle Tests: Was sagt das?](https://sebastianhanisch-simulator-pruefen-demo.streamlit.app/): welche Prüfarten an einer Ereignissimulation welche Fehler sehen.
* [Synchron, asynchron, mit Rauschen](https://sebastianhanisch-synchron-asynchron-demo.streamlit.app/): derselbe Takt-Gedanke an Conways Spiel des Lebens.
* [Ersatzmodell oder Formel](https://sebastianhanisch-surrogate-queue-demo.streamlit.app/): wann ein Ersatzmodell genügt (hier nicht gemessen).
* [Mittelfeld gegen Agenten: SIR](https://sebastianhanisch-mittelfeld-sir-demo.streamlit.app/) und [Mittelfeld: welches Verfahren?](https://sebastianhanisch-mittelfeld-verfahrenswahl-demo.streamlit.app/): Rechenverfahren statt Prüfhandlungen.
* [Der Monte-Carlo-Schätzer](https://sebastianhanisch-monte-carlo-schaetzer-demo.streamlit.app/), [Abbruchregeln](https://sebastianhanisch-abbruchregeln-demo.streamlit.app/), [Output Analysis](https://sebastianhanisch-output-analysis-demo.streamlit.app/): Läufe, Anhalten, Intervalle.
* [Der Ausbruch, der nicht kommt](https://sebastianhanisch-ausbruch-bleibt-aus-demo.streamlit.app/): was die Dauer der Ansteckung ändert.

## Literatur

Vor Veröffentlichung am Original prüfen (Lesestufe: T = Teile gelesen, K = Kurzfassung).

* Grimm, V. u. a. (2020): The ODD Protocol for Describing Agent-Based and Other Simulation Models: A Second Update. Journal of Artificial Societies and Social Simulation 23(2) 7 (T): beschreibt das Modell, nicht den Prüfdurchlauf.
* Grimm, V. u. a. (2014): TRACE, Dokumentation von Prüfung und Analyse ökologischer Modelle. Ecological Modelling 280, 129–139 (K; die Gliederung ist nicht gelesen).

Die neun Felder des Protokolls sind eine eigene Gliederung.

## Verifikation

Die Suite hat 222 Tests.

* **Regeln** (`tests/test_oracle_regeln.py`): eine von Hand geschriebene zweite Entscheidungstabelle gegen die Regelfunktionen über alle 147 456 Kombinationen des Fragebogens; jeder Zweig wird erreicht.
* **Zahlen** (`tests/test_oracle_zahlen.py`): exakte Verteilung der Endgröße über die Sprungkette (Handrechnung für N = 3), Raster-Zahlen über Binomialsummen, Läufezahlen der Tests über Binomialrechnung, Grenzwerte der synchronen Fassung über eine Fixpunktiteration, Erwartungstreue des Rauschabzugs.
* **Zitate** (`tests/test_zitate.py`): jeder Ausschnitt steht wörtlich im README seiner Quelle; jede Zahl in Karten, Tabellen und Urteilen steht in den genannten Belegen.
* **Verdikte, Protokoll, Presets** (`tests/test_verdicts.py`, `tests/test_protokoll.py`, `tests/test_presets.py`): jede Verdikt-Art, der Fall ohne Effekt, jede Lücke, jedes Preset mit seinen Zweigen.
* **Oberfläche** (`tests/test_app.py`, `tests/test_layout.py`, `tests/test_footer.py`): AppTest für den Start, jedes Preset, jede Auswahl jedes Reglers, Permalink, Protokoll, PDF, fester Kopf, Footer; dazu `tests/test_runtime_imports.py`.
* **Aussagen dieser README** (`tests/test_claims.py`): jede Zahl steht in einem Zitat oder ist aus dem Code gezählt.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App: vier Experimente, Grenzen, mathematische Formulierung |
| `apv_regeln.py` | die sieben Regeln als reine Funktionen |
| `apv_evaluation.py` | Verdikte, Tabelle zu den Paaren, Läufe je Urteil |
| `apv_protokoll.py` | Protokollfelder, Lücken, Vorschlag aus dem Fragebogen |
| `apv_zitate.py`, `apv_baender.json` | wörtliche Ausschnitte aus den vier Quell-READMEs |
| `apv_constants.py`, `apv_presets.py` | Auswahllisten, Presets, Permalink |
| `apv_visualization.py`, `apv_layout.py`, `apv_pdf_export.py` | Abbildung, fester Kopf, PDF |
| `.github/workflows/tests.yml`, `.streamlit/config.toml` | CI, Port und Einstellungen |
| `requirements.txt`, `requirements-dev.txt` | Laufzeit; dazu pytest für die Tests |
| `tests/` | siehe Verifikation |

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py              # Port 9664 (.streamlit/config.toml)
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Agentenmodelle prüfen: Raster bis Protokoll](https://sebastianhanisch.net/konzepte-agentenpruefen.html).
