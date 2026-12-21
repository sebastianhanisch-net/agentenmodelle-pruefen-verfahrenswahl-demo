"""Agentenmodelle prüfen: welche Prüfung wann? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Fragebogen, Prüfplan und Prüfprotokoll für ein Agentenmodell (Ansteckung unter N erfundenen Agenten). Die Demo rechnet kein Modell und würfelt nicht: Sie ordnet
Messungen aus vier Vorgänger-Demos (apv_baender.json) der Frage zu, die man stellt. Aufbau und Regeln stehen im DEMO-PLAYBOOK.md (§2).

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import apv_constants as C
import apv_evaluation as ev
import apv_protokoll as P
import apv_regeln as R
import apv_visualization as V
import apv_zitate as Z
from apv_layout import dunkles_design, kopf_css
from apv_pdf_export import erzeuge_pdf
from apv_presets import init_session_state_defaults, load_permalink_settings, options, sidebar_presets, sync_query_params

st.set_page_config(page_title="Agentenmodelle prüfen: welche Prüfung wann? – Sebastian Hanisch", layout="wide")


def _uebernehmen(eingaben):
    """Callback: die Protokollfelder aus den Angaben des Fragebogens füllen (vor dem Zeichnen der Felder)."""
    st.session_state.update(P.vorschlag(eingaben, R.pruefplan(eingaben)))


def _leeren():
    st.session_state.update(P.LEER)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in apv_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧭 Agentenmodelle prüfen: welche Prüfung wann?")
st.markdown(
    """
Diese Demo behandelt vier Fragen beim Prüfen eines **Agentenmodells**: welcher Regler zählt, wie viele Läufe ein Parameterraster braucht, ob zwei Programme dasselbe tun und welche Parameter
zu den Beobachtungen passen. Sie sagt für jede dieser Fragen, **welche Prüfung in den gemessenen Fällen reichte**, und lässt daraus ein **Prüfprotokoll** entstehen. Die Zahlen, gemessen
oder exakt gerechnet, stammen aus vier Demos an derselben Ansteckung (zeitstetig, bei zwei Umsetzungen in Zeitschritten): **Ansteckung unter N Agenten** in einer erfundenen Population,
also keine Aussage über reale Seuchen. Der **Ausbruchsanteil** ist der Anteil der Läufe mit Ausbruch, die **Endgröße im Ausbruch** ist die mittlere Zahl der je Infizierten in diesen
Läufen als Anteil an N. Weiter unten: **🚧 Wo die Annahmen enden**, der Expander **📐 Mathematische Formulierung**
und **⚠️ Annahmen, Grenzen und bekannte Probleme**.
"""
)

with st.expander("So funktioniert die Verfahrenswahl", expanded=True):
    st.markdown(
        """
1. **Frage wählen** (Seitenleiste) und die Bedingungen angeben: Ausgabe, Bereich, Agentenzahl, Dauer der Ansteckung und so weiter.
2. **Prüfplan lesen:** passende Regeln mit Zahl, Bedingung und Gegenfall. Bei den abgefragten Bedingungen sagt die Demo auch, wann **nicht gemessen** ist oder sie eine Messung **nicht zitiert**.
   I0, R0 und Schwelle fragt der Bogen nur teilweise ab.
3. **Protokoll ausfüllen:** neun Felder halten fest, was vor der Messung feststehen soll. Das Protokoll sagt „ausgefüllt“ oder nennt Lücken, nie „bestanden“.

Die Regeln sind eine **Zusammenfassung** der Messungen, keine geprüfte Vorhersage: An neuen Bedingungen ist keine davon getestet.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Fragebogen (Experiment 1)")
    frage = st.radio("Frage", options("frage_radio"), format_func=C.FRAGE_TEXT.get, key="frage_radio")
    agenten = st.radio("Agenten N", options("agenten_radio"), key="agenten_radio", horizontal=True, help="Größe der Population Ihres Modells.")
    dauer = st.radio("Dauer der Ansteckung", options("dauer_radio"), format_func=C.DAUER_TEXT.get, key="dauer_radio",
                     help="Die Messungen setzen eine zufällige Dauer voraus (exponentiell, in Zeitschritten geometrisch); nur beim Zurückrechnen ist auch eine feste Dauer gemessen (N = 100).")
    ausgabe = st.radio("Ausgabe oder Kennzahl", options("ausgabe_radio"), format_func=C.AUSGABE_TEXT.get, key="ausgabe_radio", disabled=frage not in ("regler", "gleich"))
    st.markdown("**Nur „Welcher Regler zählt?“**")
    bereich = st.selectbox("R0-Bereich, den Sie variieren", options("bereich_select"), format_func=C.BEREICH_TEXT.get, key="bereich_select", disabled=frage != "regler",
                           help="R0 ist die mittlere Zahl der Ansteckungen eines Infizierten, solange fast alle anfällig sind. Gemeint ist der variierte Bereich, nicht der Basispunkt.")
    simulation = st.toggle("Jede Auswertung ist selbst eine Simulation", key="simulation_toggle", disabled=frage != "regler",
                           help="Sind die Ausgaben nicht exakt berechnet, sondern aus Läufen geschätzt?")
    st.markdown("**Nur Parameterraster**")
    anspruch = st.radio("Was soll stimmen?", options("anspruch_radio"), format_func=C.ANSPRUCH_TEXT.get, key="anspruch_radio", disabled=frage != "raster",
                        help="Eine Zelle gehört zur Ausbruchsphase, wenn der Ausbruchsanteil mindestens 0,5 beträgt.")
    lage = st.radio("Lage der Zellen", options("lage_radio"), format_func=C.LAGE_TEXT.get, key="lage_radio", disabled=frage != "raster")
    st.markdown("**Nur zwei Umsetzungen**")
    wahrheit = st.radio("Ist die Wahrheit bekannt?", options("wahrheit_radio"), format_func=C.WAHRHEIT_TEXT.get, key="wahrheit_radio", disabled=frage != "gleich")
    toleranz = st.radio("Toleranz für „gleich“ (Ausbruchsanteil)", options("toleranz_radio"), format_func=lambda v: f"{v:g}".replace(".", ","), key="toleranz_radio", horizontal=True,
                        disabled=frage != "gleich" or ausgabe != "anteil", help="Eine Setzung, keine Messung. Für die Endgröße ist sie fest auf 0,005 gesetzt.")
    dt = st.radio("Schrittweite dt", options("dt_radio"), format_func=lambda v: f"{v:g}".replace(".", ","), key="dt_radio", horizontal=True, disabled=frage != "gleich",
                  help="Länge eines Zeitschritts; die mittlere Ansteckungsdauer ist 1.")
    st.markdown("**Nur Zurückrechnen**")
    i0mode = st.radio("Zahl der Anfangsinfizierten I0", options("i0mode_radio"), format_func=C.I0MODUS_TEXT.get, key="i0mode_radio", horizontal=True, disabled=frage != "zurueck")
    nlaeufe = st.radio("Läufe je Beobachtung n", options("nlaeufe_radio"), key="nlaeufe_radio", horizontal=True, disabled=frage != "zurueck")
    st.header("🔬 Experiment 2")
    tab = st.radio("Vergleich", options("tab_radio"), format_func=C.TABELLE_TEXT.get, key="tab_radio")
    paar = st.selectbox("Paar (nur Vergleich A)", options("paar_select"), format_func=C.PAAR_TEXT.get, key="paar_select", disabled=tab != "A")
    kennzahl2 = st.radio("Kennzahl des Tests", options("kennzahl2_radio"), format_func=C.AUSGABE_TEXT.get, key="kennzahl2_radio")
    st.header("🔬 Experiment 3")
    urteil = st.selectbox("Welches Urteil wollen Sie fällen?", options("urteil_select"), format_func=C.URTEIL_TEXT.get, key="urteil_select")

sync_query_params({"frage_radio": frage, "agenten_radio": int(agenten), "dauer_radio": dauer, "ausgabe_radio": ausgabe, "bereich_select": bereich,
                   "simulation_toggle": bool(simulation), "anspruch_radio": anspruch, "lage_radio": lage, "wahrheit_radio": wahrheit, "toleranz_radio": float(toleranz),
                   "dt_radio": float(dt), "i0mode_radio": i0mode, "nlaeufe_radio": int(nlaeufe), "tab_radio": tab, "paar_select": paar, "kennzahl2_radio": kennzahl2,
                   "urteil_select": urteil})

eingaben = R.Eingaben(frage, ausgabe, bereich, int(agenten), dauer, bool(simulation), anspruch, lage, wahrheit, float(toleranz), float(dt), i0mode, int(nlaeufe))

# --- Experiment 1 (Primäransicht) ----------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 1: Vom Fragebogen zum Prüfplan")
st.caption(f"Frage: **{C.FRAGE_TEXT[frage]}** Die Angaben stehen in der Seitenleiste.")
karten = R.pruefplan(eingaben)
art1, text1 = ev.verdict_plan(karten)
getattr(st, art1)(text1)

STATUS_TEXT = {R.GENUEGT: "genügt", R.DAZU: "genügt nicht", R.QUOTE: "nur Quote", R.OFFEN: "nicht gemessen", R.ZUSATZ: "Zusatz"}
for karte in karten:
    with st.container(border=True):
        st.markdown(f"**{karte.regel} · {karte.titel}** ({STATUS_TEXT[karte.status] if karte.zitiert else 'hier nicht zitiert'})")
        st.markdown(karte.text)
        st.caption(f"Bedingung: {karte.bedingung}")
        st.caption(f"Gegenfall: {karte.gegenfall}")
        st.caption(f"Gemessen in: {Z.link(karte.demo)}")

st.markdown("---")

# --- Experiment 2 ----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Welche Kennzahl trennt welches Paar?")
st.caption(ev.TABELLE_A_BEDINGUNG if tab == "A" else ev.TABELLE_B_BEDINGUNG)
st.dataframe(ev.tabelle_zeilen(tab), hide_index=True, width="stretch")
art2, text2 = ev.verdict_paar(tab, paar, kennzahl2)
getattr(st, art2)(text2)
demo2 = "kalibrieren" if tab == "A" else "umsetzungen"
st.caption(f"Zahlen gemessen in: {Z.link(demo2)}. Die zwei Tabellen haben eigene Bedingungen; ihre Zahlen werden nicht miteinander verglichen.")
st.markdown("---")

# --- Experiment 3 ----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 3: Wie viele Läufe für welches Urteil?")
eintrag = ev.LAEUFE[urteil]
art3, text3 = ev.verdict_laeufe(urteil)
getattr(st, art3)(text3)
st.plotly_chart(V.build_laeufe(eintrag), width="stretch", key="chart_laeufe")
st.caption(f"Bedingung: {eintrag.bedingung} {ev.HINWEIS_EINHEITEN} Gemessen in: {Z.link(eintrag.demo)}.")
st.markdown("---")

# --- Experiment 4: das Protokoll --------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 4: Das Prüfprotokoll ausfüllen")
st.caption("Neun Felder, die vor der Messung feststehen sollen. Verglichen wird nichts und gerechnet wird nichts: Das Protokoll zeigt nur, was fehlt. "
           "Die Population ist erfunden: auch ein Vergleich mit „Daten“ sagt hier nur etwas über die Rechnung, nicht über eine Wirklichkeit (siehe unten).")
for schluessel, leer in P.LEER.items():
    st.session_state.setdefault(schluessel, leer)
k1, k2 = st.columns(2)
k1.button("📋 Aus dem Fragebogen übernehmen", on_click=_uebernehmen, args=(eingaben,), help="Füllt, was der Fragebogen weiß. Zufall, Gegenprobe und Grenzen bleiben leer.")
k2.button("🧹 Felder leeren", on_click=_leeren)
links, rechts = st.columns(2)
with links:
    st.text_input("1. Frage", key="p_frage", help=P.HILFE["frage"])
    st.text_input("2. Kennzahl", key="p_kennzahl", help=P.HILFE["kennzahl"])
    st.selectbox("3. Vergleich", C.VERGLEICHE, key="p_vergleich", help=P.HILFE["vergleich"], format_func=lambda v: v or "bitte wählen")
    st.text_area("4. Bedingungen", key="p_bedingungen", help=P.HILFE["bedingungen"])
    st.checkbox("Es ist eine Gleichheitsfrage", key="p_gleichheit")
    if st.session_state["p_gleichheit"]:
        st.text_input("5. Toleranz", key="p_toleranz", help=P.HILFE["toleranz"])
    else:
        st.text_input("5. Toleranz", value=P.ENTFAELLT, disabled=True, key="p_toleranz_entfaellt", help=P.HILFE["toleranz"])
with rechts:
    st.text_input("6. Läufe (Zahl)", key="p_laeufe", help=P.HILFE["laeufe"])
    st.selectbox("6. Einheit der Läufe", C.EINHEITEN, key="p_einheit", format_func=lambda v: v or "bitte wählen")
    st.text_input("7. Zufalls-Seeds", key="p_zufall", help=P.HILFE["zufall"])
    st.checkbox("Zum Abstimmen und zum Messen getrennte Seeds", key="p_getrennt")
    st.multiselect("8. Gegenprobe", C.GEGENPROBEN, key="p_gegenprobe", help=P.HILFE["gegenprobe"])
    st.text_area("9. Grenzen", key="p_grenzen", help=P.HILFE["grenzen"])
werte = {k: st.session_state.get(k, v) for k, v in P.LEER.items()}
art4, text4 = P.verdict_protokoll(werte)
getattr(st, art4)(text4)
st.caption(f"Verwandt: Wann man eine Simulation anhalten darf, zeigt {Z.nachbar('abbruchregeln', 'Abbruchregeln')}; ob ein Intervall aus Läufen sein Versprechen hält, zeigt "
           f"{Z.nachbar('output-analysis', 'Output Analysis')}. Zur Beschreibung des Modells selbst dient das ODD-Protokoll, zur Dokumentation von Test und Analyse TRACE (Angaben im Expander unten).")

if st.button("📄 PDF erstellen", help="Prüfplan, die zwei Verdikte und das Protokoll."):
    st.session_state["pdf"] = ((eingaben, tab, paar, kennzahl2, urteil, str(werte)),
                               erzeuge_pdf(C.FRAGE_TEXT[frage], text1, karten, [("Experiment 2: Kennzahl und Paar", text2), ("Experiment 3: Läufe je Urteil", text3)],
                                           P.protokoll_zeilen(werte), text4))
# nur zu den Angaben anbieten, mit denen es erzeugt wurde: nach einer Änderung gilt das alte PDF nicht mehr
if st.session_state.get("pdf", (None, None))[0] == (eingaben, tab, paar, kennzahl2, urteil, str(werte)):
    st.download_button("⬇️ PDF herunterladen", st.session_state["pdf"][1], file_name="pruefprotokoll.pdf", mime="application/pdf")
st.markdown("---")

# --- Verifizieren gegen Validieren -------------------------------------------------------------------------------------------------------------

st.subheader("🔎 Verifizieren ist nicht Validieren")
st.markdown(
    f"""
**Verifizieren** fragt, ob die Rechnung tut, was das Modell vorschreibt. **Validieren** fragt, ob das Modell zur Wirklichkeit passt. Eine exakte Rechnung (ein **Orakel**) prüft nur das Erste.
Beim passenden Dauermodell hält das 90-%-Intervall beim Zurückrechnen sein Versprechen ungefähr (Abdeckung 0,906 / 0,902 / 0,899 bei n = 20 und 0,907 / 0,910 / 0,891 bei n = 100, N = 100, I0 = 1);
über ein **falsches** Dauermodell sagt das nichts (Regel R7). Die Population ist erfunden: auch ein Vergleich mit „Daten“ sagt hier nur etwas über die Rechnung, nicht über eine Wirklichkeit.
Wie Prüfarten an einer Ereignissimulation Unterschiede finden oder verpassen, zeigt {Z.nachbar('simulator-pruefen', 'Mein Simulator besteht alle Tests')} und wird hier nicht nachgebaut.
"""
)
st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    f"""
| Annahme | Was passiert, wenn sie verletzt ist |
|---|---|
| **Gut durchmischt:** jeder trifft jeden mit gleicher Rate | Mit Raum oder Netz ist nichts gemessen. |
| **Zufällige Dauer der Ansteckung** | Andere Dauern sind nur beim Zurückrechnen gemessen (feste Dauer, N = 100); sonst „nicht gemessen“. |
| **Die gemessene Zelle** (Agentenzahl, Dauer, Schrittweite, Bereich) | Außerhalb der abgefragten Bedingungen heißt die Antwort „nicht gemessen“. I0, R0 und Schwelle fragt der Bogen nur teilweise ab: prüfen Sie die Bedingung auf jeder Karte selbst. |
| **Ein kleines Modell mit bekannter Wahrheit** | Bei den meisten Agentenmodellen gibt es keine exakte Rechnung; dann fehlt der Vergleich „exakt“, und die Läufezahlen hier sind keine Vorhersage. |
| **Ersatzmodelle** | Wann ein Ersatzmodell genügt, ist hier nicht gemessen; Messungen an einer Warteschlange zeigt {Z.nachbar('surrogate-queue', 'Ersatzmodell oder Formel')}. |
| **Rechenverfahren** | Welches Verfahren ein Modell rechnen soll, ist eine andere Frage: {Z.nachbar('mittelfeld-verfahrenswahl', 'Mittelfeld: welches Verfahren?')}. |

Verwandte Demos: {Z.nachbar('sobol-indizes', 'Sobol-Indizes')} (Indizes schätzen und ihr Preis), {Z.nachbar('mittelfeld-sir', 'Gleichung gegen Agenten')} (Läufe für einen Unterschied),
{Z.nachbar('monte-carlo-schaetzer', 'Der Monte-Carlo-Schätzer')} (Fehler einer Schätzung), {Z.nachbar('synchron-asynchron', 'Synchron gegen asynchron')} (derselbe Takt-Gedanke an Life),
{Z.nachbar('ausbruch-bleibt-aus', 'Der Ausbruch, der nicht kommt')} (Dauer der Ansteckung). Die vier Demos, aus denen die Zahlen stammen: {Z.link('raster')}, {Z.link('faktor')},
{Z.link('kalibrieren')}, {Z.link('umsetzungen')}.
"""
)
st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind ein Modell, eine Frage und Bedingungen; gesucht ist, welche Prüfung dafür reicht und mit wie vielen Läufen. Die Demo rechnet nichts, sie ordnet Messungen zu.

| Symbol | Bedeutung |
|---|---|
| $N$, $I_0$ | Zahl der Agenten, Zahl der Anfangsinfizierten |
| $R_0$ | Ansteckungszahl: Rate $R_0/N$ je Paar (infiziert, anfällig), mittlere Dauer 1 |
| $Z$ | Endgröße eines Laufs (Zahl der je Infizierten einschließlich $I_0$) |
| $\theta$ | Ausbruch, wenn $Z \ge \theta N$ |
| $\mathrm{AA}$, $\mathrm{EA}$ | Ausbruchsanteil $P(Z \ge \theta N)$; Endgröße im Ausbruch $\mathbb{E}[Z \mid Z \ge \theta N]/N$ |
| $\mathrm{ST}$ | Gesamtindex eines Reglers: Anteil der Varianz samt aller Wechselwirkungen |
| $k$ | Läufe je Auswertung |
| $\hat p$ | Anteil aus $k$ bzw. $n$ Läufen |
| $n$, $\delta$ | Läufe je Seite, Toleranz |

**Rauschen abziehen.** Ist jede Auswertung aus $k$ Läufen geschätzt, ist $\hat p(1-\hat p)/(k-1)$ erwartungstreu für die Varianz von $\hat p$.

**„Verschieden“** (zwei Stichproben): $z = (\hat p_1 - \hat p_2)/\sqrt{2\bar p(1-\bar p)/n}$, gemeldet bei $|z| > 1{,}96$.

**„Gleich innerhalb $\delta$“** (zwei einseitige Tests): $(\hat p_1 - \hat p_2 + \delta)/s > 1{,}645$ und $(\delta - \hat p_1 + \hat p_2)/s > 1{,}645$ mit $s^2 = [\hat p_1(1-\hat p_1) + \hat p_2(1-\hat p_2)]/n$.
Gegen eine bekannte Zahl steht nur eine Stichprobe. **Macht** ist der Anteil der Wiederholungen, in denen der Test das Richtige meldet.

**Gesamturteil.** Aus den Karten eines Plans: „genügt nicht“ geht vor „nicht gemessen“, dieses vor „nur Quote“, dieses vor „genügt“; Zusatzregeln ändern das Urteil nicht.

**Literatur** (vor Veröffentlichung am Original prüfen; Lesestufe in Klammern: T = Teile gelesen, K = Kurzfassung, S = Suchtreffer): Grimm u. a. (2020), ODD, *Journal of Artificial Societies and
Social Simulation* 23(2), 7 (T); Grimm u. a. (2014), TRACE, *Ecological Modelling* 280, 129–139 (K; die Gliederung der Dokumentation ist nicht gelesen). Die neun Felder sind eine eigene Gliederung.
        """
    )

with st.expander("⚠️ Annahmen, Grenzen und bekannte Probleme"):
    st.markdown(
        """
**Annahmen:** Die Zahlen stammen aus vier Demos an derselben Ansteckung (gut durchmischt, alle Agenten gleich, erfundene Population; zeitstetig, bei zwei Umsetzungen in Zeitschritten;
ein Teil ist exakt gerechnet). Sie werden wörtlich zitiert, nicht neu gerechnet.

**Grenzen:** Die Regeln sind aus denselben Zahlen abgeleitet, die sie zitieren; an neuen Bedingungen ist keine geprüft. Netze, Raum, andere Dauerverteilungen als die genannten, ein Test auf die ganze Verteilung
und ABC beim falschen Modell sind nicht gemessen. Die Läufezahlen zum Vergleich zweier Umsetzungen stammen aus synchron gegen zufällig und aus dem Vergleich mit der exakten Zahl.

**Bekannte Probleme und Unsicherheiten:** Jede Zahl gilt nur unter ihrer Bedingung; ein Wert mit einem anderen verglichen, der andere Bedingungen oder andere Läufe zählt, sagt nichts.
Die Schwellen („genügt“ beim Reglervergleich nur bei 200 von 200, bei den anderen Regeln eigene) und die Wahl der Toleranzen sind Setzungen.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Agentenmodelle prüfen: Raster bis Protokoll](https://sebastianhanisch.net/konzepte-agentenpruefen.html)."
)
