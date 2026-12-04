import json
from pathlib import Path
import tkinter as tk

BASE_DIR = Path(__file__).resolve().parent
# Referans olarak train setindeki ilk boş/temiz kareyi kullanıyoruz
REF_IMG = BASE_DIR / "data" / "train" / "train_K1_img01.jpeg"
OUT_JSON = BASE_DIR / "rois.json"
ROIS = ["p1", "p2", "p3", "p4", "p5", "p6"]


def try_pil_selector(img_path: Path):
    try:
        from PIL import Image, ImageOps, ImageTk
    except ImportError:
        return None

    with Image.open(img_path) as im:
        im = ImageOps.exif_transpose(im)
        orig_w, orig_h = im.size

        # Ekrana sığacak şekilde ölçekle, koordinatları orijinal boyuta geri çevir
        max_w, max_h = 900, 900
        scale = min(max_w / orig_w, max_h / orig_h, 1.0)
        disp_w = max(1, int(orig_w * scale))
        disp_h = max(1, int(orig_h * scale))
        im_disp = im.resize((disp_w, disp_h))

    root = tk.Tk()
    root.title("ROI Seçimi: Her bölge için Sol-Üst ve Sağ-Alt köşeye tıkla")

    canvas = tk.Canvas(root, width=disp_w, height=disp_h, cursor="cross")
    canvas.pack()

    tk_img = ImageTk.PhotoImage(im_disp)
    canvas.create_image(0, 0, anchor="nw", image=tk_img)

    state = {
        "idx": 0,
        "start": None,
        "temp_rect": None,
        "result": {},
    }

    info_id = canvas.create_text(
        12, 12, anchor="nw", fill="yellow",
        font=("Arial", 13, "bold"),
        text=f"[{ROIS[0].upper()}] Sol-Üst köşeye tıkla"
    )

    def on_press(event):
        if state["idx"] >= len(ROIS):
            return
        state["start"] = (event.x, event.y)
        if state["temp_rect"] is not None:
            canvas.delete(state["temp_rect"])
            state["temp_rect"] = None

    def on_drag(event):
        if state["start"] is None or state["idx"] >= len(ROIS):
            return
        x0, y0 = state["start"]
        if state["temp_rect"] is not None:
            canvas.delete(state["temp_rect"])
        state["temp_rect"] = canvas.create_rectangle(
            x0, y0, event.x, event.y, outline="#00FF00", width=2
        )

    def on_release(event):
        if state["start"] is None or state["idx"] >= len(ROIS):
            return
        x0, y0 = state["start"]
        x1, y1 = event.x, event.y
        state["start"] = None

        ox0 = int(round(min(x0, x1) / scale))
        oy0 = int(round(min(y0, y1) / scale))
        ox1 = int(round(max(x0, x1) / scale))
        oy1 = int(round(max(y0, y1) / scale))

        if ox1 - ox0 < 5 or oy1 - oy0 < 5:
            canvas.itemconfigure(info_id, text=f"[{ROIS[state['idx']].upper()}] Alan çok küçük, tekrar sürükle!")
            return

        name = ROIS[state["idx"]]
        state["result"][name] = [ox0, oy0, ox1, oy1]
        canvas.create_rectangle(
            min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1),
            outline="#00FF00", width=2
        )
        canvas.create_text(
            min(x0, x1) + 4, min(y0, y1) + 4, anchor="nw",
            fill="#00FF00", font=("Arial", 11, "bold"), text=name.upper()
        )

        state["idx"] += 1
        if state["idx"] < len(ROIS):
            nxt = ROIS[state["idx"]].upper()
            canvas.itemconfigure(info_id, text=f"[{nxt}] Sol-Üst'ten Sağ-Alt'a sürükle bırak")
        else:
            canvas.itemconfigure(info_id, text="Tamamlandı! Pencere kapatılıyor...")
            root.after(400, root.destroy)

    canvas.bind("<ButtonPress-1>", on_press)
    canvas.bind("<B1-Motion>", on_drag)
    canvas.bind("<ButtonRelease-1>", on_release)

    root.mainloop()
    return state["result"] if len(state["result"]) == len(ROIS) else None


def fallback_cli_selector(img_path: Path):
    import os
    if img_path.exists():
        os.startfile(str(img_path))
    print("PIL bulunamadı; koordinatları boşlukla ayırarak 'x1 y1 x2 y2' şeklinde gir:")
    data = {}
    for name in ROIS:
        while True:
            raw = input(f"{name} (x1 y1 x2 y2): ").strip().split()
            if len(raw) == 4 and all(part.lstrip("-").isdigit() for part in raw):
                data[name] = [int(v) for v in raw]
                break
            print("Hatalı giriş. Örnek: 450 820 980 1450")
    return data


def main():
    if not REF_IMG.exists():
        print(f"Referans görsel bulunamadı: {REF_IMG}")
        return

    rois = try_pil_selector(REF_IMG)
    if rois is None:
        rois = fallback_cli_selector(REF_IMG)

    payload = {
        "reference_image": str(REF_IMG.relative_to(BASE_DIR)).replace("\\", "/"),
        "coordinate_order": ["x1", "y1", "x2", "y2"],
        "rois": rois,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    print(f"\nKaydedildi -> {OUT_JSON}")
    print(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()