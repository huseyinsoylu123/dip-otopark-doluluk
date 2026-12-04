import csv
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageOps

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "data" / "labels.csv"
ROIS_PATH = BASE_DIR / "rois.json"
REF_PATH = BASE_DIR / "data" / "train" / "train_K1_img01.jpeg"
P_COLS = ["p1", "p2", "p3", "p4", "p5", "p6"]


def load_gray_aligned(img_path: Path, target_wh: tuple[int, int] | None = None) -> np.ndarray:
    with Image.open(img_path) as im:
        im = ImageOps.exif_transpose(im).convert("L")
        if target_wh is not None and im.size != target_wh:
            im = im.resize(target_wh, Image.Resampling.BILINEAR)
        im = im.filter(ImageFilter.GaussianBlur(radius=1.5))
        return np.asarray(im, dtype=np.float32), im.size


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

    # Kutu içi medyan oranıyla global/bölgesel ışık farkını yumuşat (std şişirmesi olmadan)
    c_med = float(np.median(cp))
    r_med = float(np.median(rp))
    ratio = float(np.clip(r_med / max(c_med, 1.0), 0.4, 2.5))
    cn = np.clip(cp * ratio, 0.0, 255.0)

    # Belirgin piksel değişim oranı (% olarak, 0..100)
    sig_diff_pct = float(np.mean(np.abs(cn - rp) > 25.0)) * 100.0

    # Kenar / gradyan değişimi
    gx_c = np.abs(np.diff(cn, axis=1))
    gy_c = np.abs(np.diff(cn, axis=0))
    gx_r = np.abs(np.diff(rp, axis=1))
    gy_r = np.abs(np.diff(rp, axis=0))
    edge_diff = float(np.mean(np.abs(gx_c - gx_r)) + np.mean(np.abs(gy_c - gy_r)))

    return 0.65 * sig_diff_pct + 3.5 * edge_diff


def load_all_data():
    with open(ROIS_PATH, "r", encoding="utf-8") as f:
        rois = json.load(f)["rois"]

    ref_gray, ref_wh = load_gray_aligned(REF_PATH, target_wh=None)

    items = []
    with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            split = r["split"].strip()
            fname = r["filename"].strip()
            img_path = BASE_DIR / "data" / split / fname
            gray, _ = load_gray_aligned(img_path, target_wh=ref_wh)
            scores = {col: roi_score_v3(gray, ref_gray, rois[col], inset_ratio=0.14) for col in P_COLS}
            y_true = [int(r[col].strip()) for col in P_COLS]
            items.append({
                "filename": fname,
                "split": split,
                "condition": r.get("condition", "").strip(),
                "scores": scores,
                "y_true": y_true,
            })
    return items


def compute_metrics(rows_subset, thr: float):
    tp = fp = fn = 0
    abs_err_empty = []
    per_slot = {c: {"tp": 0, "fp": 0, "fn": 0} for c in P_COLS}

    for item in rows_subset:
        preds = [1 if item["scores"][c] >= thr else 0 for c in P_COLS]
        trues = item["y_true"]
        for c, p, t in zip(P_COLS, preds, trues):
            if p == 1 and t == 1:
                tp += 1
                per_slot[c]["tp"] += 1
            elif p == 1 and t == 0:
                fp += 1
                per_slot[c]["fp"] += 1
            elif p == 0 and t == 1:
                fn += 1
                per_slot[c]["fn"] += 1

        pred_empty = sum(1 for p in preds if p == 0)
        true_empty = sum(1 for t in trues if t == 0)
        abs_err_empty.append(abs(pred_empty - true_empty))

    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    mae = float(np.mean(abs_err_empty)) if abs_err_empty else 0.0

    slot_f1 = {}
    for c, d in per_slot.items():
        sp = d["tp"] / (d["tp"] + d["fp"]) if (d["tp"] + d["fp"]) else 0.0
        sr = d["tp"] / (d["tp"] + d["fn"]) if (d["tp"] + d["fn"]) else 0.0
        slot_f1[c] = (2 * sp * sr / (sp + sr)) if (sp + sr) else 0.0

    return f1, prec, rec, mae, slot_f1


def main():
    items = load_all_data()
    train_items = [x for x in items if x["split"] == "train"]
    test_items = [x for x in items if x["split"] == "test"]

    # 1) Eşiği YALNIZCA train üzerinde belirle
    best = None
    for thr in np.linspace(5.0, 60.0, 221):
        f1, prec, rec, mae, _ = compute_metrics(train_items, float(thr))
        cand = (round(f1, 4), -round(mae, 4), float(thr), prec, rec, mae)
        if best is None or cand > best:
            best = cand

    _, _, best_thr, tr_prec, tr_rec, tr_mae = best
    tr_f1, tr_prec, tr_rec, tr_mae, tr_slot_f1 = compute_metrics(train_items, best_thr)

    print(f"=== TRAIN SONUÇLARI ({len(train_items)} görsel) | Seçilen Eşik: {best_thr:.2f} ===")
    print(f"Genel F1: {tr_f1:.4f} | Precision: {tr_prec:.4f} | Recall: {tr_rec:.4f} | Boş Yer MAE: {tr_mae:.4f}")
    print("Park yeri başına F1 (train):", {k: round(v, 3) for k, v in tr_slot_f1.items()})

    for cond in sorted({x["condition"] for x in train_items}):
        sub = [x for x in train_items if x["condition"] == cond]
        cf1, _, _, cmae, _ = compute_metrics(sub, best_thr)
        print(f"  - {cond}: F1={cf1:.4f}, MAE={cmae:.4f}")

    # 2) Sabitlenen eşik ile TEST (18 görsel) değerlendirmesi
    te_f1, te_prec, te_rec, te_mae, te_slot_f1 = compute_metrics(test_items, best_thr)
    print(f"\n=== TEST SONUÇLARI ({len(test_items)} görsel) | Sabit Eşik: {best_thr:.2f} ===")
    print(f"Genel F1: {te_f1:.4f} | Precision: {te_prec:.4f} | Recall: {te_rec:.4f} | Boş Yer MAE: {te_mae:.4f}")
    print("Park yeri başına F1 (test):", {k: round(v, 3) for k, v in te_slot_f1.items()})

    for cond in sorted({x["condition"] for x in test_items}):
        sub = [x for x in test_items if x["condition"] == cond]
        cf1, _, _, cmae, _ = compute_metrics(sub, best_thr)
        print(f"  - {cond}: F1={cf1:.4f}, MAE={cmae:.4f}")


if __name__ == "__main__":
    main()