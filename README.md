# Masaüstü Otopark Doluluk Tespiti (8. Konu)

Bu proje, sabit bir kamera altında tanımlanan `P1–P6` park alanlarının boş (`0`) veya dolu (`1`) durumunu belirlemek ve boş park yeri sayısını (`empty_count`) hesaplamak için klasik görüntü işleme yöntemleri kullanan dönem projesidir. Çalışmada derin öğrenme, hazır nesne tanıma modelleri, OCR/harici API servisleri veya öğrenilmiş sınıflandırıcılar kullanılmamıştır.

## Ekip Üyeleri
- **Hüseyin Soylu**
- **Halil Köroğlu**
- **Oğuzhan Uysal**

## Yöntem Özeti
- Görüntüler EXIF yönüne göre düzeltilir, gri tonlamaya çevrilir, referans kare boyutuna hizalanır ve Gaussian bulanıklaştırma ile yumuşatılır.
- `rois.json` içindeki `P1–P6` kutularından `%14` iç kenar payı (`inset_ratio = 0.14`) bırakılarak çizgi ve dış kenar taşmaları azaltılır.
- Kutu içi kontrastı aşırı şişirmeden temel aydınlatma seviyesi dengelenir; anlamlı piksel değişim oranı (`|I_norm - I_ref| > 25`) ve gradyan farkı birleştirilerek `35.75` eşiği ile karar üretilir.

## Kurulum ve Çalıştırma
Gerekli bağımlılıkları yüklemek için:

```powershell
pip install -r requirements.txt