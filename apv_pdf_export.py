"""PDF-Export (fpdf2): Prüfplan, die zwei Verdikte und das Protokoll. Erst auf Klick erzeugt (die App ruft `erzeuge_pdf` nur dann)."""

from fpdf import FPDF

# Die eingebauten PDF-Schriften kennen nur Latin-1: Zeichen außerhalb werden durch Ersatzschreibweisen ersetzt.
_ERSATZ = {"→": "->", "≥": ">=", "≤": "<=", "θ": "Theta", "∞": "unendlich", "−": "-", "–": "-", "—": "-", "‑": "-", "·": "*", "×": "x",
           "„": '"', "“": '"', "”": '"', "‚": "'", "‘": "'", "’": "'", "±": "+-", "²": "^2", "…": "...", "≈": "~", "p̂": "p", "δ": "delta"}


def latin1(text: str) -> str:
    for a, b in _ERSATZ.items():
        text = text.replace(a, b)
    text = text.replace("**", "")
    return text.encode("latin-1", errors="replace").decode("latin-1")


def erzeuge_pdf(frage: str, plan_verdikt: str, karten: list, experimente: list, protokoll: list, protokoll_verdikt: str) -> bytes:
    """frage: Text der Frage; karten: Regelkarten; experimente: (Titel, Text); protokoll: (Feld, Wert)."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    def block(text, stil="", groesse=9, hoehe=4.8):
        pdf.set_font("Helvetica", stil, groesse)
        pdf.multi_cell(0, hoehe, latin1(text), new_x="LMARGIN", new_y="NEXT")

    block("Agentenmodelle prüfen: welche Prüfung wann?", "B", 15, 9)
    block(f"Frage: {frage}")
    block(plan_verdikt)
    pdf.ln(2)
    for k in karten:
        block(f"{k.regel}: {k.titel}", "B", 10, 5.5)
        block(k.text)
        block(f"Bedingung: {k.bedingung}", "I", 8, 4)
        block(f"Gegenfall: {k.gegenfall}", "I", 8, 4)
        pdf.ln(1.5)
    for titel, text in experimente:
        block(titel, "B", 10, 5.5)
        block(text)
        pdf.ln(1.5)
    block("Prüfprotokoll", "B", 11, 6)
    for feld, wert in protokoll:
        block(f"{feld}: {wert}")
    block(protokoll_verdikt)
    pdf.ln(2)
    block("Modell mit erfundener Population, keine Aussage über reale Seuchen. Die Regeln fassen Messungen zusammen und sind nicht als Vorhersage geprüft. "
          "Sebastian Hanisch - Operations Research und Machine Learning.", "I", 8, 4)
    return bytes(pdf.output())
