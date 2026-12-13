"""
Fault-tolerant command-line interface (CLI) module (Member 3).
Dispatches user selections to QueryEngine and NetworkVisualizer without crashing on invalid input.
"""

from typing import Optional
from src.queries import QueryEngine
from src.visualizer import NetworkVisualizer


MENU_TEXT = """
============================================================
      AKADEMİK UZMANLIK AĞI - SORGULAMA VE ANALİZ MENÜSÜ
============================================================
  1.  Temel Sorgular (Alana / Akademisyene / Üniversiteye göre listele)
  2.  İki Akademisyen Arası En Kısa Bağlantı Yolu (BFS)
  3.  Merkezi Düğümler (En yüksek dereceli akademisyen ve alanlar)
  4.  Bağlantılı Bileşen Analizi (Akademisyen Benzerlik Grafı)
  5.  Seçilen Akademisyene En Benzer 5 Akademisyen (Jaccard)
  6.  Her Üniversitenin En Güçlü 5 Alanı
  7.  Alan Profili En Benzer Üniversite Çiftleri
  8.  Üniversiteler Arası İşbirliği Önerileri (En benzer çiftler)
  9.  Nadir Alanlar (Yalnızca 1 veya 2 üniversitede çalışılan)
  10. Danışman Önerisi (İlgi alanlarına + opsiyonel üniversiteye göre)
  11. Görselleştirme: Genel Ağ Çizimi (PNG)
  12. Görselleştirme: Seçilen Düğümün Alt Graf Çizimi (PNG)
  0.  Çıkış
============================================================
"""


def run_cli(engine: QueryEngine, visualizer: Optional[NetworkVisualizer] = None) -> None:
    """Run the interactive CLI loop for all 10 queries and visualization actions."""
    viz = visualizer or NetworkVisualizer()

    while True:
        print(MENU_TEXT)
        choice = input("Seçiminiz (0-12): ").strip()

        try:
            if choice == "0":
                print("Program sonlandırılıyor.")
                break

            elif choice == "1":
                sub = input("Alt seçim [a: Alana göre, b: Akademisyene göre, c: Üniversiteye göre]: ").strip().lower()
                if sub == "a":
                    field = input("Alan adı: ").strip()
                    rows = engine.list_by_field(field)
                    if not rows:
                        print(f"[Uyarı] '{field}' alanında kayıtlı akademisyen bulunamadı.")
                    else:
                        print(f"\n'{field}' alanında {len(rows)} akademisyen bulundu:")
                        for r in rows:
                            print(f" - {r['title']} {r['name']} ({r['university']})")
                elif sub == "b":
                    name = input("Akademisyen adı: ").strip()
                    info = engine.list_fields_of_academician(name)
                    if not info:
                        print(f"[Uyarı] '{name}' isimli akademisyen bulunamadı.")
                    else:
                        print(f"\n{info['title']} {info['name']} ({info['university']})")
                        print("Çalışma Alanları:", ", ".join(info["fields"]))
                elif sub == "c":
                    uni = input("Üniversite adı: ").strip()
                    rows = engine.list_by_university(uni)
                    if not rows:
                        print(f"[Uyarı] '{uni}' üniversitesinde kayıtlı akademisyen bulunamadı.")
                    else:
                        print(f"\n'{uni}' üniversitesinde {len(rows)} akademisyen:")
                        for r in rows:
                            print(f" - {r['title']} {r['name']}: {', '.join(r['fields'])}")
                else:
                    print("[Uyarı] Geçersiz alt seçim. 'a', 'b' veya 'c' giriniz.")

            elif choice == "2":
                src = input("Başlangıç akademisyeni: ").strip()
                dst = input("Hedef akademisyen: ").strip()
                path = engine.shortest_path_bfs(src, dst)
                if path is None:
                    print("[Uyarı] Girilen akademisyenlerden biri veya ikisi veri setinde bulunamadı.")
                elif not path:
                    print(f"[Bilgi] '{src}' ile '{dst}' arasında bağlantı yolu bulunamadı.")
                else:
                    print("\nEn Kısa Yol:", " -> ".join(path))

            elif choice == "3":
                res = engine.top_central_nodes(top_n=10)
                print("\nEn Çok Alanda Çalışan Akademisyenler:")
                for item in res["top_academicians"]:
                    print(f" - {item['name']} ({item['university']}): {item['degree']} alan")
                print("\nEn Çok Akademisyenin Çalıştığı Alanlar:")
                for item in res["top_fields"]:
                    print(f" - {item['field']}: {item['degree']} akademisyen")

            elif choice == "4":
                comp = engine.connected_components_summary()
                print(f"\nToplam Bağlantılı Bileşen Sayısı: {comp['component_count']}")
                print(f"Graf Tamamen Bağlı mı?: {'Evet' if comp['is_fully_connected'] else 'Hayır'}")
                print(f"En Büyük Bileşen Kişi Sayısı: {comp['largest_component_size']}")

            elif choice == "5":
                name = input("Akademisyen adı: ").strip()
                similar = engine.top_similar_academicians(name, top_n=5)
                if similar is None:
                    print(f"[Uyarı] '{name}' isimli akademisyen bulunamadı.")
                elif not similar:
                    print(f"[Bilgi] '{name}' ile ortak alanı bulunan akademisyen yok.")
                else:
                    print(f"\n'{name}' için en benzer {len(similar)} akademisyen:")
                    for s in similar:
                        print(
                            f" - {s['name']} ({s['university']}) | Jaccard: {s['similarity']:.2f} "
                            f"| Ortak: {', '.join(s['shared_fields'])}"
                        )

            elif choice == "6":
                uni_tops = engine.top_fields_per_university(top_n=5)
                for uni, fields in list(uni_tops.items())[:15]:
                    formatted = ", ".join(f"{x['field']} ({x['academician_count']})" for x in fields)
                    print(f" - {uni}: {formatted}")
                if len(uni_tops) > 15:
                    print(f"... toplam {len(uni_tops)} üniversite listelendi (ilk 15 gösterildi).")

            elif choice == "7":
                pairs = engine.most_similar_universities(top_n=10)
                for p in pairs:
                    print(
                        f" - {p['university_1']} <-> {p['university_2']} "
                        f"| Jaccard: {p['similarity']:.2f} (Ortak alan: {p['shared_field_count']})"
                    )

            elif choice == "8":
                collabs = engine.cross_university_collaborations(top_n=10)
                for c in collabs:
                    print(
                        f" - {c['academician_1']} ({c['university_1']}) <-> "
                        f"{c['academician_2']} ({c['university_2']}) | Jaccard: {c['similarity']:.2f}"
                    )

            elif choice == "9":
                rares = engine.rare_fields(max_universities=2)
                print(f"\nYalnızca 1 veya 2 üniversitede çalışılan {len(rares)} nadir alan bulundu:")
                for r in rares[:25]:
                    print(
                        f" - {r['field']} ({r['university_count']} üniversite, "
                        f"{r['academician_count']} akademisyen): {', '.join(r['universities'])}"
                    )

            elif choice == "10":
                raw_fields = input("İlgi alanlarınızı virgülle ayırarak girin: ").strip()
                interests = [x.strip() for x in raw_fields.split(",") if x.strip()]
                if not interests:
                    print("[Uyarı] En az bir ilgi alanı girmelisiniz.")
                    continue
                uni_filter = input("Üniversite filtresi (boş bırakılırsa tüm üniversiteler): ").strip() or None
                recs = engine.recommend_advisors(interests, university_filter=uni_filter, top_n=10)
                if not recs:
                    print("[Bilgi] Girilen kriterlere uygun danışman bulunamadı.")
                else:
                    print(f"\nÖnerilen Danışmanlar (İlk {len(recs)}):")
                    for r in recs:
                        print(
                            f" - {r['title']} {r['name']} ({r['university']}) "
                            f"| Skor: {r['score']:.2f} | Eşleşen: {', '.join(r['matched_fields'])}"
                        )

            elif choice == "11":
                g_choice = input("Graf seçin [1: Akademisyen-Alan, 2: Benzerlik, 3: Alan, 4: Üniversite-Alan]: ").strip()
                # Map each menu choice to a graph and output filename.
                g_map = {
                    "1": (engine.bipartite_graph, "Akademisyen-Alan Ağı", "overview_bipartite.png"),
                    "2": (engine.similarity_graph, "Akademisyen Benzerlik Ağı", "overview_similarity.png"),
                    "3": (engine.field_graph, "Alan Birliktelik Ağı", "overview_fields.png"),
                    "4": (engine.uni_field_graph, "Üniversite-Alan Ağı", "overview_uni_fields.png"),
                }
                if g_choice not in g_map:
                    print("[Uyarı] 1 ile 4 arasında geçerli bir seçim yapınız.")
                    continue
                graph_obj, title, fname = g_map[g_choice]
                path = viz.plot_overview(graph_obj, title=title, filename=fname)
                print(f"[Başarılı] Genel ağ çizimi kaydedildi: {path}")

            elif choice == "12":
                g_choice = input("Graf seçin [1: Akademisyen-Alan, 2: Benzerlik, 3: Alan, 4: Üniversite-Alan]: ").strip()
                g_map = {
                    "1": engine.bipartite_graph,
                    "2": engine.similarity_graph,
                    "3": engine.field_graph,
                    "4": engine.uni_field_graph,
                }
                if g_choice not in g_map:
                    print("[Uyarı] 1 ile 4 arasında geçerli bir seçim yapınız.")
                    continue
                node = input("Merkez düğüm adı (Akademisyen, Alan veya Üniversite): ").strip()
                path = viz.plot_ego_subgraph(g_map[g_choice], center_node=node)
                print(f"[Başarılı] Alt graf çizimi kaydedildi: {path}")

            else:
                print("[Uyarı] Lütfen 0 ile 12 arasında geçerli bir menü numarası girin.")

        except ValueError as exc:
            print(f"[Uyarı] {exc}")
        except Exception as exc:
            print(f"[Hata] İşlem sırasında beklenmeyen bir durum oluştu: {exc}")