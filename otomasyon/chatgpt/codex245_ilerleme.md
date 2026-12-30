# Dalga 245 · Yerel ilerleme

Taban 3043b446a, görev 77a957a26. Kullanıcının son talimatıyla derleyici kaynakları sabit.
Deneyler ayrı dizinde, 8 GiB sınırla. Tam takım, geniş takım ve dayanıklılık takımı çalıştırılmıyor.

1. Evreler. Dört girdide sayaçlı ve asıl derleyicinin IR, tanı ve çıkışları eşleşti.
   Linux donanım sayacı kapalı (perf_event_paranoid=4). Dinamik LLVM komutlarını saydım.
2. Dört biçimde 16 katlama örneği, dört ana girdide en pahalı 15 işlev.
   İlk ölçümde son girilen işlev çağıran sanılıyordu. Doğrudan çağrı yerini
   işaretleyip tekrarladım. Birleştirmelerin 455 515'i tam64_str içinden geldi.
   Sabit zinciri ve çıplak işlev listesi için karesel alt yollar bulundu.
3. İlk deney kopyası. Dört girdide aynı IR ve çıkış. Derleyicide ayrıştırma
   196 223 → 23 277 büyütme, üretim 854 608 → 208 443 birleştirme.
   1000 satırda üretimin bölge istekleri bayt olarak arttı. İkinci turda incelenecek.
4. Üç yapısal sorunun deney tablosu. Sabit zinciri (256 terim)
   45 423 213 → 9 409 922 dinamik LLVM komutu. Dört ana çıktı aynı.
   İlk test_secili belge15 dahil geçtiği noktadan sonra erken eklenmiş
   iki harita satırında durdu. Dosyaların commit'inden sonra yeniden sınanacak.
5. Eşlik. Konak ve arm64 başına 3457 aynı IR, 2293 aynı ret.
   x86_64-none için 3443 aynı IR, 2307 aynı ret. 17 250 çift,
   166 saniye, atlama ve fark yok. Aday sabit noktası 372 213 satır,
   754 tanı örneği. Tohumun ürettiği IR kopyası dışında derleyici değişmedi.
6. Kapı. 11 saniyede dört girdi, iki büyüme tanığı, 20 tavan ve üç tek
   taraflı eşlik bozması. Blok komutlarını ikiyle çarpan derlenebilir ölçüm
   kopyası çıkış 1 verdi. Ek deney 17,81 saniye, beş geri dönüş yakalandı.
7. Ek havuz. İkinci ve üçüncü turda dizi okumaları, ad özeti ve kaynak
   baytı okuma tekrar ölçüldü. Fazladan iki dal elendi. Son ölçümde
   adayın en kısa süreleri derleyicide %4,61, masaüstünde %4,85,
   1000 satırda %6,36 azaldı. 20 satırda %1,80 fark eşik altında,
   RSS 444 KiB arttı. Bekleme yoklamasıyla alınan ilk seri kullanılmadı.

## Kapanış

30 Aralık 2026, yaklaşık 17.42–18.08 TSİ. [Ölçümler ve yeniden üretim](../../docs/drivers/codex245_bulgular.md).
Paralel koşum eki uyarınca bölüm ölçümleri ve aşağıdaki kapılarla çalıştım.
Her bölümde seçili takımı tekrarlamadım. Tam, geniş ve dayanıklılık
takımlarını çalıştırmadım. Yerel komutlar en fazla iki make işi ve bir
QEMU kullandı. Çalışma kayıtları bu makinede `build/d245.Lki3aj/` altında.

- `make -j1 test_secili TABAN=3043b446a` iki kez çalıştı. İlkinde harita
  dosyaları henüz tamamlanmamıştı. İkincide harita kaydı geçti. Sekiz
  hedeften yedisi geçti. `calistir_surucu_konak` altında `calistir_std113`
  dört T010 ile durdu (rc 2). Tabanın kaynaklarıyla iki ikilide doğrulandı.
  [C245-003](../../docs/drivers/codex245_yamalar/C245-003.md) önerisi
  geçici girdide 10 018 örneği geçirdi. Asıl test değiştirilmedi.
- `calistir_codegen_bootstrap`, `calistir_altin_cikti`, `calistir_altin_sonuc`,
  `calistir_derleme_olcum`, `calistir_perf_bellek` geçti. Altın çıktıda
  4632 satır ve sıfır fark, sonuçta 4089 satır ve 12 bozma. Bellekte
  iki ölçüm. `calistir_chatgpt_kopru` kart ve 323 testi geçti.
- `make -j2 -f Makefile -f tests/drivers/Makefile.drivers <hedef>` ile
  aşağıdaki hedeflerin her biri ayrı çalıştırıldı. İlk belge denetiminde
  envantere kapsam dışı belge türleri yazılmıştı. Araç yalnız kök ve
  `belgeler/` altındaki Markdown dosyalarını sayıyor. Dalga 245'in bu
  türde yeni belgesi yok. Envanter önceki dalgalar gibi yalnız başlık
  içeriyor. Kapı sayısı 473 → 474 değiştiği için yüzey haritası yalnız
  kendi aracıyla yenilendi.

| Hedef | Çıkış | Süre (s, tam saniye) |
|---|---:|---:|
| `calistir_derhiz245` | 0 | 11 |
| `calistir_kapi_kayit` | 0 | 2 |
| `calistir_kapi178` | 0 | 3 |
| `calistir_kapi_kapsam` | 0 | 1 |
| `calistir_tarif_tasinabilir` | 0 | 0 |
| `calistir_sabotaj158` | 0 | 2 |
| `calistir_belge_baglari` | 0 | 1 |
| `calistir_kusur235` | 0 | 2 |
| `calistir_olcum112` | 0 | 9 |
| `calistir_uretilenler` | 0 | 4 |
| `lint` | 0 | 6 |

`calistir_kapi_kayit` 1241 canlı satır ve 1052 farklı kapı doğruladı.
`calistir_uretilenler` 65 dosyayı güncel buldu. `lint` uyarısız.
`calistir_sabotaj158` 1103 kayıt, 374 çözülemeyen kayıt ve sıfır hata
bildirdi. Geniş koşum kaydı bulunmadığından yerleşim doğrulanmadı uyarısı
verdi. Kapanış hedeflerinde atlama görülmedi. İki performans bulgusu ve bir
test uyumsuzluğu kaydedildi. Push, PR, birleştirme ve dal değişikliği yok.
