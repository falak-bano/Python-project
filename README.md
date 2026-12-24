# ◐ LumaForge — Advanced Image Enhancement Studio

A modern dark-themed desktop app (CustomTkinter) on top of a clean, testable OpenCV/NumPy engine.
Non-destructive pipeline · live preview · before/after slider · batch mode · CLI.

## Quick start
```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py                                          # GUI
python cli.py photo.jpg -o out.png --auto --scale 2     # headless
pytest                                                  # engine tests
```
> Linux: if `tkinter` is missing → `sudo apt install python3-tk`

## Features
| Group | Tools |
|---|---|
| Light | Exposure, Brightness/Contrast, Gamma, Shadows/Highlights |
| Color | Auto White Balance (gray-world), Temperature/Tint, Saturation + smart Vibrance |
| Restoration | Dehaze (Dark Channel Prior + guided filter), Low-Light Boost (Retinex-style), Non-local-means Denoise |
| Detail | CLAHE, Clarity, Unsharp Mask with threshold |
| Effects | Vignette (dark or light) |
| Studio | Auto Enhance (image analysis), presets (built-in + your own), undo/redo, per-filter bypass switch, live histogram, quality metrics, zoom/pan, batch, export with 1–4× upscale |

## Structure
```
lumaforge/
├── main.py                 # GUI entry point
├── cli.py                  # single-file & folder CLI
├── requirements.txt  pytest.ini
├── lumaforge/
│   ├── core/               # UI-independent engine
│   │   ├── base.py         # Filter, Param, registry
│   │   ├── pipeline.py     # ordered pipeline, snapshots, preset (de)serialisation
│   │   ├── history.py      # undo / redo
│   │   ├── analysis.py     # metrics + auto_settings()
│   │   ├── presets.py      # built-in + ~/.lumaforge/presets/*.json
│   │   ├── upscale.py      # Lanczos + detail, optional DNN super-res
│   │   ├── batch.py        # threaded folder processing
│   │   └── io.py           # EXIF-aware load/save
│   ├── filters/            # tone · color · detail · restoration · effects
│   └── ui/                 # theme · widgets · dialogs · app
└── tests/test_core.py
```

## Add your own filter (≈10 lines — the UI builds itself)
```python
# lumaforge/filters/effects.py
@register
class Grayscale(Filter):
    name, label, category, order = "gray", "Black & White", "Effects", 210
    params = (Param("amount", "Amount", 0, 100, 0),)
    def apply(self, img, amount):
        g = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        return cv2.addWeighted(img, 1 - amount/100, g, amount/100, 0)
```
Rule: the default value of every param must be the *neutral* value (filter is skipped when all params are default).

## Design notes
- **Preview ≙ export:** the preview runs on a ≤1600 px copy; pixel-based radii are multiplied by `Filter.scale`, others are relative to image size, so exports match what you saw.
- **Responsive:** renders are debounced and run in a worker thread; stale requests are coalesced.
- **Optional AI upscaling:** `pip install opencv-contrib-python`, download an ESPCN/EDSR `.pb` model and pass `model_path` to `upscale()`.
- Ideas to extend: ONNX Real-ESRGAN / face restoration, drag-and-drop (`tkinterdnd2`), RAW support (`rawpy`), LUT import.

## Shortcuts
`Ctrl+O` open · `Ctrl+S` export · `Ctrl+Z` / `Ctrl+Y` undo / redo
