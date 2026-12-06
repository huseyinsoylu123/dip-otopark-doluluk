Bu dosyadaki oturum kayıtları yapay zekâ yardımıyla hazırlanır. Her kayıt, yalnızca belirtilen oturumun erişilebilir bağlamını kapsar. Öğrenciler kayıtları kontrol etmekten, kaynakları doğrulamaktan ve teslim edilen çalışmanın tamamını açıklayabilmekten sorumludur.

## Oturum 1 - 2026-12-04

### Oturum bilgileri
- Katılan öğrenci veya öğrenciler: Hüseyin Soylu, Halil Köroğlu, Oğuzhan Uysal
- Kullanılan araç ve biliniyorsa model: Yapay zekâ asistanı / Windows PowerShell / Git
- Çalışmanın amacı: GitHub reposu kurulumu, klasör yapısının oluşturulması ve 8. konu (Masaüstü Otopark Doluluk Tespiti) için başlangıç iskeletinin hazırlanması.
- İlgili uygulama commit'i veya pull request: [öğrenci sonradan ekleyecek]

### Yapay zekâ katkısı
| İş | Katkı türü | İlgili dosya veya fonksiyon | Uygulama durumu |
|---|---|---|---|
| Git kurulumu ve repo klonlama adımları | kavram açıklama, yöntem önerisi | PowerShell / Git | önerildi |
| Klasör ve başlangıç doküman iskeleti | kod üretimi, dokümantasyon | `data/README.md`, `requirements.txt`, `YapayZeka.md` | kodu verildi (doğrulanmadı) |

### Yöntem ve ders kapsamına uygunluk
- Klasik görüntü işleme ve geometrik kurallara dayalı 8. konu (arka plan farkı, kenar yoğunluğu, morfoloji, zamansal filtre) seçildi.
- Derin öğrenme, hazır modeller, OCR/API servisleri veya öğrenilmiş sınıflandırıcılar kullanılmayacak.

### Doğrulama ve açık sorunlar
- Yapay zekâ tarafından doğrudan komut çalıştırılmadı; yerel çalıştırma ve dosya kontrolü öğrenciler tarafından doğrulanacak.
- GitHub dal/PR iş akışı ve görev paylaşımı henüz kesinleştirilmedi.

### Öğrencinin dolduracağı bölüm
- Yapay zekâ çıktısında neyi değiştirdik veya reddettik, neden? Başlangıç iskeletindeki dosya/klasör düzenini kendi repo yapımıza ve çalışma sıramıza göre uyarladık; GitHub branch/PR kurgusunu hocamıza danıştıktan sonra netleştirmeye karar verdik.
- Hangi kodu ve sonucu kendimiz kontrol ettik? Repodaki başlangıç dosyalarını, dizin yapısını ve yerel Git/PowerShell bağlantı durumunu kendimiz kontrol ettik.
- Bu oturumda ne öğrendik? Dönem projesinde klasik görüntü işleme sınırları içinde kalmanın gerekliliğini ve Git geçmişi ile dokümantasyonun baştan düzenli tutulmasının önemini öğrendik.
- Kaydı kontrol eden öğrenciler: Hüseyin Soylu, Halil Köroğlu, Oğuzhan Uysal

---

## Oturum 2 - 2026-12-04

### Oturum bilgileri
- Katılan öğrenci veya öğrenciler: Hüseyin Soylu, Halil Köroğlu, Oğuzhan Uysal
- Kullanılan araç ve biliniyorsa model: Gemini / Python (`csv`, `json`, `pathlib`, `numpy`, `Pillow`, `tkinter`) / Windows PowerShell
- Çalışmanın amacı: 8. Konu (Masaüstü Otopark Doluluk Tespiti) kapsamında `data/labels.csv` etiketlerinin doğrulanması, `P1–P6` ROI koordinatlarının (`rois.json`) oluşturulması, `train` setinde doluluk tespit algoritmasının ve eşik değerinin belirlenmesi, `test` setinde değerlendirilmesi ve tahmin çıktılarının (`outputs/predictions.csv`, `outputs/vis_test/`) dışa aktarılması.
- İlgili uygulama commit'i veya pull request: `a0b523e`

### Yapay zekâ katkısı
| İş | Katkı türü | İlgili dosya veya fonksiyon | Uygulama durumu |
|---|---|---|---|
| `data/labels.csv` için `p1–p6` ve `empty_count` doğrulama komutu | test hazırlama, hata ayıklama | `data/labels.csv` | kodu verildi; kullanıcı tarafından çalıştırıldı |
| Etiketleme, ROI seçimi, tespit ve çıktı dışa aktarma betikleri | kod üretimi, hata ayıklama, sonuç yorumlama | `label_tool.py`, `select_rois.py`, `rois.json`, `baseline.py`, `improved.py`, `detector.py`, `export_results.py` | kodu verildi; kullanıcı tarafından yerel ortamda çalıştırıldı |
| `train` (42 görsel) üzerinde `35.75` eşik seçimi ve `test` (18 görsel) değerlendirmesi (`F1 = 0.9481`, `Boş Yer MAE = 0.3889`) | sonuç yorumlama, dokümantasyon | `detector.py`, `outputs/predictions.csv`, `outputs/vis_test/` | kullanıcı çıktıları üzerinden yorumlandı |

### Yöntem ve ders kapsamına uygunluk
- Gri tonlama, EXIF yön düzeltmesi ve boyut hizalama, Gaussian bulanıklaştırma, iç ROI kırpımı (`inset_ratio = 0.14`), medyan ışık dengeleme, anlamlı piksel değişim oranı (`|I_norm - I_ref| > 25`) ve yatay/dikey gradyan (kenar) farkı gibi klasik görüntü işleme ve geometrik kurallar kullanıldı.
- Derin öğrenme, hazır modeller, OCR/API servisleri veya öğrenilmiş sınıflandırıcılar kullanılmadı.

### Doğrulama ve açık sorunlar
- `data/labels.csv` doğrulaması, `rois.json` üretimi, `detector.py` (`train`/`test`) ve `export_results.py` yerel PowerShell ortamında çalıştırıldı ve çıktılar üretildi; yapay zekâ ortamında doğrudan çalıştırılmadı.
- `train` setinde `K1` (`F1 = 0.7188`) ve `K2` (`MAE = 0.6429`) koşullarında, `test` setinde ise `test_K1_img18.jpeg` (`p5`) karesinde uyuşmazlıklar gözlendi.
- `pandas` eksikliği hatası veren ilk etiketleme betiği ve hatalı girişte aynı görseli tekrar açan döngü düzeltildi; ROI içi `std` ölçeklemesi sonraki sürümde çıkarıldı.
- Tek bilgisayardan yürütülen ortak çalışmaya ilişkin bireysel GitHub PR/branch düzenlemesi hocaya danışıldıktan sonra güncellenecek.

### Öğrencinin dolduracağı bölüm
- Yapay zekâ çıktısında neyi değiştirdik veya reddettik, neden? Ortamımızda `pandas` kurulu olmadığı için ilk etiketleme akışı yerine standart Python ve `os.startfile` kullanan `label_tool.py` sürümünü kullandık, hatalı girişte aynı fotoğrafı tekrar açan döngüyü düzelttik ve boş kutularda kontrastı şişirebilen ROI içi `std` ölçeklemesini kaldırıp `detector.py` yaklaşımına geçtik.
- Hangi kodu ve sonucu kendimiz kontrol ettik? `data/labels.csv` içindeki 60 görselin `p1–p6` ve `empty_count` tutarlılığını, `select_rois.py` ile oluşturulan `rois.json` koordinatlarını, `detector.py` ile bulunan `35.75` eşik değerini, `test` setindeki genel `F1 = 0.9481` ve `Boş Yer MAE = 0.3889` metriklerini ve `outputs/predictions.csv` ile `outputs/vis_test/` görsellerini kendimiz kontrol ettik.
- Bu oturumda ne öğrendik? ROI sınırlarında iç pay bırakmanın çizgi taşması ve dış gölge etkisini azalttığını, medyan oranıyla ışık dengelemenin ve piksel değişimi ile gradyan farkını birleştirmenin `K1–K3` koşullarında genellemeyi güçlendirdiğini; ayrıca `train/test` ayrımını bozmamanın ve `test_K1_img18.jpeg` (`p5`) gibi hatalı kareleri incelemenin yöntem sınırlarını görmede kritik olduğunu öğrendik.
- Kaydı kontrol eden öğrenciler: Hüseyin Soylu, Halil Köroğlu, Oğuzhan Uysal
