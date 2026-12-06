# Dönem Projesi Raporu — Masaüstü Otopark Doluluk Tespiti (8. Konu)

**Ekip Üyeleri:** Hüseyin Soylu, Halil Köroğlu, Oğuzhan Uysal  
**Repo:** `huseyinsoylu123/dip-otopark-doluluk`

---

## 1. Problem ve Amaç
Bu çalışmada, sabit bir kamera altında fiziksel bir düzlem/kağıt üzerinde tanımlanmış `P1–P6` park yerlerinin boş (`0`) veya dolu (`1`) durumunu klasik görüntü işleme ve geometrik kurallarla belirleyen ve her görüntüdeki boş park yeri sayısını (`empty_count`) tahmin eden bir sistem geliştirilmiştir.

Ders yönergesi gereği çalışmada derin öğrenme mimarileri, hazır nesne tanıma modelleri, OCR veya harici API servisleri ile SVM, k-NN veya rastgele orman gibi öğrenilmiş sınıflandırıcılar kullanılmamıştır. Tüm kararlar referans kareye dayalı klasik görüntü işleme adımları ve sabit eşik kuralı üzerinden üretilmiştir.

---

## 2. Yöntem ve Gerekçesi

Geliştirilen boru hattı (`detector.py`), ham piksellerdeki ışık, gölge ve çizgi taşması etkilerini kontrol altında tutmak için şu aşamalardan oluşur:

1. **Yön Düzeltme, Gri Tonlama ve Hizalama:** Giriş görüntüleri EXIF yön bilgisine göre düzeltilir, gri tonlamaya (`L`) dönüştürülür ve referans kare (`data/train/train_K1_img01.jpeg`) boyutuna hizalanır.
2. **Gürültü Yumuşatma:** Sensör ve kağıt dokusu kaynaklı yüksek frekanslı gürültüyü azaltmak için Gaussian bulanıklaştırma (`radius = 1.5`) uygulanır.
3. **İç ROI Kırpımı (`rois.json`):** `select_rois.py` ile belirlenen `P1–P6` kutularının her birinden `%14` iç kenar payı (`inset_ratio = 0.14`) bırakılır. Böylece park kutusu çizgilerinden ve kutu dışından taşan gölge/açı etkilerinden kaynaklanan yanlış değişimler azaltılır.
4. **Aydınlatma Dengeleme:** Boş kutularda arka plan gürültüsünü büyütebilen kutu içi standart sapma (`std`) ölçeklemesi yerine, kutu içi parlaklık seviyesi medyan/ortalama oranıyla dengelenir (`I_norm`).
5. **Değişim ve Gradyan Skoru ile Eşikleme:** Referans görüntü ile hizalanmış görüntü arasındaki anlamlı piksel değişim oranı (`|I_norm - I_ref| > 25`) ve yatay/dikey gradyan (kenar) farkı birleştirilerek bir doluluk skoru hesaplanır.
6. **Eşik Seçimi ve Karar:** Doluluk eşiği (`35.75`) yalnızca `train` kümesi üzerinde taranarak belirlenmiş, `test` kümesine hiçbir yeniden ayar yapılmadan uygulanmıştır. Tahmin edilen boş yer sayısı `empty_count`, dolu (`1`) olarak işaretlenen bölge sayısının `6`'dan çıkarılmasıyla elde edilir.

### Yöntem Gerekçesi
Tek başına ham yoğunluk farkına veya yalnızca kenar yoğunluğuna dayanmak, farklı aydınlatma koşullarında açık renkli nesnelerin kaçırılmasına veya gölge/parlama nedeniyle boş yerlerin dolu sanılmasına yol açabilmektedir. İç ROI payı bırakmak, kontrastı aşırı şişirmeden ışık farkını dengelemek ve piksel değişimi ile gradyan farkını birlikte kullanmak, sabit kamera altında sade ve açıklanabilir bir karar üretmek için tercih edilmiştir.

---

## 3. Veri Seti ve Deneysel Karşılaştırma

### 3.1 Veri Dağılımı
Veri seti `K1` (ışık/gölge), `K2` (düşük ışık) ve `K3` (farklı açı/üstten görünüm) olmak üzere üç koşulda toplam **60 görüntüden** oluşmaktadır:
- **`train` kümesi:** 42 görüntü (`K1`, `K2` ve `K3` koşullarının her birinden 14'er görüntü).
- **`test` kümesi:** 18 görüntü (`K1`, `K2` ve `K3` koşullarının her birinden 6'şar görüntü).

Her görüntüde `P1–P6` park alanlarının `0/1` etiketleri ve `empty_count` değeri `data/labels.csv` içinde tanımlanmıştır.

### 3.2 Geliştirme Süreci ve Karşılaştırmalı Değerlendirme
Çalışma boyunca betikler ve özellik kurgusu aşamalı olarak geliştirilmiştir:
- **İlk aşama ve veri/araç hazırlığı:** `data/labels.csv` içindeki 60 kaydın `p1–p6` ve `empty_count` tutarlılığı doğrulanmış; ilk etiketleme akışında karşılaşılan `pandas` bağımlılık eksikliği ve hatalı girişte aynı görseli tekrar açan döngü düzeltilerek standart Python ve `os.startfile` kullanan `label_tool.py` düzenine geçilmiştir. Ardından `select_rois.py` ile `rois.json` oluşturulmuştur.
- **Temel ve ara yaklaşımlar (`baseline.py`, `improved.py`) → Nihai dedektör (`detector.py`):** İlk denemelerde kutu içi `std` ölçeklemesinin boş alanlarda kontrastı şişirebildiği görülmüş, sonraki sürümde bu ölçekleme kaldırılarak iç ROI kırpımı (`inset_ratio = 0.14`), medyan ışık dengeleme, anlamlı piksel değişim oranı (`|I_norm - I_ref| > 25`) ve gradyan farkını birleştiren `detector.py` yapısı benimsenmiştir.
- **Eşik ve nihai sonuçlar:** `train` seti (42 görüntü) üzerinde seçilen **`35.75`** eşiği ile `test` seti (18 görüntü) üzerinde **`F1 = 0.9481`** ve **`Boş Yer MAE = 0.3889`** elde edilmiş; tahminler `outputs/predictions.csv` ve görsel kontroller `outputs/vis_test/` altına kaydedilmiştir.

| Küme / Koşul | Öne Çıkan Bulgu / Metrik | Gözlem |
| --- | --- | --- |
| `train` (42 görsel) | Seçilen eşik: `35.75` | `K1` (`F1 = 0.7188`) ve `K2` (`MAE = 0.6429`) koşullarında zorlu kareler incelendi. |
| `test` — Genel (18 görsel) | `F1 = 0.9481`, `Boş Yer MAE = 0.3889` | Sabit `35.75` eşiği ile genel doluluk sınıflandırması ve boş yer sayımı yüksek tutarlılık gösterdi. |
| `test` — Örnek hata karesi | `test_K1_img18.jpeg` (`p5`) | Işık/gölge veya sınır etkisi nedeniyle `p5` bölgesinde uyuşmazlık gözlendi. |

---

## 4. Hata Analizi ve Sınırlılıklar

- **Aydınlatma ve Gölge Etkileri (`K1` ve `K2`):** Sert veya düşen gölgeler ile düşük ışıkta kontrast azalması piksel değişim ve gradyan skorlarını etkileyebilmektedir. `test_K1_img18.jpeg` (`p5`) karesinde görülen hata, aydınlatma/gölge geçişinin kutu içi skoru eşik civarına taşımasının bir örneğidir.
- **Kamera Açısı ve Perspektif (`K3`):** Farklı çekim açılarında eksen-hizalı kutuların (`rois.json`) kapsadığı fiziksel alan ve projeksiyon geometrisi değişebilmektedir.
- **Sabit Eşik ve Kural Tabanlı Yapı:** Tek bir küresel eşik (`35.75`) ve klasik görüntü işleme kuralları kullanıldığı için sahne ışık düzeyi, kamera yerleşimi veya nesne boyutları önemli ölçüde değiştiğinde yeniden kalibrasyon gerekebilir.
- **Çalışma Ortamı Notu:** Geliştirme ve test çalıştırmaları yerel Windows PowerShell ortamında gerçekleştirilmiştir.

---

## 5. Ekip Üyelerinin Katkıları

- **Hüseyin Soylu:** Repo kurulumu/yönetimi, `detector.py` ve değerlendirme/çıktı (`export_results.py`) akışının geliştirilmesi, `YapayZeka.md`, `Literatur.md`, `Rapor.md` ve `README.md` dokümantasyonunun koordinasyonu.
- **Halil Köroğlu:** `label_tool.py`, `select_rois.py` (`rois.json`) ve `data/labels.csv` doğrulama/hazırlık süreçleri, yerel PowerShell çalıştırmaları ve `outputs/predictions.csv` / `outputs/vis_test/` görsel kontrolleri.
- **Oğuzhan Uysal:** `baseline.py` ve `improved.py` denemelerinin incelenmesi, `K1–K3` hata analizlerinin (`test_K1_img18.jpeg` `p5` vb.) değerlendirilmesi ve dokümantasyon/test doğrulamalarına katkı.
