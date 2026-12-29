# CODEX GÖREVİ 146 — Masaüstünün bütün kapıları yeni görünümle aynı fikirde olsun

**1.0 ölçütü: H6 (masaüstü)** (`belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** Dalga 139 masaüstünün görünümünü bilerek değiştirdi (duvar kâğıdı, düğmeler, seçim, pencere başlığı). Tam takım HP G6'da koşunca, 139'un koşmadığı eski kapılar kırmızı çıktı: hâlâ eski görünümü bekliyorlar. Bu yüzden 115. paket birleşemiyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her kapı bitince commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `belgeler/dil/`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. `test/kullanici/**` yalnız masaüstünde gerçek bir kusur bulursan ve tek satırlık gerekçeyle. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga146` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA. Gerçek diske yazma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok 1 QEMU, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma.
**KAPSAM:** `tests/qemu/**`, `tests/drivers/**` içinde masaüstü kâhinleri ve onların `mk` dosyaları, `belgeler/kullanici/**` ve kılavuz görüntüleri, `docs/drivers/codex146*`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Kırmızı kapılar (G6 günlüğünden)
1. Eski duvar özeti bekleyenler (`EKRAN OZET duvar … 38fd50c1…` yerine `cdbeacd0…`): `calistir_gecikme107`, `calistir_gop_tam_hd`, `calistir_masa108`, `calistir_pxe107`, `calistir_g6_kabul_prova` ("eksik veya yanlış bölge özeti").
2. "hazır anında eksik masaüstü": `calistir_x86_masaustu_temel`, `calistir_x86_masaustu_dayanim_kisa`. Süre sınırı 7 sn: `calistir_bm_x86_ekran_fare_bolum_ps2` (`masaüstü ilk`).
3. Hücre bekleyip bulamayanlar (`Masaüstü hücreleri '> '`, `'Terminal'`, `'Dosyalar'`, `'Terminal 1'`): `calistir_kilavuz`, `calistir_x86_kabul89`, `calistir_x86_ortak_disk`, `calistir_x86_ek89`, `calistir_kilavuz137`.
4. `calistir_x86_akicilik89`: ölçüm için değiştirilen masaüstü kaynağı artık denetimden geçmiyor (1 hata).
5. Sonra ağacın geri kalanını tara: masaüstünü açan ya da piksel/özet bekleyen, 139 ve 141'den sonra koşulmamış her kapı.
## B. Kural
6. Beklenti kopyalanmaz, tek kaynaktan okunur: aynı duvar özeti ve hücre renkleri kaç dosyada yazılıysa hepsi 139'un ortak tanımına bağlanır ki bir sonraki tasarım değişikliği tek yerde yapılsın.
7. Yeni beklenti ancak görüntüye bakılıp doğru olduğu görüldükten sonra yazılır. Kapıyı gevşetme, süre uzatma, bölgeyi küçültme yok. Farkın nedeni masaüstündeki bir kusursa kapı değil masaüstü düzelir.
8. Her kapıda bir sabotaj: yanlış renk ya da kaymış hücre hâlâ yakalanıyor.
## C. Teslim
9. `codex146_ilerleme.md`: kapı → neden → değişiklik → sonuç tablosu. Yukarıdaki kapıların hepsi, `calistir_masa141`, 135 ve 139 kapıları iki mimaride, `calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler lint` yeşil (`git fetch` yapma).
