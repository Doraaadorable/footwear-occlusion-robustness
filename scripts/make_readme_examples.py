"""Draw the README example figure: the two classes in both media, and the
occluder families at their strongest level on one Handiprint test impression.

The Handiprint preprocessing functions are taken verbatim from the stage
notebook, and the corruptions come from occlusion_families.py, so the panels
show exactly what the models saw. Gains are read from the published test table.

Usage:
    python scripts/make_readme_examples.py ADIDAS.tif NIKE.tif ADIDAS_BLOOD.png NIKE_BLOOD.png
"""
import ast
import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage import filters, measure, morphology

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments/occlusion_generalization"))
import occlusion_families as of  # noqa: E402

PREP_FUNCS = {"frame_to_gray_uint8", "read_gray_uint8", "remove_small", "segment_impression", "to_canvas"}
PREP_CONSTS = {"CANVAS", "SEG_TARGET_H", "INK_LO", "INK_HI", "CLOSE_RADIUS", "MIN_COMPONENT_FRAC", "BORDER_FRAC", "PAD_FRAC"}
PANELS = [("rect_white", 0.8, "White rectangles, 80%\n(training family)"), ("blob_white", 0.8, "Blobs, 80%"),
          ("stripes_white", 0.8, "Stripes, 80%"), ("rect_texture", 0.8, "Textured rect., 80%"),
          ("partial_contact", 0.8, "Partial contact, 80%"), ("noise", 0.3, "Noise, sd 0.3")]
MASK_SEED = 2026


def load_preprocessing():
    nb = json.loads((ROOT / "experiments/handiprint_gpu/Handiprint_GPU_Reproduction.ipynb").read_text())
    env = {"np": np, "Image": Image, "ndi": ndi, "filters": filters, "measure": measure, "morphology": morphology}
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        for node in ast.parse("".join(cell["source"])).body:
            named = (isinstance(node, ast.FunctionDef) and node.name in PREP_FUNCS) or (
                isinstance(node, ast.Assign) and {n.id for n in ast.walk(node.targets[0]) if isinstance(n, ast.Name)} & PREP_CONSTS)
            if named:
                exec(compile(ast.Module([node], []), "handiprint_notebook", "exec"), env)
    missing = PREP_FUNCS - env.keys()
    assert not missing, missing
    return env


def handiprint_canvas(env, path):
    gray = env["read_gray_uint8"](path)
    bbox, info = env["segment_impression"](gray)
    canvas, box, _ = env["to_canvas"](gray, bbox, info["paper_level"])
    return canvas.astype(np.float32) / 255.0, box


def test_gains():
    gains = {}
    with open(ROOT / "experiments/occlusion_generalization/outputs/paired_differences.csv") as f:
        for r in csv.DictReader(f):
            if r["split"] == "test" and r["model"] == "occlusion_augmented":
                gains[(r["family"], round(float(r["level"]), 2))] = 100 * float(r["delta_balanced_accuracy"])
    return gains


def main(adidas_tif, nike_tif, adidas_blood, nike_blood, out=ROOT / "assets/examples.png"):
    env = load_preprocessing()
    adidas, box = handiprint_canvas(env, adidas_tif)
    nike, _ = handiprint_canvas(env, nike_tif)
    gains = test_gains()

    fig, axes = plt.subplots(2, 6, figsize=(12, 5.6), gridspec_kw={"hspace": 0.35, "wspace": 0.15})
    for ax in axes.flat:
        ax.axis("off")
    top = [(adidas, "Adidas, ink"), (nike, "Nike, ink"),
           (np.asarray(Image.open(adidas_blood).convert("RGB")), "Adidas, blood on tile"),
           (np.asarray(Image.open(nike_blood).convert("RGB")), "Nike, blood on tile")]
    for ax, (img, title) in zip(axes[0, 1:5], top):
        ax.imshow(img, cmap="gray", vmin=0, vmax=1)
        ax.set_title(title, fontsize=10)
    for ax, (family, level, title) in zip(axes[1], PANELS):
        rng = of.make_rng(MASK_SEED, "readme_example", family, level, 0)
        img, _ = of.apply_family(adidas, box, family, level, rng)
        ax.imshow(img, cmap="gray", vmin=0, vmax=1)
        ax.set_title(title, fontsize=9.5)
        gain = gains[(family, round(level, 2))]
        color = "#1a7f37" if gain > 5 else ("#cf222e" if gain < -5 else "#57606a")
        ax.text(0.5, -0.04, f"{gain:+.1f} pp", transform=ax.transAxes,
                ha="center", va="top", fontsize=11, color=color, fontweight="bold")
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
    print("wrote", out)


if __name__ == "__main__":
    main(*sys.argv[1:5])
