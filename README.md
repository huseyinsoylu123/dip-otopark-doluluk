# dip-otopark-doluluk
Digital Image Processing - 8. Konu: Masaustu Otopark Doluluk Tespiti
Konu ve Kapsam: 8. Konu — Masaüstü Otopark Doluluk Tespiti; kağıda çizilmiş P1–P6 park yerleri üzerinde 0 (boş) ve 1 (dolu) sınıflandırması ile boş yer sayısının (empty_count) kestirimi

Veri Seti ve Bölümleme: K1 (normal/yüksek ışık ve gölge), K2 (düşük ışık) ve K3 (farklı açı/üstten görünüm) koşullarında 20'şer görselden toplam 60 görsel; train (42 görsel: koşul başına 14) ve test (18 görsel: koşul başına 6) olarak ayrılmıştır

Yöntem: EXIF yönlendirme düzeltmesi ve boyut hizalaması, Gaussian bulanıklaştırma, rois.json kutularında %14 iç pay kırpımı (çizgi taşması ve dış sınır etkisini azaltmak için), kutu içi medyan oranıyla ışık dengelenmesi, anlamlı piksel değişim oranı (|I_norm - I_ref| > 25) ve yatay/dikey gradyan (kenar) farkının ağırlıklı birleşimi (eşik = 35.75, yalnızca train üzerinde seçilmiştir)

Değerlendirme Sonuçları:

train (42 görsel): Genel F1 = 0.8654, Precision = 0.8257, Recall = 0.9091, Boş Yer MAE = 0.3810

test (18 görsel): Genel F1 = 0.9481, Precision = 0.9275, Recall = 0.9697, Boş Yer MAE = 0.3889 (p1–p6 F1 aralığı 0.929–0.966)

Kısıtlar ve Gözlemler: train setinde özellikle K1 (F1 = 0.7188) ve K2 (MAE = 0.6429) koşullarında gölge veya düşük ışık kaynaklı yanlış pozitif/negatifler gözlenmiştir; test setinde ise test_K1_img18.jpeg (p5) tek hatalı park yeri olarak kaydedilmiştir