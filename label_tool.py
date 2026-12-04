import csv
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "data" / "labels.csv"
P_COLS = ["p1", "p2", "p3", "p4", "p5", "p6"]

def load_rows():
    with open(CSV_PATH, mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        for col in P_COLS + ["empty_count", "notes"]:
            if col not in fieldnames:
                fieldnames.append(col)
        rows = []
        for r in reader:
            for col in fieldnames:
                r.setdefault(col, "")
            rows.append(r)
    return fieldnames, rows

def save_rows(fieldnames, rows):
    with open(CSV_PATH, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

def get_img_path(row):
    split_folder = "train" if row.get("split", "").strip() == "train" else "test"
    return BASE_DIR / "data" / split_folder / row["filename"].strip()

def is_already_labeled(row):
    return all(row.get(col, "").strip() in ("0", "1") for col in P_COLS)

def main():
    fieldnames, rows = load_rows()
    idx = 0

    # İlk etiketlenmemiş satırdan başla
    while idx < len(rows) and is_already_labeled(rows[idx]):
        idx += 1

    last_opened_idx = -1

    while idx < len(rows):
        row = rows[idx]
        img_path = get_img_path(row)

        if idx != last_opened_idx:
            if img_path.exists():
                os.startfile(str(img_path))
            else:
                print(f"UYARI: Dosya bulunamadi -> {img_path}")
            print(f"\n--- [{idx+1}/{len(rows)}] {row['filename']} ({row.get('condition', '')}) ---")
            print("6 haneli 0/1 gir (orn. 101101) | 's': atla | 'b': geri | 'q': kaydet ve cik")
            last_opened_idx = idx

        try:
            val = input("p1-p6: ").strip().lower()
        except (KeyboardInterrupt, EOFError):
            save_rows(fieldnames, rows)
            print("\nDurduruldu ve kaydedildi.")
            break

        if val == "":
            continue

        if val == "q":
            save_rows(fieldnames, rows)
            print("Kaydedildi ve cikildi.")
            break
        elif val == "s":
            idx += 1
            continue
        elif val == "b":
            idx = max(0, idx - 1)
            last_opened_idx = -1
            continue

        if len(val) != 6 or not all(ch in ("0", "1") for ch in val):
            print("Hatali giris! Tam olarak 6 tane 0 veya 1 gir (ornek: 110010).")
            continue

        digits = list(val)
        empty_cnt = sum(1 for ch in digits if ch == "0")
        note = input("Not (bos birakmak icin Enter): ").strip()

        for col, d in zip(P_COLS, digits):
            row[col] = d
        row["empty_count"] = str(empty_cnt)
        row["notes"] = note

        save_rows(fieldnames, rows)
        print(f"Kaydedildi -> p1..p6={digits}, empty_count={empty_cnt}")
        idx += 1

    print("Islem tamamlandi.")

if __name__ == "__main__":
    main()