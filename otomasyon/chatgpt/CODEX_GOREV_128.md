# CODEX GÖREVİ 128 — Derleyicinin sabit sınırları: sessiz yanlış ya da çökme kalmasın

**1.0 ölçütü: H3 (doğruluk), H0** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex128_bulgular.md`de "1.0 sonrası" başlığına yazılır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 90 dakikada bitmezse o anki sonucu yaz, sonrakine geç. Her madde bitince commit at.

**KAYNAK (salt oku):** `/home/msyrt/Desktop/kc126/docs/drivers/codex126/` (`SINIRLAR.md`, `MODUL.md`, B126 yamaları) ve `codex126_bulgular.md`.
**BİÇİM:** depodaki `selfhost/`, `stdlib/`, `tohum/`, `runtime/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md` DEĞİŞMEZ. Çıktı `docs/drivers/codex128/` altında bağımsız, sıralı yamalar (`P128_NN.patch/.md`). Deneme izlenmeyen kopyada (`build/oneri/`). Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga128` dalının ilk commit'i; N126_01–14 ve C126_01 bu tabanda UYGULANMIŞTIR. Birleştirme ve rebase YOK, **push ve PR YOK**: yalnız yerel commit. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI VE YÜKLÜ; tam takım koşuyor:** `make` en çok -j2, QEMU yok, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma. Her deneme `systemd-run --user --scope -p MemoryMax=2G` ile koşar.
**KAPSAM:** `docs/drivers/codex128*`, `test/sinir128/**`, `tools/derleme/*128*`, `tests/drivers/mk/128-sinir.mk`, `test/kapi_haritasi.d/128-sinir.tsv`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Bilinen dört kusur (yama)
1. C126-008: dokuzuncu yeniden yayımda (`yeniden_mangle`, `yeniden_si_coz`, `tip_yeri`; 8 adım) üretilen çağrı tanımsız. Sınırı kaldır: ziyaret kümesiyle çevrimi bul, zincir boyu serbest.
2. C126-009: 17 yıldızlı yeniden yayımda T002 (`kullan_adlari`, 16). Aynı yöntem.
3. C126-007: 34 işlevli gerçekzamanlı çevrim kabul ediliyor (RT005 dışarı taşınmıyor). Güvenlik kuralıdır: kanıt bitmezse RET.
4. C126-002/003: 20.000 iç içe blokta ve tipte sinyal 11. Ayrıştırıcıda belgeli derinlik sınırı ve anlaşılır tanı (var olan derinlik tanısı varsa o kod); sınır 8 MiB yığında, Windows'un 1 MiB'lık yığınında ne olduğunu da yaz.
## B. Kalan bütün sabit sınırlar
5. `SINIRLAR.md` tablosundaki HER satır için: sınır aşılınca sonuç nedir (ret / yalnız yavaş / sızıntı / SESSİZ YANLIŞ / çökme)? Tanık programı sınırın bir altında, tam üstünde ve iki katında `--check`, `--llvm`, `clang`, ASan ile koştur; beklenen değer elle. Özellikle `br_duz` (8), `br_sarma` (6), `mono_alan_bilgi` (8), `alici_tn` (1024 yuva çakışması), `tip_kesfi` (4096 uzmanlaşma), `ds_yerel_ekle` (64), `ds_islev_ic` (24/32), `ea_param_tutmuyor` (32).
6. Sessiz yanlış ya da çökme bulunanların her birine yama; "yalnız ihtiyatlı ret" olanlar tanıda nedeni söylüyor mu?
## C. Modül yükleyici
7. B126 yaklaşımını sürdür: 400 ithalde 80.200 ağaç açılışını azalt, kabuk denetimindeki CPU gerilemesini gider. Kabuk ve 100/200/400 zincirde ölçülebilir kazanç yoksa yama verme, nedenini yaz.
## D. Kapı ve teslim
8. `calistir_sinir128`: her sınırın iki yanı; 60 saniyeden kısa; onarılmamışlar gerekçeli bekleyen listesinde ve onarılınca listeden düşmeyi zorlar.
9. Bütün yamalar üst üste: izlenen `.kem`lerde `--checkdump` ve `--llvm` tabanla aynı (fark varsa her satır gerekçeli), iki kuşak IR aynı, kabukta 41 dönüşümlü çift. `docs/drivers/codex128/SIRA.md`, `codex128_ilerleme.md`, `codex128_bulgular.md` (en üstte üç cümle). `calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari` yeşil.
