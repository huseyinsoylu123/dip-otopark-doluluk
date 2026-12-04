# Veri Seti Dokumantasyonu (data/README.md)

## 1. Veri Uretimi ve Cekim Kosullari
- **Konu:** 8. Konu - Masaustu Otopark Doluluk Tespiti
- **Ureten Ekip:** Huseyin Soylu, Oguzhan Uysal, Halil Koroglu (kisisel/yuz goruntusu icermemektedir)
- **Malzeme ve Duzenek:** Kagida cizilmis 6 park yeri (P1-P6) ve masaustu kutular ile sabit ustten kamera kullanilmistir.
- **Cekim Plani:** 3 farkli kosulda 20'ser goruntu cekilerek toplam 60 fotograf olusturulmustur:
  - **K1 (20 fotograf):** Normal/yuksek isik ve golgeli kosul
  - **K2 (20 fotograf):** Dusuk aydinlatma kosulu
  - **K3 (20 fotograf):** Ustten/farkli aci kosulu

## 2. Gelistirme ve Test Ayrimi (~%70 / ~%30)
- **Gelistirme Kumesi (`data/train/` - 42 fotograf):** Her kosuldan ilk 14 fotograf (14 x 3 = 42). Yontem ve esik parametrelerinin belirlenmesinde kullanilir.
- **Son Test Kumesi (`data/test/` - 18 fotograf):** Her kosuldan son 6 fotograf (6 x 3 = 18). Parametre ayarinda kullanilmaz; yalnizca final degerlendirmede kullanilir.

## 3. Etiket Bicimi (`data/labels.csv`)
- Sutunlar: `filename, original_filename, split, condition, condition_desc, p1, p2, p3, p4, p5, p6, empty_count, notes`
- Park yeri etiketleri: `0` = bos, `1` = dolu.
- Etiketler ekip uyeleri arasinda capraz kontrol edilmistir.
