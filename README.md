# AcademicGraph — Akademik İşbirliği ve Uzmanlık Ağı Analizi

**Bursa Teknik Üniversitesi — Bilgisayar Mühendisliği Bölümü**  
Küresel ilk 30, Türkiye ilk 10 ve Bursa Teknik Üniversitesi dahil **41 üniversitenin** Bilgisayar Bilimleri/Mühendisliği kadrosundan derlenen **1.239 tekil akademisyeni** ve **203 Bilgisayar Bilimleri araştırma konusunu** yönsüz graf yapıları üzerinde modelleyen; sıfırdan yazılmış graf algoritmalarıyla benzerlik, merkeziyet, en kısa yol ve hiyerarşik danışman önerisi sunan modüler yazılım sistemi.

---

## Ekip ve Modül Dağılımı

| Rol | Geliştirici | Sorumlu Modüller | Kapsam |
| :--- | :--- | :--- | :--- |
| **Üye 1 — Veri Katmanı** | Merve Nur Sayın (`24360859025`) | `scraper/openalex.py`, `scraper/crawler.py`, `scraper/cleaner.py`, `src/loader.py`, `data/field_hierarchy.json`, `tests/test_loader.py` | OpenAlex API (`field.id == 17`) + Bilkent web kazıma, KVKK PII filtresi, kanonik alan normalizasyonu, 3 seviyeli taksonomi ve şema doğrulama |
| **Üye 2 — Graf & Algoritmalar** | İsmail Emre Taşbilek (`24360859004`) | `src/models.py`, `src/graph.py`, `src/algorithms.py`, `tests/benchmark.py`, `tests/test_graph.py` | 4 yönsüz graf modeli, sıfırdan BFS / bağlı bileşen / merkeziyet algoritmaları, tamsayı indeksli Inverted Index Jaccard optimizasyonu |
| **Üye 3 — Sorgu, Görselleştirme & CLI** | Ayşe Nur Büyükoflaz (`24360859052`) | `src/queries.py`, `src/visualizer.py`, `src/cli.py`, `main.py`, `tests/test_queries.py` | 10 zorunlu analiz sorgusu (`Q1`–`Q10`), taksonomi ağırlıklı danışman önerisi, headless `Agg` PNG ağ görselleştirme ve etkileşimli CLI |

---

## Veri Seti ve Mimari Özet

- **Kapsam:** `41/41` üniversite, `1.239` tekil akademisyen, `203` tekil Bilgisayar Bilimleri araştırma alanı (`0` hatalı/atlanan kayıt).
- **Çıktı Veri Dosyaları:** `data/processed/academicians.json` ve `data/processed/academicians.csv` (KVKK kapsamında e-posta, telefon, ofis ve fotoğraf URL'leri tamamen ayıklanmıştır).
- **Graf Yapıları (`src/graph.py`):**
  1. **Akademisyen–Alan İki Parçalı Grafı (Bipartite):** Akademisyenler ile çalıştıkları CS alanları arasındaki bağlantılar.
  2. **Akademisyen Benzerlik Grafı:** Ortak alanlara dayalı ikili Jaccard benzerliği ($\vert{}A \cap B\vert{} / \vert{}A \cup B\vert{}$).
  3. **Alan Birliktelik Grafı (Co-occurrence):** Aynı akademisyen profilinde birlikte geçen araştırma konularının ağırlıklı ağı.
  4. **Üniversite–Alan Grafı:** Kurum bazlı araştırma yoğunluğu ve üniversiteler arası benzerlik analizi.

---

## Algoritmik Optimizasyon ve Benchmark

İkili Jaccard benzerliği hesabında tüm $N(N-1)/2$ çifti tarayan $O(N^2 \cdot F_{\text{ort}})$ kaba kuvvet yaklaşımı yerine, önceden sıralanmış tamsayı indeksli **Inverted Index** yapısı ($O(N \log N + \sum_{f \in F} \vert{}A_f\vert{}^2)$) geliştirilmiştir (`src/algorithms.py`):

| Veri Seti | Düğüm ($N$) | Eşleşen Çift | Naive Brute-Force (sn) | Inverted Index (sn) | Hızlanma |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `synthetic_100` | 100 | 190 | 0.001853 | 0.000326 | **5.69x** |
| `synthetic_500` | 500 | 5.931 | 0.050165 | 0.007359 | **6.82x** |
| `synthetic_1000` | 1.000 | 23.983 | 0.197691 | 0.031391 | **6.30x** |
| `synthetic_2000` | 2.000 | 95.954 | 0.786639 | 0.129893 | **6.06x** |

---

## Kurulum ve Çalıştırma

### 1. Bağımlılıkların Kurulumu
```bash
pip install -r requirements.txt
```

### 2. Etkileşimli CLI Uygulamasını Başlatma
```bash
python main.py
```

### 3. Birim Testleri ve Performans Benchmark'ı
```bash
# 23 birim testinin tamamını çalıştırır
python -m unittest discover -s tests -v

# Naive vs Inverted Index hızlanma kıyaslamasını çalıştırır
python -m tests.benchmark
```

---

## Desteklenen Sorgular (`Q1`–`Q10`) ve Görselleştirme

1. **Temel Listeleme (`Q1`):** Üniversite (kısaltma destekli: `BTU`, `METU`, `ODTU`, `ITU`, `MIT`), araştırma alanı ve akademisyen adına göre filtreleme.
2. **En Kısa Yol (`Q2`):** Akademisyen–Alan iki parçalı grafı üzerinde `collections.deque` tabanlı BFS ile en kısa bağlantı zinciri.
3. **Derece Merkeziyeti (`Q3`):** En çok alanda çalışan akademisyenler ve en popüler CS araştırma konuları.
4. **Bağlantılı Bileşenler (`Q4`):** BFS tabanlı bileşen taraması ve en büyük araştırma kümesi analizi.
5. **En Benzer Akademisyenler (`Q5`):** Seçilen akademisyene Jaccard benzerliği en yüksek ilk 5 araştırmacı.
6. **Üniversite Bazlı Öne Çıkan Alanlar (`Q6`):** Her kurumun en yoğun çalıştığı ilk 5 uzmanlık alanı.
7. **Üniversite Benzerliği (`Q7`):** Kurumların araştırma alanı birleşim kümeleri üzerinden Jaccard benzerliği.
8. **Kurumlar Arası İşbirliği Önerisi (`Q8`):** Farklı üniversitelerdeki en yüksek benzerlikli akademisyen çiftleri.
9. **Nadir Araştırma Alanları (`Q9`):** Yalnızca 1 veya 2 üniversitede çalışılan niş CS konuları.
10. **Hiyerarşik Danışman Önerisi (`Q10`):** `FieldHierarchy` (`decay = 0.5`) anlamsal yakınlık ağırlıkları ve isteğe bağlı üniversite filtresiyle danışman sıralaması.
11. **Ağ Görselleştirme:** Genel ağ görünümü (`max_nodes=150`) ve seçilen düğüm için 1-komşuluk ego alt grafının `outputs/` dizinine 200 DPI PNG olarak dışa aktarımı (`src/visualizer.py`).

---

## Alan Arama Kapsamı ve Örnek Girdiler

- **Spesifik Araştırma Alanı Araması (`Q1` — Alana Göre Listele):** Doğrudan veri setindeki **203 spesifik Bilgisayar Bilimleri konusu** üzerinde (büyük/küçük harf duyarsız) birebir arama yapar. Geçerli tüm konu adları `data/field_hierarchy.json` dosyasında yer alır.
  - *Örnek `Q1` Girdileri:* `Advanced Neural Network Applications`, `Natural Language Processing Techniques`, `Topic Modeling`, `Medical Image Segmentation Techniques`, `Cryptography And Data Security`
- **Üst Başlık / Taksonomi Tabanlı Arama (`Q10` — Danışman Önerisi):** `data/field_hierarchy.json` taksonomisi üzerinden hem spesifik konuları hem de genel üst kategorileri (`decay = 0.5` anlamsal yakınlık ağırlığıyla) destekler.
  - *Örnek `Q10` Girdileri:* `machine learning, deep learning`, `artificial intelligence, computer vision`, `cybersecurity, cryptography`
- **Örnek Akademisyenler (`Q1`, `Q2`, `Q5`):** `H. Altay Guvenir`, `A. Ercument Cicek`, `Selim Aksoy`, `Geoffrey E. Hinton`, `Yann LeCun`, `Sinan Kalkan`, `Berrin A. Yanikoglu`