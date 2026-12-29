# Dalga 155 · 1.0 kabul kayıtlarının denetimi

29 Aralık 2026, taban 766ed454. Karşılaştırma kaynağı bu commit'teki
[hedef belgesi](../../belgeler/KEMGU_1.0_Hedefi.md). GNU make'in soru
kipinde okunan kök ve sürücü tariflerinde önkoşulları ve alt make çağrılarını
`tools/kapi/kayit_denetimi.py` ile izledim. Bir kapının takımda bulunması
bu makinede çalıştığını göstermez.

## Eski tablodaki sayılar

| Konu | Depodaki karşılık ve fark |
|---|---|
| Takım | Dalga 1–74 döneminin 269 sayısı tarihî. Tabanda 301 doğrudan kapı, alt yapım ve önkoşullarla erişilen 386 ayrı kapı adı var. Bunlar süre veya başarı ölçümü değildir. |
| H0 | 20 Aralık'taki 29.950 satır, O0/O2 ve LTO, 2,7/1,5 ile 9,6/5,0 sn, 104/244 MB, yaklaşık yarı süre, 742 arama ve 40 dal eski C karşılaştırmasının teşhisi. Güncel bir tekrar kaydı yok. 0,79–1,19 koşucu aralığı derleme.py yorumunda da tarihî. 29 Aralık tablosundaki 0,62/0,79 süre, 1,06/1,09 bellek ve 3,8 ölçek için imaja bağlı günlük yok. |
| H0 ve H1 | `test/olcum/derleme.py` yeni/tohum süresini 1,15 ile, paylaşılan --check yolunu 1,4 ile sınırlar. Sabit işlemci tabanı varsa kontrol oranı 1,075 ve iş birimi sınırı 1,15. Bunlar C için kabul edilen 1,0/1,25 veya C-son 2,0 oranını ölçmez. 5.000/10.000/20.000 girdileri ve iki kip için 20.000/5.000 tavanı 4,5 korunuyor. `esikler.json` kabukta 117.000, denetimde 105.200 KiB uygular. 160 MB mutlak sınırından daha sıkı. C'ye göre 1,25 bellek oranı çıkmaz. |
| H1 | 23 Aralık'taki 0,63/0,81 süre ve 1,04/0,74 bellek oranları eski. `test/altin/bozma.jsonl.xz` açılınca 17.982 satır var. Windows varsayılan adımı 30, diğerlerinde 1. G79 için önceki metinde hem 42 açık hem kapandı yazıyordu. bc7d2985 ilk düşüşü 42 → 3 kaydetmiş. Güncel ölçütten tam taramada gerekçesiz sapma olup olmadığı okunmalı. `c-kahin-son` yerelde var. |
| H2 | Dil tanımı 40 kural, 106 yerine 117 doğrulama. Ayrıca 137 çift ve 278 tam hüküm. Sözcük dizini ve gramerde 46 kayıt var. Onaylı eşik 41. Gramer kapısı en az 40 ve tam kapsama bakar, yeşil olsa da 41 eşitliğini kanıtlamaz. |
| H3 | `test/garanti/beklenen.tsv` başlıksız sayılınca 185/147/14 yerine 197 ihlal, 147 modül, 16 geçerli, toplam 346 yerine 360. Açık satır 1 yerine 0. G109 D-1110 ile kapalı. `garanti.sargili(garanti.programlar(), True)` 11 bağlam ve ikili birleşimlerde 23.837 yerine 25.531 örnek üretiyor. Bu sayım bir çalıştırma sonucu veya bütün projede sıfır sessiz yanlış kanıtı değildir. |
| H4–H5 | Hız metni D-780 ve D-1047'yi anıyor. Eski sıfır büyüme kaydı ve kabuk işareti, 24 saatlik hizmette iki yığının eğilimini ölçmez. RAM diski dalga 73'ten geliyor. Disk tahsisi karara bağlı. |
| H6 | [Dalga 120](codex120_ilerleme.md) altı uygulamayı, 21 bölgeyi ve 10 dakikada 54 tam turu (1.134 bölge) doğruluyor. Dalga 42/45/58 önceki kâhinler. 8 saatlik fiziksel oturum için kayıt yok. |
| H7 | [Pi deneyi](codex120_bulgular.md) 24 DC/DSB çifti ve 32 turu doğruluyor. İki sanal imaj da kayıpsız. Pi 4 aday kart, bir fiziksel kartta kırmızı ve yeşil çifti açık. |
| H8 | 1.0 sürüm numarası hedef. Kurulum ve kitap denetimleri yayın onayı vermez. H5 için 3–4, H6 için 3–5, H7 için 1–2, H8 için 1 ve toplam 10–15 dalga eski planlama tahminleri. D, E, G ve dalga numaraları kaynak kimlikleri. |

## Kapı adları ve takım üyeliği

Aşağıdaki güncel kısa adların hepsi `calistir_` önekiyle var ve tabanın
kısa takımından erişiliyor.

- H0–H1 için derleme_olcum, codegen_bootstrap, tohum_prova, rt_kahin,
  cli_kahin, lsp_kahin, altin_sonuc, altin_cikti, c_mirasi, bozma_taramasi.
- H2–H4 için dil_tanimi, anahtar_kelime_kapisi, garanti, uretken,
  e4k_bellek, bm_x86_kabuk_tahliye, arm_kabuk_tahliye, bellek_bitti.
- H5–H7 için pxe107, masa_eslik117, masa_kabul120, pi_kuyruk,
  smp_queue_test_arm. Bunların hiçbiri fiziksel sonucu tek başına vermez.
- H8 için kurulum, kurulum_qemu, kitap, kilavuz, belge_baglari ve belge_kapisi.

Eski codegen_diff, checker_diff, bolge_operand, yapi_diff, ct_bariyer ve
baremetal_diff tarifleri yok. Yerlerini altın tablolar ve kâhinler aldı.
check_korpus ve parse_korpus dizindir. smp_queue_arm adıyla kapı yok.
G6'nın harici kabuk betiği make takımının dışında. Depodaki çözümleyiciler
ve QEMU provaları her main birleşmesinin fiziksel kaydını sağlamıyor.
[Eski donanım izleri](../../tools/kabul/fiziksel.tsv) için tarih ve commit
belgeye aittir. Denenen imajı kesin olarak tanımlamadıkları için kabul
sayılmazlar.

## Sürüm notlarında kullanılan açık sınırlar

- G186. `stdlib/temel/matematik.kem` içinde Fibonacci 2'den küçük girdiyi,
  faktöriyel 1'den küçük girdide 1'i döndürüyor. Bu dalgada geçici bir
  programı `build/kemgu --llvm` ile derleyip Clang ve `build/kdl_runtime.o`
  ile bağladım. −3 girdisinde iki satır sırasıyla −3 ve 1, çıkış 0.
  `calistir_kabul155` iki erken dönüşü ayrıca denetliyor.
  `calistir_bellek_bitti` üst sınırdaki taşmayı ölçüyor.
- G159. Aynı T yükünü birçok seçenekte tutan iç içe çeşitlerde değer
  boyutu ve ara kod birlikte büyüyor. 27 Aralık kaydındaki sekiz düzeyli
  örnekte değer 349.524 bayt. `tools/derleme/uretken_karma.py` tip
  genişliğini 40 ile sınırlıyor. Bu deneyden bir kullanıcı programı için
  güvenli azami derinlik çıkmaz.
- G245. [Dalga 111 ölçümü](codex111_bulgular.md) belirli 1.000 işi
  sınadı. Bugün `tests/qemu/surec_elf.py` içindeki tahliyeli program
  listesi genişlemiş olsa da masaüstü, düzenleyici, nc ve ssh için
  bütün oturum biçimlerinin bellek eğilimi ölçülmüş değil.
- G109'un D-1110, G242'nin D-1202 ve G243'ün D-1203 kapanışları var.
  G287'nin C110-001 örneği [yeniden denenmiş](codex120_bulgular.md).
  Bu satırları güncel kusur olarak aktarmadım. Yeni bir derleyici kusuru
  saptamadım.
