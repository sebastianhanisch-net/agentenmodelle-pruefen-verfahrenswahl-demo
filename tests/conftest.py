"""Gemeinsames für die Tests: Projektordner auf den Importpfad."""

import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Gesperrte Regler nimmt Streamlit keinen Wert ab; diese Presets (Name) geben sie frei.
FREIGABE = {
    "anspruch_radio": "Raster: alle Phasen", "lage_radio": "Raster: alle Phasen",
    "wahrheit_radio": "Zwei Umsetzungen: gleich?", "dt_radio": "Zwei Umsetzungen: gleich?", "toleranz_radio": "Zwei Umsetzungen: gleich?",
    "i0mode_radio": "Zurückrechnen: I0 offen", "nlaeufe_radio": "Zurückrechnen: I0 offen",
}
