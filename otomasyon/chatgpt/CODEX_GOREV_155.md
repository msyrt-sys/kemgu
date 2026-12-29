# CODEX GÖREVİ 155 — 1.0'a ne kaldı: tek komut, kanıtlı yanıt

**1.0 ölçütü: H8** (ve H0–H8'in hepsinin izlenmesi; `belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** 1.0 ölçütleri elle yazılmış bir tabloda duruyor. Hangi ölçütün hangi kapıyla, hangi tarihte, hangi commit'te ölçüldüğü tek yerden görülemiyor. Tablo bayatlayınca kimse fark etmiyor. Sürüm notları da taslak.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `editor/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md` ve `belgeler/` altında aşağıdaki iki dosya dışındaki her şey (belgeleri dalga 154 düzenliyor). Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga155` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA. Gerçek aygıt ve sistem ayarı yok.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, tam takım yok, QEMU yok.
**KAPSAM:** `belgeler/KEMGU_1.0_Hedefi.md`, `belgeler/Surum_Notlari_1.0.md`, yeni `tools/kabul/**`, `tests/kabul155/**`, `tests/drivers/mk/155-kabul.mk`, `docs/drivers/codex155*`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Ölçüt tanımı
1. Her H0–H8 ölçütünü alt maddelere ayır: iddia, eşik, onu ölçen kapı, kanıt türü (otomatik / fiziksel / kullanıcı kararı). Tek kaynak `tools/kabul/olcut.tsv`. Belgede olmayan yeni ölçüt UYDURMA; belgede olup kapısı bulunmayanı "ölçülmüyor" diye yaz.
2. Belgedeki her sayıyı ve kapı adını bugünkü depoyla karşılaştır: kapı var mı, takımda koşuyor mu, sayı kaydıyla aynı mı? Farkları listele.
## B. Araç
3. `python3 -B -X utf8 tools/kabul/durum.py`: her maddeyi **karşılandı / açık / bayat / ölçülmüyor / kullanıcı kararı** diye yazar. Kanıtı `build/zaman.tsv` ve kapı günlüklerinden, verilen bir takım çıktısından (`--takim <dosya>`) ya da kayıtlı fiziksel sonuçtan (`tools/kabul/fiziksel.tsv`: tarih, commit, ne ölçüldü; bugün bilinenleri depodaki belgelerden doldur) okur. Kanıt yoksa asla "karşılandı" demez. Kendisi kapı koşturmaz.
4. Kanıtın commit'inden sonra o ölçütün yüzeyine (kapı haritası `test/kapi_haritasi*`) dokunulduysa "bayat" der.
5. Çıktı: terminalde kısa Türkçe tablo, `--md` ile belge bölümü, `--json`. Belgedeki tablo bu araçla ÜRETİLİR; elle yazılan bölüm ayrı kalır.
## C. Sürüm notları
6. `Surum_Notlari_1.0.md`: kullanıcıya dönük, üç sayfadan kısa: ne var, ne yok, bilinen sınırlar, desteklenen makineler, nasıl kurulur. Her iddianın yanında kanıt kapısı (yorum olarak). Kanıtsız iddia çıkar. Bilinen sınırlar `LOOP.md`'deki açık G maddelerinden, kullanıcının anlayacağı dille.
## D. Kanıt ve teslim
7. Kapı `calistir_kabul155` (1 dakikadan az). En az 12 sabotaj: silinmiş kapı, eski commit, eksik kanıt, yanlış sayı, elle değiştirilmiş tablo, kırmızı kapı günlüğü, kullanıcı kararını "karşılandı" sayma.
8. `codex155_ilerleme.md`, `docs/drivers/codex155_bulgular.md`. `calistir_kabul155 calistir_belge_baglari calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler lint` yeşil (`git fetch` yapma).
