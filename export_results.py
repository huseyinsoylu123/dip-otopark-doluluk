import csv
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "data" / "labels.csv"
ROIS_PATH = BASE_DIR / "rois.json"
REF_PATH = BASE_DIR / "data" / "train" / "train_K1_img01.jpeg"
OUT_DIR = BASE_DIR / "outputs"
VIS_DIR = OUT_DIR / "vis_test"
P_COLS = ["p1", "p2", "p3", "p4", "p5", "p6"]
BEST_THR = 35.75


def load_gray_aligned(img_path: Path, target_wh: tuple[int, int] | None = None):
    with Image.open(img_path) as im:
        im = ImageOps.exif_transpose(im).convert("L")
        if target_wh is not None and im.size != target_wh:
            im = im.resize(target_wh, Image.Resampling.BILINEAR)
        blurred = im.filter(ImageFilter.GaussianBlur(radius=1.5))
        return np.asarray(blurred, dtype=np.float32), im.size


def inner_box(box: list[int], w: int, h: int, inset_ratio: float = 0.14):
    x1, y1, x2, y2 = box
    mx = int(round((x2 - x1) * inset_ratio))
    my = int(round((y2 - y1) * inset_ratio))
    ix1 = max(0, min(x1 + mx, w - 2))
    iy1 = max(0, min(y1 + my, h - 2))
    ix2 = max(ix1 + 2, min(x2 - mx, w))
    iy2 = max(iy1 + 2, min(y2 - my, h))
    return ix1, iy1, ix2, iy2


def roi_score_v3(cur_gray: np.ndarray, ref_gray: np.ndarray, box: list[int], inset_ratio: float = 0.14) -> float:
    h, w = cur_gray.shape
    x1, y1, x2, y2 = inner_box(box, w, h, inset_ratio=inset_ratio)

    cp = cur_gray[y1:y2, x1:x2]
    rp = ref_gray[y1:y2, x1:x2]

    c_med = float(np.median(cp))
    r_med = float(np.median(rp))
    ratio = float(np.clip(r_med / max(c_med, 1.0), 0.4, 2.5))
    cn = np.clip(cp * ratio, 0.0, 255.0)

    sig_diff_pct = float(np.mean(np.abs(cn - rp) > 25.0)) * 100.0

    gx_c = np.abs(np.diff(cn, axis=1))
    gy_c = np.abs(np.diff(cn, axis=0))
    gx_r = np.abs(np.diff(rp, axis=1))
    gy_r = np.abs(np.diff(rp, axis=0))
    edge_diff = float(np.mean(np.abs(gx_c - gx_r)) + np.mean(np.abs(gy_c - gy_r)))

    return 0.65 * sig_diff_pct + 3.5 * edge_diff


def save_test_overlay(img_path: Path, target_wh: tuple[int, int], rois: dict, preds: list[int], trues: list[int], scores: dict, out_path: Path):
    with Image.open(img_path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        if im.size != target_wh:
            im = im.resize(target_wh, Image.Resampling.BILINEAR)

        # Hızlı inceleme için ölçekleyerek çiz
        scale = 0.25
        disp = im.resize((int(im.width * scale), int(im.height * scale)), Image.Resampling.BILINEAR)
        draw = ImageDraw.Draw(disp)

        for col, p, t in zip(P_COLS, preds, trues):
            x1, y1, x2, y2 = [int(round(v * scale)) for v in rois[col]]
            color = (0, 220, 0) if p == t else (230, 40, 40)
            draw.rectangle([x1, y1, x2, y2], outline=color, width=3)
            label = f"{col.upper()} P:{p}/T:{t} ({scores[col]:.1f})"
            draw.text((x1 + 4, y1 + 4), label, fill=color)

        disp.save(out_path, quality=85)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    VIS_DIR.mkdir(parents=True, exist_ok=True)

    with open(ROIS_PATH, "r", encoding="utf-8") as f:
        rois = json.load(f)["rois"]

    ref_gray, ref_wh = load_gray_aligned(REF_PATH, target_wh=None)

    pred_rows = []
    error_cases = []

    with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            split = r["split"].strip()
            fname = r["filename"].strip()
            cond = r.get("condition", "").strip()
            img_path = BASE_DIR / "data" / split / fname

            gray, _ = load_gray_aligned(img_path, target_wh=ref_wh)
            scores = {col: round(roi_score_v3(gray, ref_gray, rois[col], inset_ratio=0.14), 2) for col in P_COLS}
            preds = [1 if scores[col] >= BEST_THR else 0 for col in P_COLS]
            trues = [int(r[col].strip()) for col in P_COLS]

            pred_empty = sum(1 for p in preds if p == 0)
            true_empty = int(r["empty_count"].strip()) if r.get("empty_count", "").strip().isdigit() else sum(1 for t in trues if t == 0)
            abs_err = abs(pred_empty - true_empty)

            row_out = {
                "filename": fname,
                "split": split,
                "condition": cond,
                "true_p": "".join(str(x) for x in trues),
                "pred_p": "".join(str(x) for x in preds),
                "true_empty": true_empty,
                "pred_empty": pred_empty,
                "abs_empty_err": abs_err,
                "mismatched_slots": ",".join(col for col, p, t in zip(P_COLS, preds, trues) if p != t),
            }
            for col in P_COLS:
                row_out[f"score_{col}"] = scores[col]
            pred_rows.append(row_out)

            if preds != trues:
                error_cases.append((split, cond, fname, "".join(map(str, trues)), "".join(map(str, preds)), row_out["mismatched_slots"]))

            if split == "test":
                save_test_overlay(img_path, ref_wh, rois, preds, trues, scores, VIS_DIR / fname)

    out_csv = OUT_DIR / "predictions.csv"
    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(pred_rows[0].keys()))
        writer.writeheader()
        writer.writerows(pred_rows)

    print(f"Kaydedildi -> {out_csv} ({len(pred_rows)} satır)")
    print(f"Test görselleri kaydedildi -> {VIS_DIR}")
    print(f"En az 1 park yeri hatası olan görüntü sayısı: {len(error_cases)}")
    for item in error_cases[:12]:
        print("  Hata:", item)


if __name__ == "__main__":
    main()