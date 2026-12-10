# Üye 3 (U3) Teknik Raporu: Sorgu Motoru, Görselleştirme ve CLI

**Geliştirici:** Ayşe Nur Büyükoflaz (Üye 3)  
**Dal (Branch):** `feat/u3`  
**Sorumlu Olduğu Modüller:** `src/queries.py`, `src/visualizer.py`, `src/cli.py`, `main.py`, `tests/test_queries.py`

---

## 1. Kapsam ve Sorumluluk Özeti

Üye 3 olarak projenin **analiz, sorgulama, görselleştirme ve kullanıcı etkileşimi** katmanlarından sorumluyum. Veri toplama/doğrulama (U1) ve çekirdek graf veri yapıları (U2) katmanlarından gelen çıktılar üzerine inşa edilen bu katman, aşağıdaki 5 dosyadan oluşmaktadır:

| Dosya Yolu | Sorumluluk ve İşlev |
| :--- | :--- |
| `src/queries.py` | 4 farklı yönsüz graf üzerinde 10 zorunlu analiz sorgusunu ve üniversite filtreli danışman öneri motorunu çalıştırır. |
| `src/visualizer.py` | `NetworkX` ve `Matplotlib` kullanarak tüm ağın genel görünümünü ve seçilen düğümün yakın çevre (ego) alt grafını PNG olarak üretir. |
| `src/cli.py` | Tüm sorgulara ve çizim fonksiyonlarına erişim sağlayan, geçersiz girişlerde programı çökertmeyen komut satırı menüsünü yönetir. |
| `main.py` | Uygulamanın giriş noktasıdır; `universities.json` takma ad (alias) normalizasyonunu yapar, veri ve graf katmanlarını bağlar. |
| `tests/test_queries.py` | 10 zorunlu sorgunun tamamını, sınır durumlarını (edge cases) ve üniversite kısaltma çözümlemelerini doğrulayan 9 birim testi içerir. |

---

## 2. Mimari Tasarım Kararları

1. **Sunum ve İş Mantığı Ayrımı (Separation of Concerns):**  
   `src/queries.py` içindeki `QueryEngine` sınıfının hiçbir metodu ekrana `print()` basmaz; yalnızca saf Python veri yapıları (`list[dict]`, `dict`, `list[str]`) döndürür. Bu sayede aynı sorgu motoru hem komut satırı arayüzüne (`cli.py`) hem de ileride eklenecek olası bir web/masaüstü arayüzüne (Streamlit/Tkinter) sıfır kod tekrarıyla bağlanabilir.
2. **Katmanlar Arası Adaptör Mimarisi:**  
   `QueryEngine` içindeki `_neighbors()`, `_nodes()` ve `_get_attr()` yardımcı metotları, U2'nin özel `UndirectedGraph` sınıfını (`get_neighbors()` veya `.adj` sözlüğü) ve `Academician` nesnelerini (`dict` veya OOP sınıfı) otomatik algılayarak okur. Ayrıca `main.py` içinde U1/U2 modülleri henüz yüklenmemişse devreye giren güvenli yedek (`fallback`) mekanizması yer alır.
3. **Kütüphane Sınırlarına Uyum:**  
   Proje kuralları gereği BFS en kısa yol, derece merkeziyeti, bağlantılı bileşen analizi ve Jaccard benzerliği hesaplamaları hiçbir harici graf kütüphanesi kullanılmadan sıfırdan yazılmıştır. `NetworkX` ve `Matplotlib` yalnızca `src/visualizer.py` içinde çizim amacıyla kullanılmıştır.
4. **Üniversite Takma Ad (Alias) Normalizasyonu:**  
   `main.py` içinde `data/universities.json` okunarak `BTU`, `MIT`, `METU`, `ODTU`, `ITU` gibi kısaltmalar kanonik ASCII üniversite isimlerine (`Bursa Technical University`, `Middle East Technical University` vb.) eşlenir. Kullanıcı sorgu sırasında kısaltma girse dahi doğru sonuç döner.

---

## 3. Gerçekleştirilen 10 Zorunlu Sorgu (`src/queries.py`)

1. **Temel Listeleme (`list_by_field`, `list_fields_of_academician`, `list_by_university`):**  
   Belirli bir alanda çalışan akademisyenleri, seçilen bir akademisyenin çalışma alanlarını ve bir üniversitedeki akademisyenleri büyük/küçük harf duyarsız (`_norm`) ve alias destekli olarak listeler.
2. **En Kısa Bağlantı Yolu (`shortest_path_bfs`):**  
   Akademisyen-Alan iki parçalı (bipartite) grafı üzerinde `collections.deque` (FIFO kuyruk) ile Genişlik Öncelikli Arama (BFS) uygular. `visited` sözlüğünde tutulan ebeveyn işaretçileri (parent pointers) ile iki akademisyen arasındaki en kısa `Akademisyen -> Alan -> Akademisyen` zincirini çıkarır.
3. **Merkezi Düğümler (`top_central_nodes`):**  
   Derece merkeziyeti (degree centrality) ölçütüyle en çok alanda çalışan akademisyenleri ve en çok akademisyenin çalıştığı popüler alanları sıralar.
4. **Bağlantılı Bileşenler (`connected_components_summary`):**  
   Akademisyen Benzerlik grafı üzerinde BFS tabanlı bileşen taraması yaparak birbirinden kopuk araştırma gruplarının sayısını, en büyük kümenin kişi sayısını ve ağın tamamen bağlı olup olmadığını raporlar.
5. **En Benzer 5 Akademisyen (`top_similar_academicians`):**  
   Seçilen bir akademisyenin uzmanlık kümesi ile diğer akademisyenlerin uzmanlık kümeleri arasında **Jaccard benzerliği** ($\frac{\vert{}A \cap B\vert{}}{\vert{}A \cup B\vert{}}$) hesaplayarak en yüksek skora sahip 5 akademisyeni ortak alanlarıyla birlikte döndürür.
6. **Üniversitelerin Güçlü Alanları (`top_fields_per_university`):**  
   Her üniversite için o alanda çalışan akademisyen sayısına göre ilk 5 çalışma alanını sıralar.
7. **Benzer Üniversite Çiftleri (`most_similar_universities`):**  
   Her üniversitenin tüm akademisyenlerinin alanlarını tek bir birleşim kümesinde toplayarak alan profili birbirine en çok benzeyen üniversite çiftlerini Jaccard skoruyla sıralar.
8. **Üniversiteler Arası İşbirliği Önerisi (`cross_university_collaborations`):**  
   Aynı kurum içi eşleşmeleri filtreleyerek (`_norm(u1) != _norm(u2)`) yalnızca farklı üniversitelerde görev yapan en benzer akademisyen çiftlerini önerir.
9. **Nadir Alanlar (`rare_fields`):**  
   Yalnızca 1 veya 2 üniversitede çalışılan niş araştırma alanlarını ve hangi kurumlarda çalışıldığını tespit eder.
10. **Danışman Önerisi (`recommend_advisors`):**  
    Kullanıcının girdiği ilgi alanları kümesi ile akademisyenlerin uzmanlık alanları arasındaki Jaccard benzerliğini hesaplar; isteğe bağlı olarak tek bir üniversiteyle (`university_filter`) filtrelenebilir sonuç listesi sunar.

---

## 4. Görselleştirme (`src/visualizer.py`) ve CLI (`src/cli.py`)

* **Genel Ağ Görünümü (`plot_overview`):** Grafı `spring_layout` algoritmasıyla yerleştirir; düğüm boyutlarını dereceyle orantılı ölçeklendirir. Yüzlerce düğümlü ağlarda okunabilirliği korumak için düğüm sayısını en yüksek dereceli 150 düğümle sınırlar ve yalnızca yüksek dereceli merkez düğümleri etiketler.
* **Yakın Çevre Alt Grafı (`plot_ego_subgraph`):** Kullanıcının seçtiği bir akademisyen, alan veya üniversitenin 1-komşuluk alt grafını (`nx.ego_graph`) çizer; merkez düğümü kırmızı, komşularını mavi renkle vurgular ve kenar ağırlıklarını gösterir. Çıktılar `outputs/` dizinine 200 DPI PNG olarak kaydedilir.
* **Hata Toleranslı CLI (`run_cli`):** 0–12 arası menü seçenekleri sunar. `try...except` blokları ile olmayan akademisyen/alan adı veya hatalı menü tuşlamalarında programın çökmesini engeller ve kullanıcıya açıklayıcı uyarı mesajı gösterir.

---

## 5. Doğrulama ve Birim Testleri (`tests/test_queries.py`)

`unittest` kütüphanesi kullanılarak 10 zorunlu sorgunun tamamını kapsayan 9 birim testi yazılmış ve çalıştırılmıştır:

```bash
python -m unittest tests/test_queries.py
# Ran 9 tests in 0.002s - OK
```

Test senaryoları; temel listelemeleri, BFS ile en kısa yol ve ulaşılamayan düğüm durumlarını, bağlı bileşen sayımını, Jaccard benzerlik skorlarını, üniversiteler arası işbirliği filtresini, nadir alan tespitini ve `"BTU"` kısaltmasıyla filtreli danışman önerisini doğrulamaktadır.

---

## 6. Yapay Zekâ (AI) Kullanım Beyanı

Proje kuralları gereği yapay zekâ araçlarından yararlanılan kısımlar aşağıda şeffaf biçimde belirtilmiştir:

* **Kullanılan Araç:** Gemini (AI Kodlama Asistanı)
* **Kullanım Kapsamı:**
  * `src/queries.py`, `src/visualizer.py`, `src/cli.py` ve `main.py` dosyalarının modüler iskeletlerinin oluşturulması, docstring ve hata yakalama bloklarının düzenlenmesi.
  * `tests/test_queries.py` birim test senaryolarının yapılandırılması.
* **Doğrulama:** Üretilen tüm kodlar tarafımdan satır satır incelenmiş, `data/universities.json` ve `data/processed/academicians.json` veri şemasına göre uyarlanmış ve yerel Python ortamında birim testleri ile CLI üzerinden çalıştırılarak doğrulanmıştır.