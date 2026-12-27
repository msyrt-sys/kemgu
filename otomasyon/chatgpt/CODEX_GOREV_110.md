# CODEX GÖREVİ 110 — Dil ve standart kütüphanenin bağımsız sınanması

**1.0 ölçütü: H0 (başarım), H2 (dil donar), H3 (garantiler), H8 (belgeler)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex110_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç; yarım kalan madde ağacı kırık bırakmaz.

**DALGA TABANI:** `codex/dalga110` dalının ilk commit'i (`entegre/111`den). `make test_secili TABAN=` için onu kullan. Teslimden önce `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.

**MAKİNE PAYLAŞIMLI:** Dalga 109 aynı anda `kc109`da sürücü ve QEMU işlerini yapıyor; o ağaca dokunma. Bu dalgada **QEMU KOŞMA**. `make` en çok -j2, üretilen program en çok 4 koşut. Elle koştuğun her üretilmiş program `~/sinirli.sh <komut>` (8 GB sınır) ile koşar. Tam takım KOŞMA.

**DERLEYİCİYE DOKUNMA:** `selfhost/`, `tohum/`, `src/`, `runtime/`, `drivers/`, `boot/`, `linker/` SALT OKUNUR. Kusuru onarma; en küçük programıyla **C110-xxx** kaydı aç. Her kayıt: kaynak (en çok 15 satır), beklenen, ölçülen, tekrar komutu, hangi sınıf (SESSİZ YANLIŞ / BELLEK / DERLEME DÜŞÜYOR / YANLIŞ RET / ÇÖKME), kaç programı etkilediği. Aynı kökü iki kayda bölme.
**BU KÖKLER BİLİNİYOR, yeniden kaydetme:** `metin` kılığındaki kilit/dosya/soket tutamaçları (G227); bit işleçleri ve tekli işleçler yanlış tipte (G228); `ver bir()` / ödünç bağlamaya atama (G233, G234); iki modül ötede görev paylaşımı ve yerelin başvurusunun generic kapanışla kaçması (G257–G261); `LOOP.md`deki açık G kayıtları.

**KAPSAM:** `tools/derleme/` altında YALNIZ yeni dosyalar (`dilsinama110*.py`), `test/dilsinama110/**`, `test/stdlib/**`, `stdlib/**` (yalnız C bölümündeki onarımlar, imza değişmez), `test/programlar110/**`, `tests/programlar/**`, `belgeler/kitap/**`, `docs/drivers/codex110_*`, `test/kapi_haritasi.d/110-*.tsv`, `tests/drivers/mk/110-dil.mk`, `belgeler/Surum_Notlari_1.0.md`, `otomasyon/chatgpt/**`, üretilen haritalar. `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/altin`, `belgeler/dil/` YASAK.

## A. "Denetim OK, derleme düşüyor" matrisi (H2, H3) — ana teslim
1. Program üreteci: **konum** (bildirim, atama, alan, dizi gözü, argüman, metot argümanı, `ver`, koşul, `eşleş` konusu ve kolu, kapanış gövdesi, generic gövde, modülden gelen işlev, `uygula` metodu, `sabit`) × **tip biçimi** (her sayı tipi, kesirli, mantıksal, karakter, metin, yapı, generic yapı, yüklü ve yüksüz çeşit, iç içe `seçimlik`/`sonuç`, `Dizi`, `&`/`&değişken`, işlev tipi, tekkez, sabitsüre, vektör, görev, kanal) × **değer biçimi** (literal, yerel, çağrı, alan, göz, kapanış, `eğer` ifadesi). Her programın beklenen sonucu üreteçte BAĞIMSIZ hesaplanır.
2. Değişmezler: (a) `--check` OK ise `--llvm` + `clang -O0` hatasız; (b) çıktı beklenenle aynı; (c) -O2 aynı; (d) ASan/UBSan temiz; (e) `--check` RET ise tanı kodu dil tanımında o ihlal için yazılı kod. Tek etmen, ikili, sonra örneklenmiş üçlü birleşimler.
3. Küçültücü ve kök gruplama: her ihlal en küçük programa iner; aynı kökten gelenler tek kayıt. Sonuç tablosu: sınıf × kök × etkilenen program.
4. Kapı `calistir_dilsinama110`: sabit tohum, en çok 20 sn; açık kusurların en küçük örnekleri `test/dilsinama110/acik/` altında, kusur kapanınca kapı "KAPANDI, taşı" der. Üretecin kendisi üç sabotajla sınanır.
## B. Düşmanca programlar (H3)
5. Dilin ilan ettiği her garanti için (sınır denetimi, sıfıra bölme, kaydırma, taşma sarması, null yokluğu, lineer tüketim, görevler arası paylaşım, gizli değerin dallanmaya girmemesi, `güvensiz` dışında ham işaretçi) `belgeler/dil/`den cümle cümle 10'ar düşmanca program. Beklenen: derlemede red ya da belirli panik. Sessiz kabul her zaman C110 kaydı.
## C. Standart kütüphane (H2, H8)
6. `stdlib/**` dışa verilen her işlev için: çağrılıyor mu, hangi testte, sınır değerleri var mı? Tablo. Testsiz olanlara Python kâhinli test (boş girdi, tek öğe, en büyük/en küçük sayı, UTF-8 çok baytlı, 100 bin öğe).
7. `metin`, `json`, `regex`, `sirali`, `eslem`, `matris`, `istatistik`, `zaman`: Python eşine karşı 2.000'er rastgele girdi. Kütüphane kusuru stdlib'de ONARILIR (imza değişmeden, önce kırmızı test); derleyici kusuru kayda geçer.
8. Karmaşıklık: her işlev n, 2n, 4n, 8n ile ölçülür (`-O2`, talimat değil süre; yük yüksekse oranla). Karesel olması gerekmeyen kareseller listelenir ve stdlib içindeyse onarılır.
## D. Gerçek programlar (H0, H2)
9. `test/programlar110/`: 300–800 satırlık altı gerçek program (ifade yorumlayıcı, metin biçimlendirici, basit veritabanı dosyası, zamanlayıcı benzetimi, sıkıştırıcı, sözdizimi renklendirici). Her birinin C ve Python eşi; çıktı birebir. Yazarken karşılaştığın her dil pürüzü (gereksiz anotasyon, kötü tanı iletisi, eksik kütüphane işlevi) `codex110_bulgular.md`de "Dil pürüzleri" tablosuna: örnek + öneri.
10. Aynı altı programda CPU süresi ve tepe bellek C'ye oranla. 1,5 katı aşan her iş için hangi yapıdan geldiği, en küçük çekirdek örnekle.
## E. Dil kitabı (H8)
11. `belgeler/kitap/` örneklerinin hepsi koşuyor mu, anlatılan çıktı gerçekten o mu? Dil tanımındaki her kuralın kitapta karşılığı var mı? Eksikler yazılır.
## F. Teslim
12. Kısa kapılar `test_tumu`ya (toplam en çok 60 sn), uzunlar `test_dayaniklilik`e. `kapi_sinifi_*:` satırı, `tools/kosucu/bellek.tsv` satırı, kapı haritası kaydı; `calistir_uretilenler`, `calistir_kapi_kayit`, `calistir_belge_baglari`, `lint` yeşil. Windows'ta satır sonu `\r\n` olabilir, araçlar bunu eşitlemeli.
13. `docs/drivers/codex110_ilerleme.md`, `docs/drivers/codex110_bulgular.md` (başta: kök başına bir satırlık C110 tablosu, önem sırasıyla); taslak PR.
