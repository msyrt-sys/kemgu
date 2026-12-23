# Dalga 82 · C emekliliği

23.12.2026, Linux aarch64, başlangıç 16.43 TSİ. Taban f676834b, görev e58d0a5a.
Tüm make çağrılarında KEMGU_TEK=1. build/kemgu ile build/codegen SHA-256
06805e96… eşit, build/kemgu_c e921adb1… ayrı.

## A · Envanter

`python3 tools/altin/envanter.py --iz build/iz82.json` (yenilemek için `--yaz`).
Make tariflerinden 23 bağlı dosya. Geçici test kopyalarındaki onayları çalıştırdım.
12 ölçüm ve 5 dayanıklılık döngüsünü çağrı yerinden saydım. 973 satır, ayrıca 19
bağımsız dosya. 471 denetim ve 21 LSP karşılığı ölçüldü (LSP 58/58).
265 denetim, 5 LSP oturumu ve 22 IR aktarım adayı, 189 iç yapı. Gömülü bir girdinin
tip denetiminden geçmesi tek başına sözcük, AST ya da bölge kanıtı sayılmadı.

Beş LSP oturumunu aynı adlı ancak farklı girdili örneklere eşlemedim.
C testinin gerçek JSON-RPC isteklerini yakaladım. Her beşinde de iki
derleyicinin bütün yanıtları ve çıkışları aynı. Envanter kopyasından bir
başlık silindi, ayrıca bir davranış değiştirildi (birer eşleşme). İkisi
de rc 1, temiz yeniden üretim rc 0.

16.51 TSİ. `make test_secili TABAN=f676834b` rc 0, 5 hedef, kayıt 314,
BELGE15 iki kez 6 kaynak / 178 komut, 115 konu. ATLANDI yok.

## B · C mirası

`make calistir_c_mirasi` iki derleyicide 292/292. 104 sözcük,
100 AST, 5 AST ve tanı, 56 yalnız tanı, 5 LSP, 22 yapı beklentisi.
Açık listedeki 7 tanı ayrışması ayrı sütunda, iki sonuç da denetleniyor.

117 satır önceki gömülü kaynağı kullanıyor. Miras dizininde 176 .kem
(beş LSP belgesi ve matematik modülü dahil). `MIRAS_C=` ile 292/292.
`python3 tests/altin/miras_test.py --derleyici build/codegen` sözcük,
AST, bölge, tanı sütunu ve kayıtlı farkta birer değiştirme, beşi de yakalandı.

Kök include seçiciyi test_tumu'ya geçirdiğinden önce
`BUILD=build C_DERLEYICI=build/kemgu_c MAKEFILES=tests/drivers/mk/82-altin.mk make KEMGU_TEK=1 test_secili TABAN=b2e124a0`.
İlk koşum rc 2, yüzey haritası varsayılan kipte üretilmişti (187).
KEMGU_TEK=1 ile yeniden üretildi (221). İkinci koşum rc 0, 8 hedef,
köprü 319/319, BELGE15 iki kez, ATLANDI 0. 17.12 TSİ.
Include sonrası kök kayıt 315, yüzey ve miras rc 0.

## C · Altın sonuç

`python3 tools/altin/sonuc.py --derleyici build/codegen --c build/kemgu_c --yenile`
2.556 satır, 99,61 sn. Onaysız rc 1, dosya oluşmadı. Fark denetimi
2.556 ayrı (dosya, kip) anahtarı saydı. Ayrı nesne ölçümüyle cg_sabitsure
için 10/10 lfence doğrulandı. Yenilemede son bayrak `--onay`.

- Tanı 1.346, ret 60, modül 80. Ayrışan 24 kaynak için yalnız kaynak
  karmaları ayrı listede. Tanıların aday tarafı acik.tsv ve miras
  tablosuyla ayrıca doğrulanıyor.
- 410 çalışma girdisinde 400 normal çıkış, 8 bağlanamayan MMIO,
  2 eşlenmemiş MMIO. 21 satırda stdout dolu. Dört x86 asm örneği
  gerçek QEMU TCG, dört ARM ikizi konak. İlk x86 denemesi 85 → 42.
- 285 yapı, 288 bölge, 71 bariyer ve 16 birleşik birim. 885 işlev,
  62 küresel parça kapsamı. C82-001 ofseti iki IR'a ayrı ayrı sabit
  getelementptr ekleyerek clang -O2 ile yeniden ölçüldü (1 ve 4).

`--yenile --onay` 94,00 sn. Normal kapı 37,85 sn.
`python3 tests/altin/sonuc_test.py --derleyici build/codegen` dört
üyelik/kaynak değişimini yakaladı. Aynı ölçümde çıkış 42→41, stdout,
tanı sütunu, volatile, bölge operandı, csdb ve noredzone birer kez
değiştirildi. Farkta tam yedi satır bulundu. Daha sonra modül
önekleri de kontrol edildi. 100 ana programın 59'unda önek var.

`make test_secili TABAN=0fd6a6f2` 17.23–17.34, 8 hedef rc 0,
319 köprü, iki BELGE15, ATLANDI 0. Modül ekiyle ikinci çift ölçüm
94,65 sn, tam 100 modül satırı değişti. Ekten sonraki kök çağrısında
stdlib/temel tüketicisi eksik olduğu için harita kırmızıydı. Yeniden
üretildi. Son `make -j3 calistir_altin_sonuc calistir_c_mirasi calistir_kapi_yuzey calistir_kapi_kayit`
rc 0, altın 35,53 sn, miras iki kez 292, 316 kayıt ve 60 güncel türev.

## D · Geçiş

Kök ağaçta 316 kapı ve dışında 121 komutlu tarif sayıldı. İki liste
make veritabanı ile birebir karşılaştırıldı. build kopyasından yalnız
calistir_altin_sonuc çıkarıldığında rc 1 ve aynı ad, temiz belgede rc 0.

İlk seçici koşum saat 17.43'te kesilmişti. 20.22.59–20.27.54 TSİ
`make KEMGU_TEK=1 test_secili TABAN=06553468` rc 0. İki hedef,
BELGE15 iki turda da 6 kaynak ve 178 komut, ATLANDI yok.
`calistir_kapi_kayit` 316 kapı, 35 gerekçeli dış kayıt. Listeyi ve
tek satırlık eksiltmeyi yeniden denedim, sırasıyla rc 0 ve 1.

## Son tam takım

23.12.2026. `git fetch origin main` ve `git merge origin/main` sırasında
bdfe97aa zaten ataydı. 2a445563 üzerinde kesintiden kalan bir geçici
dizin ve dört Python önbelleği temizlendi. Önceki commit günlüğü
82b-commit.log adıyla korundu. Başlangıçta sıfır geçici dizin.

`~/kemgu-bin/make -k -j10 --output-sync=target KEMGU_TEK=1 test_tumu_olcum`
bir kez çalıştı. Sıra 20.28.16, kilit 21.08.29, bitiş 21.50.06 TSİ.
41 dk 37 sn, rc 2. 317 kayıtta 293 başarılı, 19 şemsiye ve
5 hata var. Kök ağacındaki 316 hedefe ek olarak kernel.elf tarifinin
alt make ile çağırdığı calistir_uart_merhaba_bare_metal de ölçüldü. Başarısız turlardan sekiz geçici dizin kaldı. 18 ATLANDI
satırının beşi düşük RAM koşulu, on ikisi artımlı derleme sayacı, biri
Lean açıklaması. Ayrıca unittest skipped=1.

| Kapı | Tam takımdaki ilk sonuç |
|---|---|
| calistir_c_mirasi | 0,665 sn. İki derleyicide de 292/292. |
| calistir_altin_sonuc | 28,120 sn. 2.556/2.556. İki yeni kapının toplamı 28,785 sn. |
| calistir_kem_os_arm_ag | cg5_gcd için desteklenmeyen select i1, C82-002. |
| calistir_bm_x86_boru | d3 (cg5_gcd) için 42 beklenirken olc.elf 4 ile çıktı. |
| calistir_bm_x86_tcp_secenek | Toplu onayda sıra 37583102, beklenen 37588942. |
| calistir_bm_x86_ntp | Ofset 3594944090 µs. Hedeften sapma 5055910 µs, sınır 5000000. |
| calistir_editor_gramer | Lexer boşluğunda ofset 0. 19 sınamada bir hata. |

Kilit beklenirken ve ölçüm sürerken main değişti. Ölçümden sonra
42258e98 birleştirildi. Yalnız iki üretilen harita çakıştı. İkisi de
KEMGU_TEK=1 ile yeniden üretildi (f8042473). Geçiş listesinin denetimi
yeni üç sürücü şemsiyesini eksik buldu. Eklendikten sonra 319/319 kök
ve 121/121 isteğe bağlı tarif. Kapı kayıt denetimi de 319, dışarıda
35 kök ve 132 sürücü kapısı. Sonraki tekil koşumlar ilk sonucun yerine geçmez.

## Ek 1 · Süre tablosu

[317 süre kaydı](codex82_sureler.tsv) ve [QEMU ölçümü](codex82_gecis.md).
20 çift, 19 seri, 59 paralel ve 4 karma tarif belirlendi.
Tek ve çift turda üçer tekrar, üç hedef, toplam 18/18. Geçici tabloda
yalnız calistir_altin_sonuc 28,120315 → 18,120315 yapıldı. Kaynak
raporla karşılaştırma rc 1, temiz tabloda rc 0.

`make test_secili TABAN=f8042473` (KEMGU_TEK=1) üç hedef, rc 2.
Kayıt ve belge ölçümü geçti. BELGE15 iki turda da aynı eski fsck
komutunda durdu. [Bulgu ve bellek deneyi](codex82_bulgular.md).

## Ek 2 · Altın tablo

Birleşen tabanda iki derleyiciyle `--yenile` 64,03 sn. Onaysız rc 1,
iki dosyanın karması da değişmedi. Farkın tamamını eski tablonun yalnız
biçimini değiştiren dönüşümle karşılaştırdım. Beklenen 738 satır.
Aynı geçici tabloya `--yenile --onay` 60,69 sn. Ayrı açma denetiminde
06553468 içindeki ilk dosyayla 2.556 satır ve bütün baytlar eşit.
Açık kaynaklar değişmedi. 383.926 → 321.274 bayt, 62.652 bayt (%16,32)
tasarruf. 624 tekrar ve 389 boş stdout. Her kipin kendi satırı korundu.

`make KEMGU_TEK=1 test_secili TABAN=5f260cc9` iki hedef rc 0.
calistir_altin_denetim ve calistir_altin_sonuc (19,72 sn).
`python3 -B tests/altin/sonuc_test.py --derleyici build/codegen`
5 üyelik/kaynak ve 8 sonuç değişimini yakaladı. Yeni iki örnek ilk
karmayı eşittir işaretiyle değiştirme ve boş çıktıyı ölçülmemiş gösterme.
Her biri ayrı bir satıra bir kez uygulandı.

## Birleşim sonrası doğrulama ve teslim

Ana dal 42258e98. Yeni build/kemgu ve build/codegen aynı (0e63e988…),
build/kemgu_c farklı (d56c8c57…). İki --llvm çıktısında da artık
select yok. C82-002 örneğinde srem tutuluyor. Aynı eşikler kullanıldı.

- 21.52.29–22.14.34 TSİ. `make -k -j3 KEMGU_TEK=1` ile tam takımın
  kırmızı beş hedefi, iki yeni kapı, kapı seçici ve yüzey denetimi.
  calistir_bm_x86_boru iki turda da 12+41+23 program ve son derleme
  aşamasını geçti. calistir_bm_x86_tcp_secenek, calistir_bm_x86_ntp
  ve calistir_editor_gramer (19 sınama) geçti. İki yeni kapı da geçti.
  Tek hata calistir_kem_os_arm_ag. Önceki select hatası kayboldu,
  bu kez codegen turunda panik37-llvm 18 saniyede zaman aşımına uğradı.
- 22.06.46–22.14.20 TSİ. `make -j1 KEMGU_TEK=1 calistir_kem_os_arm_ag`
  rc 0. DALGA52 ve DALGA53 iki turda geçti. DALGA56 iki kez 121 örnek.
  Beş düşük RAM koşulu atlandı. İlk takımın beş başarısız hedefi böylece
  ayrı koşumlarda geçti. Birleşim sonrası BELGE15 hatası açık.
- `python3 -B tools/altin/envanter.py` yeniden aynı 973+19 satırı verdi,
  LSP 58/58. Beş miras mutasyonu yakalandı. MIRAS_C= ile 292/292.
  Kök kayıt ve iki geçiş listesi tekrar doğrulandı.

22.15 TSİ. `git diff --check origin/main` temiz. Ana dal ile ham fark
209 yol. Görev tabanı f676834b ile ana dalın birleşimine göre 202 yol
kapsamda, Makefile yalnız 82-altin.mk include satırını ekliyor. Ham
farkta ayrıca yedi önceki H1 yolu ve önceki Makefile değişiklikleri
var. Bunlar dalga öncesi dal geçmişinden geliyor. #523 henüz taslak.
Derleyici, eski testler veya dal geçmişi elle değiştirilmedi. Windows
süresi ölçülmedi. Tam takım ikinci kez çalıştırılmadı.
