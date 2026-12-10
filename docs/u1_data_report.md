# Veri Toplama, Temizleme ve Dogrulama Raporu (Uye 1)

## 1. Veri Kapsami ve Kaynaklar
- **Hedef Universite Sayisi:** 41 (THE 2026 CS Global Ilk 30 + Turkiye Ilk 10 + Bursa Teknik Universitesi).
- **Veri Kaynaklari:**
  1. **OpenAlex REST API (`scraper/openalex.py`):** 41 universitenin kanonik isim ve alias listeleri uzerinden kurum ID'leri cozulerek Computer Science (Field ID: 17) alanindaki akademisyenler ve arastirma kavramlari (`x_concepts` seviye 1-2 ve `subfield`) cekilmistir.
  2. **Web Kazima (`scraper/crawler.py`):** `Requests` + `BeautifulSoup` (statik HTML) ve `Selenium` Headless Chrome (dinamik sayfalar) altyapisiyla Bilkent Universitesi Bilgisayar Muhendisligi (`/faculty-members`) sayfasindan canli ogretim uyesi kayitlari kazinmistir.

## 2. Veri Temizleme, Normalizasyon ve KVKK Kurallari (`scraper/cleaner.py`)
- **Kurum Adi Standardizasyonu:** Tum kurum adlari `data/universities.json` icindeki kanonik ASCII/Ingilizce isimlere (`canonical_name`) eslenmistir.
- **Alan Normalizasyonu:** `data/field_aliases.json` sozlugu ile kisaltmalar ve esanlamli kavramlar (`ML` -> `Machine Learning`, `CV` -> `Computer Vision` vb.) tekillestirilmistir.
- **Kisisel Veri Filtresi:** Proje kurallari geregi e-posta adresleri, telefon numaralari, ofis bilgileri ve fotograf URL'leri kazima ve temizleme asamasinda tamamen ayiklanmistir.
- **Tekillestirme (Deduplication):** `(ad, universite)` anahtari kullanilarak farkli kaynaklardan gelen ayni akademisyenlerin calisma alanlari birlestirilmistir.

## 3. Veri Seti Istatistikleri
- **Toplam Tekil Akademisyen Sayisi:** 1227
- **Kapsanan Universite Sayisi:** 41 / 41
- **Farkli Calisma Alani Sayisi:** 222
- **Akademisyen Basina Ortalama Alan Sayisi:** 2.96
- **Unvan Bilgisi Iceren Kayit Sayisi:** 19
- **Bonus Alan Hiyerarsisi Dugum Sayisi (`data/field_hierarchy.json`):** 72

### En Cok Akademisyen Bulunan Ilk 10 Universite
| Universite | Akademisyen Sayisi |
| :--- | :---: |
| Bilkent University | 42 |
| University of Oxford | 30 |
| University of Cambridge | 30 |
| Massachusetts Institute of Technology | 30 |
| Stanford University | 30 |
| Harvard University | 30 |
| Imperial College London | 30 |
| Peking University | 30 |
| California Institute of Technology | 30 |
| Tsinghua University | 30 |

### En Yaygin Ilk 15 Calisma Alani
| Calisma Alani | Akademisyen Sayisi |
| :--- | :---: |
| Computer Vision And Pattern Recognition | 485 |
| Computer Networks And Communications | 250 |
| Electrical And Electronic Engineering | 243 |
| Information Systems | 201 |
| Computational Theory And Mathematics | 128 |
| Control And Systems Engineering | 123 |
| Signal Processing | 110 |
| Hardware And Architecture | 88 |
| Radiology Nuclear Medicine And Imaging | 82 |
| Cognitive Neuroscience | 70 |
| Management Science And Operations Research | 66 |
| Computer Graphics And Computer-aided Design | 63 |
| Software | 59 |
| Renewable Energy Sustainability And The Environment | 49 |
| Biomedical Engineering | 48 |

## 4. Dosya Dogrulama ve Hatali Satir Raporu (`src/loader.py`)
- Final cikti hem UTF-8 `data/processed/academicians.json` hem de UTF-8-SIG noktali virgul ayracli `data/processed/academicians.csv` olarak uretilmistir.
- `load_academicians()` fonksiyonu her satirda `name`, `university` ve bos olmayan `fields` listesi zorunlulugunu denetler; eksik veya bozuk satirlari `LoadReport` nesnesiyle loglar.
- Final veri seti dogrulama sonucu: **Toplam 1227 kayit, 1227 gecerli, 0 atlanan.**
