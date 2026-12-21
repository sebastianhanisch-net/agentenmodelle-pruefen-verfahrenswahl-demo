"""Plotly-Abbildung zu Experiment 3. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import plotly.graph_objects as go

import apv_constants as C


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _wert(v: float) -> str:
    """Zahl für die Beschriftung im deutschen Format."""
    if v >= 1000:
        return f"{v:,.0f}".replace(",", " ")
    text = f"{v:.3f}".rstrip("0").rstrip(".")
    return text.replace(".", ",")


def build_laeufe(eintrag):
    """Die Zahlen eines Eintrags als Balken. Die x-Beschriftungen sind Text, damit Plotly keine lineare Achse anlegt."""
    fig = go.Figure(go.Bar(x=list(eintrag.x), y=list(eintrag.y), marker_color=C.COLOR_WERT, text=[_wert(v) for v in eintrag.y], textposition="auto",
                           hovertemplate="%{x}: %{text}<extra></extra>"))
    fig.update_xaxes(title_text=eintrag.x_titel, type="category")
    fig.update_yaxes(title_text=eintrag.y_titel, type="log" if eintrag.log_y else "linear")
    fig.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
    return lock_axes(fig)
