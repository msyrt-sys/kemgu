# Dalga 81 · H2 dil tanımı

AArch64 Linux, başlangıç 22.21 TSİ. Taban b39c4ad8, görev 1b4e48dd.
Başlangıçta sıfır bayt olan build/codegen ayrıldı. Mevcut LLVM çıktısı ve
çalışma zamanı ile make yeniden bağladı. İlk T001 denetimi iki derleyicide
de 2. satır 5. sütunda, --check rc 1, --checkdump rc 0.

## A · Kimlikler ve önceki belgeler

22.21–22.37. İlk kuralın iki örneği iki derleyicide geçti.
DT-TIP-001 → DT-TIP-X01 ve beklenen T001 satırı 2 → 3 ayrı ayrı
rc 1 verdi. İki değişiklik de geri alındı. make test_secili TABAN=b39c4ad8
759 sn, rc 0. Belge, BELGE15 ve kitap geçti. ATLANDI yok.

## B · Kaynaklardan doğrulanan içerik

22.38–22.49. EBNF, öncelik, tipler, ad çözümü, bellek, eşzamanlılık,
zaman niteleyicileri, panikler ve yerleşikler eklendi. İki --token
dökümü, C ve KEMGU normal imzaları eşleşti. Üretimde 46 sözcük, 131
yerleşik veya özel işlem ve 217 tanı satırı. İleti ayrışmaları
codex81_bulgular.md içinde. Dil denetimi 37 kural, 148 doğrulama geçti.
Yinelenen ES-003 ve DRF007 satırı 4 → 2 ayrı ayrı rc 1. Üç üretilen
tabloda ilk hücreyi sırayla bozmak üçünde de güncellik hatası verdi.
Geri yüklemeden sonra yeniden denetlendi. Beş panik deneyi iki
derleyicide de SIGABRT ile bitti. C81-006 ileti farkı kaydedildi.

make test_secili TABAN=67852b74 rc 0, 637 sn. Belge, kitap ve iki
BELGE15 koşumu geçti. ATLANDI yok. Seçici çalışırken aynı hedeflerin
kapsamındaki ek örnekler tamamlandı ve dil kapısı ayrıca çalıştırıldı.

## C · Örnekler ve kök kapı

22.49–23.00. make -f Makefile -f tests/drivers/mk/81-dil.mk calistir_dil_tanimi
10 sn. DT-TIP-009 → DT-TIP-091 çapa uyuşmazlığı, CAL-001 çıkış 7 → 8
iki derleyicide de beklenen 8 gelen 7, ayrı ayrı rc 1. Geri alındı.

Kök Makefile değişince seçici test_tumu çağırıyor. Bu nedenle
BUILD=build MAKEFILES=tests/drivers/mk/81-dil.mk make test_secili TABAN=bf1fbd6c
ile yeni tarifi seçim sırasında yükledim. İlk koşum 185 sn, rc 2.
Yeni kapı selfhost tüketicisi eklediği için yüzey haritası bayattı.
Harita üretildi. Aynı komut 416 sn, rc 0, yedi hedef, atlama yok.
İkinci seçimden sonra yalnız include satırı kalıcı olarak eklendi.

Kök make calistir_kapi_kayit geçti. 310 kapı, gerekçeli 35 dış hedef.
calistir_kapi_yuzey, calistir_kapi_secici ve calistir_dil_tanimi geçti.
Sekiz kapı testi ve 148 derleyici doğrulaması. İki --token çıktısı,
EBNF ikili işleç zinciri, öncelik tablosu ve iki derleyicinin sayısal
öncelikleri eşleşti. İstisna yok. Uyumluluk sözü taslaktır.

## Son tam takım

D · 22.59–23.43 TSİ. d2029dbc üzerinde git fetch origin main ve
git merge origin/main başarılı. 98898afc zaten ata. Temizlikte eşleşen
geçici dizin ve __pycache__ sayısı 0. Görev commit'i 1b4e48dd'den
sonraki 16 yol kapsamda. Makefile yalnız bir include ekliyor.
Görev dosyası değişmedi.

- 23.00.08–23.43.19, tek koşum ~/kemgu-bin/make -j10 --output-sync=target
  test_tumu_olcum. Kilit hemen alındı. rc 2, duvar 43 dk 09 sn.
  build/kapilar.tsv 311 kayıt, 286 başarılı, 6 hata, 19 şemsiye.
- calistir_dil_tanimi 14,743 sn, rc 0. Sekiz kapı testi, 37 kural,
  iki derleyicide 148 doğrulama. İstisna ve atlama yok.
- Günlükte büyük harfle ATLANDI 18 satır. 5 düşük RAM testi, 12 artımlı
  derleme sayacı, 1 Lean açıklaması. Ayrıca bir unittest skipped=1.
  Küçük harfli eşleşmeler dahil atlama ifadesi 46 satırda geçti.
  Disk denetimi sekiz yeni geçici dizin bildirdi. Hata günlükleri
  build altında korundu.

| Hedef | İlk koşumda görülen hata |
|---|---|
| calistir_bm_x86_disk | C turu tuş k tüketimi için 8 sn doldu. KEMGU turu rc 0. |
| calistir_bm_x86_ps2_irq_c | UEFI cat /kaydir.txt görüntüsü 5 sn. |
| calistir_bm_x86_ps2_irq_self | UEFI cat /merhaba.txt görüntüsü 5 sn. |
| calistir_kem_os_arm_ag | ARM IR panik28 süreci 5 sn. |
| calistir_bm_x86_cok_surec_cocuk_bolum_self_1 | S5 kapanışında 5 sn doldu. |
| calistir_bm_x86_surec | USB konuk zaman aşımı. |

Bunlar ilk koşumun sonucudur. Kaynak, test veya eşik değiştirilmedi.

D seçici doğrulaması make test_secili TABAN=d2029dbc rc 0, 427 sn,
iki BELGE15 turu, atlama yok. MOD-003 → MOD-013 ve T041 satırı 4 → 3
değişiklikleri ayrı ayrı reddedildi. Geri yüklemede kök dil ve kayıt
kapıları geçti. Altı hatalı hedefin -j2 ile ayrı tekrarı 23.43.38'de
başladı. Taslak PR kullanıcı talimatıyla ek havuzun ardından açılır.

## Ek havuz · Terimler ve editör

23.55–00.04. Sözlük, tüm kuralların dizini ve sekiz ders için bağlantı
önerileri dil dizininde. Kitap dosyaları ve Tree-sitter grameri değişmedi.
Kaynak düzeyindeki karşılaştırma 22 farkı listeliyor. İkili işleç
kümeleri ve sırası aynı. Tree-sitter ayrıştırıcısı üretilmedi.

- make test_secili TABAN=68f36357 rc 0, 435 sn, iki BELGE15 turu.
  İlk editör denetimiyle seçici aynı günlük adını kullandığından editör
  denetimi ayrıca ayrı günlüğe alındı. make calistir_editor_gramer
  19 test, rc 0. Bu testlerin sözcük karşılaştırması 3174 kaynakta
  2187957 öğe, fark yok.
- EBNF çarpmada yüzde yerine artı, dizinde BEL-003 yerine BEL-103,
  editör raporunda eksik yerine var, SOZ-002 yerine SOZ-202 ve
  P082 satır 2 yerine 3 değişikliklerinin her biri rc 1 verdi.
  Dizinin ilk değiştirme denemesi iki eşleşme saptayıp yazmadan durdu.
  Satır başı ile tek eşleşme sağlandı. Değişiklikler geri alındı.
- Son kök dil, kayıt, yüzey ve üretim denetimleri geçti. Raporla make
  veritabanının karşılaştırmasında 310 kök hedefin hiçbiri eksik değil.
  Fazladan kaydedilen hedef calistir_uart_merhaba_bare_metal.

## Teslim kontrolü · 23 Aralık 00.07 TSİ

23.43.38–00.07.25 arasında yalnız hatalı altı hedef make -j2
--output-sync=target -k ile yeniden çalıştı. Beşi geçti. ARM ağı,
iki PS/2 ve iki süreç hedefi yeşil. Disk C turunda bu defa
guckes_kahin.py:118 beklemesi 15 sn içinde tamamlanmadı. KEMGU turu
rc 0. Komut rc 2, düşük RAM nedeniyle 5 üst bellek atlaması.
İlk koşumun tuş beklemesi ile bu zaman aşımının kök nedeni doğrulanmadı.
Tam takım ikinci kez çalıştırılmadı.

Son fetch sonrasında origin/main hâlâ 98898afc. 1b4e48dd görev
commit'inden itibaren 19 yolun tamamı KAPSAM içinde, git diff --check
temiz. Görev dosyasına dokunulmadı. origin/main ile doğrudan fark
1204 yol. Bunların 1187'si görev geldiğinde zaten farklıydı.
Makefile ve üretilen yüzey haritası iki kümede de var.
