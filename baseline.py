import csv
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageOps

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "data" / "labels.csv"
ROIS_PATH = BASE_DIR / "rois.json"
P_COLS = ["p1", "p2", "p3", "p4", "p5", "p6"]


def load_gray(img_path: Path) -> np.ndarray:
    with Image.open(img_path) as im:
        im = ImageOps.exif_transpose(im).convert("L")
        im = im.filter(ImageFilter.BoxBlur(1))
        return np.asarray(im, dtype=np.float32)


def roi_score(cur_gray: np.ndarray, ref_gray: np.ndarray, box: list[int]) -> float:
    x1, y1, x2, y2 = box
    h, w = cur_gray.shape
    x1, x2 = max(0, min(x1, w)), max(0, min(x2, w))
    y1, y2 = max(0, min(y1, h)), max(0, min(y2, h))
    if x2 <= x1 or y2 <= y1:
        return 0.0

    c_patch = cur_gray[y1:y2, x1:x2]
    r_patch = ref_gray[y1:y2, x1:x2]

    # Aydınlatma kaymasını azaltmak için yama ortalamalarını dengele
    c_norm = c_patch - np.mean(c_patch) + 128.0
    r_norm = r_patch - np.mean(r_patch) + 128.0

    diff_map = np.abs(c_norm - r_norm)

    # Kenar/gradyan farkı (kutu/nesne kenarları boş zeminde olmaz)
    gx_c = np.abs(np.diff(c_norm, axis=1))
    gy_c = np.abs(np.diff(c_norm, axis=0))
    gx_r = np.abs(np.diff(r_norm, axis=1))
    gy_r = np.abs(np.diff(r_norm, axis=0))

    edge_diff = np.mean(np.abs(gx_c - gx_r)) + np.mean(np.abs(gy_c - gy_r))
    pix_diff = np.mean(diff_map)

    return 0.5 * pix_diff + 0.5 * edge_diff


def load_dataset():
    with open(ROIS_PATH, "r", encoding="utf-8") as f:
        rois = json.load(f)["rois"]

    ref_path = BASE_DIR / "data" / "train" / "train_K1_img01.jpeg"
    ref_gray = load_gray(ref_path)

    rows = []
    with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            split = r["split"].strip()
            fname = r["filename"].strip()
            img_path = BASE_DIR / "data" / split / fname
            gray = load_gray(img_path)
            scores = {col: roi_score(gray, ref_gray, rois[col]) for col in P_COLS}
            y_true = [int(r[col].strip()) for col in P_COLS]
            rows.append({
                "filename": fname,
                "split": split,
                "condition": r.get("condition", "").strip(),
                "scores": scores,
                "y_true": y_true,
            })
    return rows


def eval_threshold(train_rows, thr: float):
    tp = fp = fn = 0
    abs_err_empty = []
    for item in train_rows:
        preds = [1 if item["scores"][c] >= thr else 0 for c in P_COLS]
        trues = item["y_true"]
        for p, t in zip(preds, trues):
            if p == 1 and t == 1:
                tp += 1
            elif p == 1 and t == 0:
                fp += 1
            elif p == 0 and t == 1:
                fn += 1
        pred_empty = sum(1 for p in preds if p == 0)
        true_empty = sum(1 for t in trues if t == 0)
        abs_err_empty.append(abs(pred_empty - true_empty))

    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    mae = float(np.mean(abs_err_empty))
    return f1, prec, rec, mae


def main():
    rows = load_dataset()
    train_rows = [r for r in rows if r["split"] == "train"]

    best = None
    for thr in np.linspace(5.0, 60.0, 111):
        f1, prec, rec, mae = eval_threshold(train_rows, float(thr))
        cand = (f1, -mae, float(thr), prec, rec, mae)
        if best is None or cand > best:
            best = cand

    f1, _, best_thr, prec, rec, mae = best
    print(f"[TRAIN - {len(train_rows)} görsel] En iyi eşik: {best_thr:.2f}")
    print(f"F1: {f1:.4f} | Precision: {prec:.4f} | Recall: {rec:.4f} | Boş Yer MAE: {mae:.4f}")

    # Koşul bazında (K1, K2, K3) train performansı
    for cond in sorted({r["condition"] for r in train_rows}):
        sub = [r for r in train_rows if r["condition"] == cond]
        cf1, cprec, crec, cmae = eval_threshold(sub, best_thr)
        print(f"  - {cond} ({len(sub)} görsel): F1={cf1:.4f}, MAE={cmae:.4f}")


if __name__ == "__main__":
    main()