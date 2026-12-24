"""Headless usage:
    python cli.py photo.jpg -o out.png --preset "Vivid Pop" --scale 2
    python cli.py ./photos -o ./enhanced --auto --workers 8
"""
import argparse
import sys
from pathlib import Path

from lumaforge.core.analysis import auto_settings
from lumaforge.core.batch import process_folder
from lumaforge.core.io import load_image, save_image
from lumaforge.core.pipeline import Pipeline
from lumaforge.core.presets import list_presets
from lumaforge.core.upscale import upscale


def main():
    ap = argparse.ArgumentParser(description="LumaForge command-line enhancer")
    ap.add_argument("input", help="image file or folder")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--preset", help="preset name (see --list)")
    ap.add_argument("--auto", action="store_true", help="analyse each image and auto-enhance")
    ap.add_argument("--scale", type=float, default=1, help="upscale factor")
    ap.add_argument("--quality", type=int, default=95)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--list", action="store_true", help="list presets and exit")
    a = ap.parse_args()

    presets = list_presets()
    if a.list:
        print("\n".join(presets)); return
    if a.preset and a.preset not in presets:
        sys.exit(f"Unknown preset '{a.preset}'. Available: {', '.join(presets)}")

    src = Path(a.input)
    if src.is_dir():
        settings = presets.get(a.preset, {})
        res = process_folder(src, a.output, settings, a.scale, Path(a.output).suffix.lstrip(".") or "png",
                             a.quality, a.workers, lambda d, t, n: print(f"[{d}/{t}] {n}"))
        bad = [r for r in res if r[1]]
        print(f"Done. {len(res) - len(bad)} ok, {len(bad)} failed")
        return

    img = load_image(src)
    pipe = Pipeline()
    pipe.load_dict(auto_settings(img) if a.auto else presets.get(a.preset, {}))
    save_image(a.output, upscale(pipe.process(img), a.scale), a.quality)
    print("Saved", a.output)


if __name__ == "__main__":
    main()
