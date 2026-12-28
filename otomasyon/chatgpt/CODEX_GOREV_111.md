# CODEX GÖREVİ 111 — Yüke dayanıklı kapılar, kullanıcı programlarında bellek, ağ kapanışı

**1.0 ölçütü: H4 (uzun ömür ve bellek), H6 (kapılar güvenilir), H7 (KEMGU-OS)** (`belgeler/KEMGU_1.0_Hedefi.md`; numara uymuyorsa belgedeki karşılığını yaz). Ölçüte bağlanamayan fikir `codex111_bulgular.md`de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç; yarım kalan madde ağacı kırık bırakmaz. Her bölüm bitince commit at.

**DALGA TABANI:** `codex/dalga111` dalının ilk commit'i (`entegre/112`den). `make test_secili TABAN=` için onu kullan. Teslimden önce `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.

**MAKİNE PAYLAŞIMLI VE YÜKLÜ** (yük 45–60, 20 çekirdek): aynı anda en çok 3 QEMU, `make` en çok -j3. Dalga 109 `kc109`da çalışıyor; o ağaca dokunma. Tam takım KOŞMA. Elle koştuğun her üretilmiş program `~/sinirli.sh <komut>` ile koşar.

**DOKUNMA:** `selfhost/`, `tohum/`, `src/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyici kusuru onarılmaz, en küçük programıyla **C111-xxx** kaydı olur.

**KAPSAM:** `tests/qemu/**`, `tests/drivers/**`, `test/kullanici/**`, `test/ornekler/kem_os*`, `drivers/**`, `runtime/` içinde KEMGU-OS çekirdek ve mimari dosyaları (yukarıdaki yasaklar dışında), `tools/kapi/**`, `test/kapi_haritasi.d/111-*.tsv`, `tests/drivers/mk/111-*.mk`, `docs/drivers/codex111_*`, `belgeler/Surum_Notlari_1.0.md`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Yük altında yanlış kırmızı (ana teslim)
Son üç tam takımda, çekirdek IR'ı bit bit aynıyken, yük 50–70 iken şu kapılar kırmızı verdi: `calistir_bm_x86_klavye16`, `calistir_bm_x86_cok_surec_hesap`, `calistir_x86_erken_gop`, `calistir_bm_x86_ps2_irq`, `calistir_bm_x86_disk`, `calistir_bm_x86_ekran_fare_bolum_ps2`, `calistir_bm_x86_smp_surec_hesap`, `calistir_bm_x86_es101`. İleti hep `BeklemeAsimi: … 15 sn sınırı` ya da `ERKEN_EKRAN_HATA adım=2 hata_renkli_piksel=0`.
1. Her biri için önce AYIR: test mi sabırsız, çekirdekte gerçek bir kayıp olay mı var (yitik kesme, düşen tuş, geç uyanma)? Kanıt: konuk saati, seri kayıt, QMP durumu. Yükü `stress` yerine kendi kısa işlemci işinle üret (en çok 12 süreç, en çok 3 dakika). Gerçek kusur çıkarsa çekirdekte onar; süreyi uzatmak onarım DEĞİLDİR.
2. Sabırsız olanlarda duvar saati sınırı yerine **ilerleme** ölçüsü: konuğun işlediği komut/konuk saati/seri çıktı ilerlediği sürece bekle; ilerleme durunca kısa sürede kırmızı. Ortak yardımcı `tests/qemu/bekle.py`de tek yerde. Gerçekten takılan konuk en geç 60 sn'de kırmızı vermeli (sabotajla göster).
3. `tests/qemu` ve `tests/drivers` altında duvar saatine bağlı öteki sınırların tablosu: kapı, sınır, yüksüz ölçülen süre, pay. Payı 5 katın altında olanları aynı yardımcıya geçir.
4. Kanıt: sekiz kapı yük altında 5'er kez yeşil; her birinin eski sabotajları hâlâ kırmızı.
## B. Kullanıcı programlarında sızıntı (H4)
`sunucu` ELF'i `--tahliye` olmadan derlendiği için istek başına 3,6 KB sızdırıyordu (onarıldı, `calistir_hizmet111`). Aynı bayrakla derlenmeyen öteki uzun ömürlü programlar ölçülmedi: `masaustu`, `tarayici`, `nc`, `ssh`, `editor`, `kabuk`.
5. Her biri için iş başına bellek eğimi, iki mimaride: en az 1.000 iş (tuş, sayfa açma, pencere aç/kapa, satır). Tablo: önce, sonra. Yöntem `calistir_hizmet111`deki gibi süreç çerçevesi + çekirdek yığını tepesi.
6. Eğimi sıfır olmayanı onar (`--tahliye` ile derlemek ya da kalan başvuruyu bırakmak). `--tahliye` ile derlenen programda bir kusur görürsen C111 kaydı.
7. Kısa kapı (en çok 40 sn) + uzun sürüm `test_dayaniklilik`te.
## C. Ağ kapanışı
8. G244: x86'da art arda 33. kısa bağlantı RST alıyor, yaklaşık 4 sn sonra düzeliyor; 32 soket yuvası kapanış bekliyor. Bekleyen kapanışlar yeni bağlantıya yer açmalı (en eskisi bırakılır), veri kaybı olmadan. ARM64'te aynı ölçüm. 500 ardışık kısa bağlantı, 0 RST.
9. G246: ARM64'te Ctrl+C `bekle`yi ve istemde yazılan satırı kesmiyor; x86 satırı iptal ediyor ama `bekle`yi kesmiyor. İki mimaride aynı sözleşme: satır iptal, `bekle` kesilir, çıkış kodu 143/130 için var olan kuralı izle.
## D. Teslim
10. Kısa kapılar `test_tumu`ya (toplam en çok 60 sn), uzunlar `test_dayaniklilik`e; `kapi_sinifi_*:` satırı, `tools/kosucu/bellek.tsv`, kapı haritası; `calistir_uretilenler calistir_kapi_kayit calistir_belge_baglari calistir_paylasim_denetimi lint` yeşil. Windows'ta satır sonu `\r\n` olabilir.
11. `docs/drivers/codex111_ilerleme.md`, `docs/drivers/codex111_bulgular.md`; taslak PR.
## E. Ek havuz (vakit kalırsa)
12. Dört vCPU'da kabuk + masaüstü + ağ birlikte 30 dakika, iki mimaride: süreç, soket, dosya tanıtıcısı ve bellek sayaçları başlangıca döner.
