"""Das Prüfprotokoll: neun Felder, Vorschlag aus dem Fragebogen und eine reine Vollständigkeitsprüfung.

„Ausgefüllt“ heißt nur, dass kein Feld fehlt. Ob die Prüfung gut ist, sagt das Protokoll nicht; es gibt kein „bestanden“."""

import apv_constants as C
import apv_regeln as R

FELDER = ("frage", "kennzahl", "vergleich", "bedingungen", "toleranz", "laeufe", "zufall", "gegenprobe", "grenzen")
NAMEN = {
    "frage": "Frage", "kennzahl": "Kennzahl", "vergleich": "Vergleich", "bedingungen": "Bedingungen", "toleranz": "Toleranz",
    "laeufe": "Läufe mit Einheit", "zufall": "Zufall", "gegenprobe": "Gegenprobe", "grenzen": "Grenzen",
}
HILFE = {
    "frage": "Was soll die Prüfung beantworten?",
    "kennzahl": "Welche Zahl wird verglichen? Sie muss den vermuteten Unterschied zeigen können.",
    "vergleich": "Womit wird verglichen: exakte Rechnung, Grenzwert, zweite Umsetzung oder Daten?",
    "bedingungen": "N, R0, I0, Schwelle θ, Schrittweite, Anfang, Dauerverteilung.",
    "toleranz": "Nur bei einer Gleichheitsfrage: welche Abweichung gilt noch als gleich?",
    "laeufe": "Wie viele, und was wird gezählt?",
    "zufall": "Zufalls-Seeds; getrennte Seeds zum Abstimmen und zum Messen.",
    "gegenprobe": "Ein Fall, in dem nichts gefunden werden darf, und einer mit eingebautem Unterschied.",
    "grenzen": "Was die Prüfung nicht abdeckt.",
}
ENTFAELLT = "entfällt"

# Zustand je Feld im Formular (Widget-Schlüssel) und sein Leerwert
LEER = {"p_frage": "", "p_kennzahl": "", "p_vergleich": "", "p_bedingungen": "", "p_gleichheit": False, "p_toleranz": "", "p_laeufe": "", "p_einheit": "",
        "p_zufall": "", "p_getrennt": False, "p_gegenprobe": [], "p_grenzen": ""}

# Zweig der Regel -> (Läufe, Einheit): nur dort, wo eine Läufezahl gemessen ist
LAEUFE_JE_ZWEIG = {
    "r3_phase": ("100", "Läufe je Zelle"), "r3_alle": ("4800", "Läufe je Zelle"), "r3_weit": ("20", "Läufe je Zelle"),
    "r5_end": ("1000", "Läufe je Seite"),
}


def _hat_zahl(text: str) -> bool:
    return any(ch.isdigit() for ch in text)


def luecken(f: dict) -> list:
    """Namen der fehlenden oder unvollständigen Felder, in der Reihenfolge des Formulars."""
    fehlt = []
    for feld in ("frage", "kennzahl", "vergleich", "bedingungen"):
        if not str(f.get(f"p_{feld}", "")).strip():
            fehlt.append(NAMEN[feld])
    if f.get("p_gleichheit") and not _hat_zahl(str(f.get("p_toleranz", ""))):
        fehlt.append("Toleranz (eine Gleichheitsfrage braucht eine Zahl)")
    if not _hat_zahl(str(f.get("p_laeufe", ""))) or not f.get("p_einheit"):
        fehlt.append("Läufe mit Einheit")
    if not str(f.get("p_zufall", "")).strip():
        fehlt.append("Zufall")
    elif not f.get("p_getrennt"):
        fehlt.append("Zufall (Abstimmen und Messen nicht getrennt)")
    if not f.get("p_gegenprobe"):
        fehlt.append("Gegenprobe")
    if not str(f.get("p_grenzen", "")).strip():
        fehlt.append("Grenzen")
    return fehlt


def protokoll_zeilen(f: dict) -> list:
    """Die neun Felder als (Name, Wert) für Anzeige und PDF; ohne Gleichheitsfrage steht bei Toleranz „entfällt“."""
    def t(schluessel):
        return str(f.get(schluessel, "")).strip() or "-"

    laeufe = " ".join(x for x in (str(f.get("p_laeufe", "")).strip(), str(f.get("p_einheit", ""))) if x) or "-"
    zufall = t("p_zufall") + ("; Abstimmen und Messen getrennt" if f.get("p_getrennt") else "")
    return [
        (NAMEN["frage"], t("p_frage")), (NAMEN["kennzahl"], t("p_kennzahl")), (NAMEN["vergleich"], t("p_vergleich")), (NAMEN["bedingungen"], t("p_bedingungen")),
        (NAMEN["toleranz"], t("p_toleranz") if f.get("p_gleichheit") else ENTFAELLT), (NAMEN["laeufe"], laeufe), (NAMEN["zufall"], zufall),
        (NAMEN["gegenprobe"], ", ".join(f.get("p_gegenprobe") or []) or "-"), (NAMEN["grenzen"], t("p_grenzen")),
    ]


def verdict_protokoll(f: dict) -> tuple:
    fehlt = luecken(f)
    if fehlt:
        return "warning", f"**Lücken:** {', '.join(fehlt)}."
    return "info", "**Ausgefüllt.** Jedes Feld hat einen Eintrag. Ob die Prüfung gut ist, sagt das nicht."


def vorschlag(e: R.Eingaben, karten: list) -> dict:
    """Feldwerte aus den Angaben des Fragebogens. Zufall, Gegenprobe und Grenzen bleiben leer: die muss man selbst festlegen."""
    f = dict(LEER)
    f["p_frage"] = C.FRAGE_TEXT[e.frage]
    teile = [f"N = {e.agenten}", f"Dauer {C.DAUER_TEXT[e.dauer]}"]
    if e.frage == "regler":
        f["p_kennzahl"] = f"{C.AUSGABE_TEXT[e.ausgabe]}: der führende Regler"
        teile.append(C.BEREICH_TEXT[e.bereich])
    elif e.frage == "raster":
        f["p_kennzahl"] = C.ANSPRUCH_TEXT[e.anspruch]        # Vergleich bleibt leer: der Fragebogen fragt beim Raster nicht nach einer exakten Zahl
        teile.append(C.LAGE_TEXT[e.lage])
    elif e.frage == "gleich":
        f["p_kennzahl"] = C.AUSGABE_TEXT[e.ausgabe]
        f["p_vergleich"] = "exakt" if e.wahrheit == "bekannt" else "zweite Umsetzung"
        f["p_gleichheit"] = True
        f["p_toleranz"] = f"{e.toleranz:g}".replace(".", ",") if e.ausgabe == "anteil" else "0,005"
        teile.append(f"Schrittweite {e.dt:g}".replace(".", ","))
    else:
        f["p_kennzahl"] = "Ausbruchsanteil und Endgröße im Ausbruch (Muster)"
        f["p_vergleich"] = "Daten"
        teile += [f"I0 {C.I0MODUS_TEXT[e.i0mode]}", f"{e.nlaeufe} Läufe je Beobachtung"]
    f["p_bedingungen"] = "; ".join(teile)
    for karte in karten:
        if karte.zweig == "r5_wahrheit":
            f["p_laeufe"], f["p_einheit"] = ("650" if e.toleranz == 0.05 else "4100 bis 5500"), "Läufe auf der Messseite"
        elif karte.zweig in LAEUFE_JE_ZWEIG:
            f["p_laeufe"], f["p_einheit"] = LAEUFE_JE_ZWEIG[karte.zweig]
    return f
