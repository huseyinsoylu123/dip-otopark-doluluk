Bu dosyadaki oturum kayitlari yapay zeka yardimiyla hazirlanir. Her kayit, yalnizca belirtilen oturumun erisilebilir baglamini kapsar. Ogrenciler kayitlari kontrol etmekten, kaynaklari dogrulamaktan ve teslim edilen calismanin tamamini aciklayabilmekten sorumludur.

## Oturum 1 - 2026-12-04
### Oturum bilgileri
- Katilan ogrenci veya ogrenciler: ogrenci tarafindan doldurulacak
- Kullanilan arac ve biliniyorsa model: Yapay zeka asistani
- Calismanin amaci: GitHub reposu kurulumu, klasor yapisinin olusturulmasi ve 8. konu (Masaustu otopark doluluk tespiti) icin baslangic iskeletinin hazirlanmasi
- Ilgili uygulama commit'i veya pull request: [ogrenci sonradan ekleyecek]

### Yapay zeka katkisi
| Is | Katki turu | Ilgili dosya veya fonksiyon | Uygulama durumu |
|---|---|---|---|
| Git kurulumu ve repo klonlama adimlari | kavram aciklama | PowerShell / Git | onerildi |
| Klasor ve baslangic dokuman iskeleti | dokumantasyon | data/README.md, requirements.txt, YapayZeka.md | kodu verildi (dogrulanmadi) |

### Yontem ve ders kapsamina uygunluk
- Klasik goruntu isleme odakli 8. konu (arka plan farki, kenar yogunlugu, morfoloji, zamansal filtre) secildi.
- Derin ogrenme, hazir modeller veya ogrenilmis siniflandiricilar kullanilmayacak.

### Dogrulama ve acik sorunlar
- Yapay zeka tarafindan dogrudan komut calistirilmadi; yerel calistirma sonucu ogrenci tarafindan dogrulanacak.

### Ogrencinin dolduracagi bolum
- Yapay zeka ciktisinda neyi degistirdik veya reddettik, neden?
- Hangi kodu ve sonucu kendimiz kontrol ettik?
- Bu oturumda ne ogrendik?
- Kaydi kontrol eden ogrenciler:

Bu dosyadaki oturum kayıtları yapay zekâ yardımıyla hazırlanır. Her kayıt, yalnızca belirtilen oturumun erişilebilir bağlamını kapsar. Öğrenciler kayıtları kontrol etmekten, kaynakları doğrulamaktan ve teslim edilen çalışmanın tamamını açıklayabilmekten sorumludur.

## Oturum — 2026-12-04

### Oturum bilgileri
- Katılan öğrenci veya öğrenciler: Hüseyin Soylu, Halil Köroğlu, Oğuzhan Uysal (ekip çalışması bağlamında)
- Kullanılan araç ve biliniyorsa model: Gemini / Python (`csv`, `json`, `pathlib`, `numpy`, `Pillow`, `tkinter`) / Windows PowerShell
- Çalışmanın amacı: 8. Konu (Masaüstü Otopark Doluluk Tespiti) kapsamında `data/labels.csv` etiketlerinin doğrulanması, `P1–P6` ROI koordinatlarının (`rois.json`) oluşturulması, `train` setinde doluluk tespit algoritmasının ve eşik değerinin geliştirilmesi, `test` setinde değerlendirilmesi ve tahmin çıktılarının (`outputs/predictions.csv`, `outputs/vis_test/`) dışa aktarılması.
- İlgili uygulama commit’i veya pull request: [öğrenci sonradan ekleyecek]

### Yapay zekâ katkısı
- `data/labels.csv` içindeki 60 görselin `p1–p6` ve `empty_count` tutarlılığını doğrulamak için kontrol komutu önerildi.
- Harici bağımlılık sorunlarına karşı standart Python / `Pillow` / `tkinter` tabanlı `select_rois.py` (`rois.json` üretimi), `baseline.py`, `improved.py`, `detector.py` ve `export_results.py` betikleri oluşturuldu veya güncellendi.
- Yalnızca `train` (42 görsel) üzerinde `35.75` eşiği belirlendi; `test` (18 görsel) üzerinde genel `F1 = 0.9481` ve `Boş Yer MAE = 0.3889` sonuçları raporlanıp `outputs/predictions.csv` ile görsel kontroller kaydedildi.
- Not: Yapay zekâ oturum boyunca proje dosyalarına doğrudan commit atmamış; kod, CSV ve görsel çıktılar kullanıcı tarafından yerel ortamda çalıştırılarak üretilmiştir.