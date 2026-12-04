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
        # Hafif gürültü azaltma
        im = im.filter(ImageFilter.GaussianBlur(radius=1.5))
        return np.asarray(im, dtype=np.float32)


def inner_box(box: list[int], w: int, h: int, inset_ratio: float = 0.12):
    x1, y1, x2, y2 = box
    bw = x2 - x1
    bh = y2 - y1
    mx = int(round(bw * inset_ratio))
    my = int(round(bh * inset_ratio))
    ix1 = max(0, min(x1 + mx, w - 1))
    iy1 = max(0, min(y1 + my, h - 1))
    ix2 = max(ix1 + 1, min(x2 - mx, w))
    iy2 = max(iy1 + 1, min(y2 - my, h))
    return ix1, iy1, ix2, iy2


def roi_score_v2(cur_gray: np.ndarray, ref_gray: np.ndarray, box: list[int], inset_ratio: float = 0.12) -> float:
    h, w = cur_gray.shape
    x1, y1, x2, y2 = inner_box(box, w, h, inset_ratio=inset_ratio)

    c_patch = cur_gray[y1:y2, x1:x2]
    r_patch = ref_gray[y1:y2, x1:x2]

    # Medyan ve standart sapma ile parlaklık/kontrast kaymasını dengeleme
    c_med, c_std = np.median(c_patch), np.std(c_patch)
    r_med, r_std = np.median(r_patch), np.std(r_patch)

    c_scale = (r_std / c_std) if c_std > 1e-3 else 1.0
    c_scale = float(np.clip(c_scale, 0.5, 2.0))
    c_norm = (c_patch - c_med) * c_scale + r_med
    r_norm = r_patch

    # Piksel farkında üst %25'lik anlamlı değişim bölgesinin ortalaması (zayıf gölgeyi bastırır)
    abs_diff = np.abs(c_norm - r_norm)
    top_diff = float(np.mean(np.sort(abs_diff.ravel())[int(0.75 * abs_diff.size):]))

    # Gradyan/kenar değişimi
    gx_c = np.abs(np.diff(c_norm, axis=1))
    gy_c = np.abs(np.diff(c_norm, axis=0))
    gx_r = np.abs(np.diff(r_norm, axis=1))
    gy_r = np.abs(np.diff(r_norm, axis=0))

    edge_diff = float(np.mean(np.abs(gx_c - gx_r)) + np.mean(np.abs(gy_c - gy_r)))

    return 0.45 * top_diff + 0.55 * edge_diff


def load_dataset(inset_ratio: float = 0.12):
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
            scores = {col: roi_score_v2(gray, ref_gray, rois[col], inset_ratio=inset_ratio) for col in P_COLS}
            y_true = [int(r[col].strip()) for col in P_COLS]
            rows.append({
                "filename": fname,
                "split": split,
                "condition": r.get("condition", "").strip(),
                "scores": scores,
                "y_true": y_true,
            })
    return rows


def eval_threshold(rows_subset, thr: float):
    tp = fp = fn = 0
    abs_err_empty = []
    for item in rows_subset:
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
    rows = load_dataset(inset_ratio=0.12)
    train_rows = [r for r in rows if r["split"] == "train"]

    best = None
    for thr in np.linspace(5.0, 60.0, 111):
        f1, prec, rec, mae = eval_threshold(train_rows, float(thr))
        # Önce yüksek F1, eşitliğe yakın durumda düşük MAE
        cand = (round(f1, 4), -round(mae, 4), float(thr), prec, rec, mae)
        if best is None or cand > best:
            best = cand

    _, _, best_thr, prec, rec, mae = best
    f1, prec, rec, mae = eval_threshold(train_rows, best_thr)
    print(f"[TRAIN - {len(train_rows)} görsel] En iyi eşik: {best_thr:.2f}")
    print(f"F1: {f1:.4f} | Precision: {prec:.4f} | Recall: {rec:.4f} | Boş Yer MAE: {mae:.4f}")

    for cond in sorted({r["condition"] for r in train_rows}):
        sub = [r for r in train_rows if r["condition"] == cond]
        cf1, cprec, crec, cmae = eval_threshold(sub, best_thr)
        print(f"  - {cond} ({len(sub)} görsel): F1={cf1:.4f}, MAE={cmae:.4f}")


if __name__ == "__main__":
    main()