# CODEX GÖREVİ 208 — Tam takım süresi: 74 dakikadan 40 dakikanın altına, hiçbir sınama kaybolmadan

**1.0 ölçütü: H7 (geliştirme hızı, güvenilir kapı)**.

**Neden:** Her paket iki ya da üç tam takım istiyor; takım tek ağır test makinemizde (x86-64, 12 iş parçacığı, KVM var) 74 dakika sürüyor. Bütün işin darboğazı bu. Üstelik kırmızıların bir bölümü ürün hatası değil, yük altında sabit süre bekleyen testler.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `tools/kosucu/` (takim.py, uzun_once.py, genis*.py, hizli.py, sureler.tsv), `test/olcum/`, `docs/drivers/` içindeki koşucu belgeleri.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `drivers/`, `boot/`, `tohum/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya, 10.57.0.0/24'e ve gerçek aygıta bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı KOŞMA (onu Claude koşar).
**DALGA TABANI:** `codex/dalga208` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `Makefile` ve `tests/drivers/mk/**` (yalnız bağımlılık, sıra, ortak ürün; kapı silinmez), `tools/kosucu/**`, `tools/kapi/**`, `tests/qemu/**` ve `tests/drivers/**` (bekleme ve ortak imaj), `test/olcum/**` (eşik gevşetmek yok), `docs/drivers/codex208*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/208-*.tsv`, üretilen haritalar.

1. Harita: her kapının süresi ve CPU payı (`sureler.tsv` ve kapıların kendi kaydı; eksikse tek tek ölç), bağımlılık zinciri, kritik yol, aynı çekirdek imajının ya da aynı kullanıcı ELF'inin kaç kez üretildiği, aynı açılışın kaç kez yapıldığı. En pahalı 30 kalem tablosu.
2. Ortak ürün: aynı girdiden aynı imajı, ELF'i ya da IR'ı üreten kapılar içerik özetli tek önbellekten alsın (mevcut önbellekleri genişlet; anahtar derleyici, çalışma zamanı, bayrak ve kaynakları kapsar; bozma sınamaları kendi anahtarını alır).
3. Sıra: uzun ve tek iş parçacıklı kapılar başta; kritik yol kısalsın. 12 iş parçacığı ve 74 dakikalık bugünkü düzen için koşucu benzetimi yaz; önce benzetimin bugünü doğru tahmin ettiğini göster, sonra yeni düzenin tahminini.
4. Uzun kapıları böl: 200 sn üstündeki her kapı bağımsız parçalara ayrılıp eşzamanlı koşabilsin; bütün parçalar koşmadan kapı yeşil olmasın.
5. Yüke dayanıklılık: sabit süre bekleyen testler olay beklesin (`tests/qemu/bekle.py`); süre ÖLÇEN kapılar ayrı, tek başına koşulan bir kuyruğa gitsin. Hangi testin neden taşındığını yaz.
6. Kayıp yok kanıtı: önce ve sonra koşulan sınama adlarının (kapı, senaryo, bozma) listesi eşit; araçla denetlenir.
7. Kural başına bozma: atlanan parça, yanlış önbellek anahtarı, bayat ürün, sahte yeşil.

Kapanış: `calistir_takim208` (60 sn'den kısa), `docs/drivers/codex208_bulgular.md` (benzetim tahmini, en pahalı 30 kalem, kalanlar), `otomasyon/chatgpt/codex208_ilerleme.md`, envanter `docs/drivers/codex208_belgeler.tsv`. Yeşil: `calistir_takim208 calistir_kosucu calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve değiştirdiğin her kapının kendisi (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
