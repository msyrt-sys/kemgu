# CODEX GÖREVİ 148 — Kitabı okuyan, orta boy programı takılmadan yazabilsin

**1.0 ölçütü: H2 ve H8** (`belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** Dalga 145 sekiz program yazarken 11 yerde takıldı; dokuzu belge boşluğu (`docs/drivers/codex145_bulgular.md`). Kitap (`belgeler/kitap/01…17`) bu soruların yanıtını ya vermiyor ya da başka yerde veriyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/kullanici/**`, `belgeler/dil/`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga148` dalının ilk commit'i (dalga 145'in üstünde). Birleştirme, rebase, push ve PR YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yok, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma. Dalga 146 (`belgeler/kullanici/**`, masaüstü) ve 147 (`test/*harness*`, `tools/kosucu/**`) aynı anda çalışıyor; onların dosyalarına girme.
**KAPSAM:** `belgeler/kitap/**`, `ornekler/orta145/**` (taşıma dahil), `examples/**`, `tests/orta145/**`, kitap kapısının örnek listeleri, `docs/drivers/codex148*`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Boşlukları kapat
1. C145-001…010'un her biri kitapta ilgili derste, çalışan ve kapının derleyip çıktısını denetlediği kısa bir örnekle: argüman okuma, okunamayan dosyayı boş dosyadan ayırma, `metin_kes`in üçüncü parametresi, tam32 değişkeni yazdırma, iki dosyalı `genel` yapı ve `genel` alan, `metin_bayt` ve 127'den büyük baytlar, tutamaç denetimi, ayrılmış sözcükler, `değil`.
2. Kitabın başına bir "nasıl yaparım" dizini: iş → ders ve bölüm (en az 40 satır), her bağlantı kapıda sınanır.
## B. Sekiz programı öğretim malzemesi yap
3. `ornekler/orta145` deponun örnek klasörüne taşınır: `examples/orta/<program>`. Bütün yollar, kapı ve haritalar güncellenir.
4. Kitaba yeni bir ders: bu programlardan birinin (ör. `defter`) boş dosyadan bitmiş hâle adım adım kuruluşu; her ara adım derlenir ve koşar.
## C. Yeni okuyucu denemesi
5. Kitabın bütün alıştırmalarını (`cozumler.md`ye bakmadan) yalnız kitapta anlatılanla çöz. Takıldığın her yer bir bulgudur (C148-xxx): kitabı düzelt, sonra yeniden dene. Çözümlerini `cozumler.md` ile karşılaştır; yanlış ya da eski çözüm varsa düzelt.
6. Yalnız düzelttiğin kitabı kullanarak üç yeni program daha yaz (200–300 satır; 145'tekilerden farklı konular) ve takılma sayısını 145'inkiyle karşılaştır.
## D. Teslim
7. `docs/drivers/codex148_bulgular.md`, `otomasyon/chatgpt/codex148_ilerleme.md`. `calistir_kitap calistir_belge_baglari calistir_orta145 calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler calistir_chatgpt_kopru lint` yeşil (`git fetch` yapma).
Dil sade ve kısa: kısa cümle, terim ilk geçtiği yerde açıklanır.
