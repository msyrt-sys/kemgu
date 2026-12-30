# Dalga 245 · Derleyici maliyeti
Deney ikilisi derleyicinin kendisini %4,6, masaüstünü %4,8 daha kısa sürede derledi.
Derleyicinin kendisinde tepe RSS %10,2 düştü. 20 satırda 444 KiB arttı.
Sabit ifadeler ve çıplak işlev listesi için iki karesel yol bulundu.
Depodaki derleyici değişmedi. Ölçülen kazançlar deney kopyasına ait.

## Önce ve sonra

Taban `3043b446a`, görev `77a957a26`. Kullanıcının kaynak sınırı nedeniyle
`src/` ve `selfhost/` değişmedi. [Deney betiği](../../tests/derhiz245/deney.py)
eski tohumun ürettiği `build/codegen.ll` dosyasını okuyup başka bir dizinde
aday üretiyor. Ürünün yapımına veya tohuma yazmıyor.

Linux aarch64, clang 18, `-O2 -flto`, CPU 12, aynı çalışma zamanı nesnesi.
Altı AB/BA çiftinin en kısa duvar süresi ve ayrı altı çalıştırmanın en büyük
`/usr/bin/time %M` değeri. Süre süreç başlatmayı içeriyor. İlk ölçümde
Python zaman aşımı yoklaması 50 ms'ye varan basamaklar oluşturdu. O seriyi
attım ve zaman aşımı yoklamadan yeniden ölçtüm. %3 altını kazanç saymadım.

| Girdi | Önce ms | Sonra ms | Süre azalması | Önce KiB | Sonra KiB |
|---|---:|---:|---:|---:|---:|
| Derleyici | 811,490 | 774,058 | %4,61 | 98 612 | 88 528 |
| Masaüstü | 458,137 | 435,920 | %4,85 | 64 244 | 64 156 |
| 1000 satır | 10,080 | 9,439 | %6,36 | 7 456 | 7 452 |
| 20 satır | 1,246 | 1,223 | eşik altında | 4 192 | 4 636 |

## 1. Evre dökümü

Donanım sayacı kapalıydı (`perf_event_paranoid=4`). [Ölçüm](../../tests/derhiz245/olc.py)
her LLVM temel bloğunun çalıştırılma sayısını, sayaç eklenmeden önceki komut
sayısıyla çarpar. Çağrı komutu çağıranda, gövde çağrılanda sayılır. Ölçüm
tohum IR'ını kapsar. LTO sonrasındaki makine komutları, C çalışma zamanının
içi ve libc bu toplamın dışındadır. Süre ve RSS için ayrı, sayaçsız ikililer
kullanıldı. Sayaçlı ikilinin tam IR ve tanısı da asıl ikiliyle karşılaştırıldı.

Bellek sütunları `kdl_bolge_ayir_dene` girişinde istenen bayt toplamıdır.
Hizalama, yerinde uzatma ve serbest bırakma bu göstergeye dahil değildir.
Aynı alanın yeniden kullanımı yeni istek oluşturabilir. RSS süreç genelinde
ölçülür. İç içe evrelerde yalnız en içteki evre sayılır. Tip kapısı ve
birleşik üretimde yapılan sözcükleme ve ayrıştırma ilgili satırlarda toplanır.
Diğer satırı komut satırını, dış denetim döngüsünü ve evreler arası taşımayı içerir.

Derleyici `--llvm --tahliye` ile ölçüldü. Masaüstü tek başına T002 verir.
Bu yüzden [ELF tarifinin](../../tests/qemu/surec_elf.py) x86_64 ortak
kaynakları, tutamaç, dosya parçası ve masaüstü ekini asıl kaynaktan önce
birleştirdim. Hedef `x86_64-none`. İki sentetik program aynı tamsayı
ifadesini sırasıyla 16 ve 996 satırda yineler. Dosya yolu ve bölge
yerleşimine göre küçük sayaç farkları görülebilir.

| Girdi | Evre | Önce komut | Sonra komut | Önce bayt | Sonra bayt |
|---|---|---:|---:|---:|---:|
| Derleyici | Okuma | 166 | 166 | 2 820 852 | 2 820 852 |
| Derleyici | Sözcükler | 2 015 396 403 | 1 571 062 180 | 42 182 714 | 42 182 714 |
| Derleyici | Ayrıştırma | 926 993 734 | 929 564 950 | 42 007 117 | 41 990 653 |
| Derleyici | Tip kapısı | 4 627 247 581 | 4 458 214 943 | 31 893 427 | 32 237 158 |
| Derleyici | Modüller | 14 510 | 13 720 | 28 464 | 28 464 |
| Derleyici | Üretim | 3 750 114 246 | 3 498 962 961 | 42 010 576 | 40 001 426 |
| Derleyici | Diğer | 1 351 | 1 351 | 2 005 | 2 005 |
| Masaüstü | Okuma | 6 640 | 6 640 | 1 251 156 | 1 251 156 |
| Masaüstü | Sözcükler | 988 936 931 | 778 260 713 | 24 532 672 | 24 532 672 |
| Masaüstü | Ayrıştırma | 502 688 926 | 501 563 002 | 23 015 849 | 22 957 903 |
| Masaüstü | Tip kapısı | 2 720 690 190 | 2 557 815 810 | 50 645 981 | 49 635 137 |
| Masaüstü | Modüller | 2 435 197 | 1 774 040 | 4 821 591 | 4 818 198 |
| Masaüstü | Üretim | 1 838 929 292 | 1 530 106 138 | 21 956 918 | 19 607 165 |
| Masaüstü | Diğer | 2 459 | 2 459 | 1 169 699 | 1 169 699 |
| 20 satır | Okuma | 83 | 83 | 538 | 538 |
| 20 satır | Sözcükler | 577 876 | 444 264 | 23 030 | 23 030 |
| 20 satır | Ayrıştırma | 474 600 | 461 390 | 14 398 | 14 554 |
| 20 satır | Tip kapısı | 918 421 | 929 207 | 73 355 | 73 479 |
| 20 satır | Modüller | 7 663 | 6 001 | 25 011 | 24 982 |
| 20 satır | Üretim | 1 260 888 | 1 207 983 | 29 382 | 29 064 |
| 20 satır | Diğer | 1 155 | 1 155 | 128 | 128 |
| 1000 satır | Okuma | 83 | 83 | 30 834 | 30 834 |
| 1000 satır | Sözcükler | 32 803 412 | 25 128 000 | 1 182 118 | 1 182 118 |
| 1000 satır | Ayrıştırma | 28 946 514 | 27 909 796 | 2 003 118 | 2 001 986 |
| 1000 satır | Tip kapısı | 46 884 261 | 47 654 547 | 75 403 | 82 299 |
| 1000 satır | Modüller | 7 779 | 6 117 | 25 011 | 24 982 |
| 1000 satır | Üretim | 58 235 782 | 54 660 103 | 125 550 | 69 244 |
| 1000 satır | Diğer | 1 163 | 1 163 | 128 | 128 |

## 2. En pahalı 15 işlev ve büyüme

[Ölçek deneyi](../../tests/derhiz245/olcek.py) dört girdide her işlevin
kendi komutlarını toplar. Aynı yardımcı birden çok evrede çağrılabilir.

| Sıra | İşlev | Dinamik LLVM komutu |
|---:|---|---:|
| 1 | `kdl.al.i32` | 2 133 204 765 |
| 2 | `fh_ozet` | 919 740 226 |
| 3 | `kb` | 821 702 927 |
| 4 | `kdl.esit` | 820 833 462 |
| 5 | `kontrol_dugum_ic` | 568 626 366 |
| 6 | `lex_et` | 503 887 911 |
| 7 | `kdl.al.ptr` | 493 733 317 |
| 8 | `kdl.boy` | 443 865 470 |
| 9 | `kdl.bayt_g` | 437 369 951 |
| 10 | `kdl.al.i8` | 423 689 232 |
| 11 | `kdl.ekle.i32` | 354 076 613 |
| 12 | `yaz_str` | 348 439 176 |
| 13 | `etkin_bag_bul` | 346 406 630 |
| 14 | `ifade_uret_ic` | 303 740 950 |
| 15 | `kh_ara` | 279 472 611 |

Üç ardışık katlamada da kendi komutları 3,5–4,5 kat artan işlevleri aradım.
64–512 yerel değişkende ve normal işlevde bu aralığa giren yol çıkmadı.
32–256 terimli toplamda `lit_agaci_mi`, `tam_lit_agaci_mi` ve
`aritmetik_mi` bu ölçütü sağladı. 64–512 çıplak işlevde `ciplak_mi`
aynı biçimde büyüdü. Bunlar deneysel büyüme gözlemleri.

## 3. Metin ve diziler

`tam64_str` ve `reg_str` için salt okunur ondalık yazımlar, daha büyük veya
negatif sayılarda mevcut dönüştürme yolu kullanıldı. Modül adı üç parçadan
tek tahsiste kuruluyor. Beş ayrıştırıcıda çocuk listesinin başlığı ve ilk
dört öğesi aynı bölgede tek seferde ayrılıyor. Beşinci öğe normal büyütme
yoluna gidiyor. Büyüme sayacı ilk ayırma dahil `kdl_dizi_buyut` girişlerini,
birleştirme sayacı ikili, üçlü ve dörtlü metin yardımcılarını sayar.

| Girdi | Bölge isteği önce → sonra | Büyüme önce → sonra | Birleştirme önce → sonra |
|---|---:|---:|---:|
| Derleyici | 3 974 597 → 3 116 050 | 522 903 → 349 957 | 1 040 442 → 345 214 |
| Masaüstü | 2 398 194 → 1 872 357 | 283 633 → 212 869 | 780 001 → 318 718 |
| 20 satır | 3 370 → 3 130 | 276 → 270 | 275 → 7 |
| 1000 satır | 44 395 → 19 806 | 302 → 296 | 26 583 → 7 |

İlk 256 yazımlı tabloda 1000 satırın üretim istekleri 125 550 bayttan
171 486 bayta çıktı. 4096 yazımla 69 244 bayta indi. Son adayda 20 satırın
RSS artışı sürüyor. Yalnızca bu gözlemden hangi ayırmanın RSS farkına
neden olduğu çıkarılamaz.

## 4. Ağaçlar

[C245-001](codex245_yamalar/C245-001.md) için bir ağacın aynı düğümündeki
üç yapısal sorunun her biri ilk ziyaretinde hesaplanıyor. 256 terimde
yalnız bu değişiklik ve ilk metin/dizi deneyiyle toplam 45 423 213 → 9 409 922
komut ölçüldü. Ek tablonun maliyeti var. 1000 satırın tip evresinde istenen
baytlar 75 403 → 82 299 oldu. [C245-002](codex245_yamalar/C245-002.md)
için artan düğüm numaralarını ikili aradım. Tip ya da kapsam önbelleği
eklenmedi. Tek iş parçacıklı deneyde tablo yalnız etkin ağaç için geçerli.
Ürün aktarımında bu durumun ağaçla birlikte yaşaması ve yapısal yazımların
eksiksiz izlenmesi gerekir.

## Ek havuz

İlk üç işlevde `kdl.al.i32` yükünü en çok yineleyen yollardan biri
çıplak işlev aramasıydı. İkinci turda sıralı arama, `kb` için tek
işaretsiz aralık sınaması ve `fh_ozet` için döngüde ara değişkenlerin
doğrudan taşınması denendi. Üçüncü turda son kayda önceden bakma,
negatif indis için ayrı dal ve uzunluğu bir kez ölçülmüş metni aynı sınır
içinde okuma denendi.

| Ölçülen yol | Başlangıç | İkinci tur | Üçüncü tur |
|---|---:|---:|---:|
| Masaüstü, `kdl.al.i32` | 679 695 615 | 625 696 995 | 625 602 780 |
| 512 çıplak işlev, `ciplak_mi` | 13 874 129 | 291 153 | 303 338 |
| Derleyici, `kb` | 550 822 925 | 106 488 702 | 141 984 936 |
| Derleyici, `fh_ozet` kendi gövdesi | 492 484 891 | 251 430 178 | 265 321 727 |

Üçüncü turda ilk iki ek dalı çıkardım. Metin döngüsünün kendi gövdesi
büyüdü, fakat bayt başına yardımcı çağrısı kalktı. Derleyicinin tip
evresi 4 530 804 091 → 4 458 205 495, üretimi 3 587 553 465 → 3 499 278 969
komuta indi. Bu evrelerin her birindeki fark %3'ün altında. Son karar
için aşağıdaki tek değişkenli karşılaştırmayı kullandım.

Diğer bütün işlevler son adayda sabitken yalnız `fh_ozet` gövdesini
üç sürüm arasında değiştirdim. `fh_ozet`, `kdl.bayt_g` ve `kdl.uzunluk_g`
toplamı derleyicide 792 202 886 → 551 148 173 → 390 445 031, masaüstünde
662 215 336 → 456 188 713 → 318 837 652 oldu. Yardımcıların diğer çağrıları
üçünde de toplamın içinde. Son gövdeyi bu nedenle tuttum. Bütün programın
süresindeki değişimi tek başına bu işleve bağlamıyorum.

## 5. Eşlik

[Karşılaştırma](../../tests/derhiz245/eslik.py) `git ls-files -z -- '*.kem'`
ile bulunan 5750 yolu aynı sırada her ikiliye verdi. Üçü de `--llvm`
çağrısı. Her çiftin çıkış kodu, stdout ve stderr baytları eşleşti. 17 250
çiftin hiçbirinde atlama yok. Reddedilenlerin bazıları tek başına
derlenemeyen modül veya çalışma zamanı parçalarıdır.

| Hedef | Aynı IR | Aynı ret | Fark |
|---|---:|---:|---:|
| Konak, aarch64 Linux | 3457 | 2293 | 0 |
| arm64 | 3457 | 2293 | 0 |
| x86_64-none | 3443 | 2307 | 0 |

Depo ve aday ikililerinin ayrı sabit nokta koşumlarında 372 213 IR satırı
ve 754 tanı örneği (624 hatalı) eşleşti. İkinci kuşak değişmemiş kaynaktan
kuruluyor. Deney dönüşümlerinin sonraki kuşakta kendiliğinden korunacağına
dair bir sonuç çıkarılamaz.

## 6. Kapı ve yeniden üretim

Kök yapım dosyası değişmedi. [Alt hedef](../../tests/drivers/mk/245-derhiz.mk)
konak şemsiyesine bağlı. [Kapı](../../tests/derhiz245/kapi.py) dört girdide
beş toplamı tabanın %115'iyle sınırlar. Sayaç sıfırsa, bir evre boşsa,
IR değişirse veya derleme başarısızsa da düşer. Her tavan bir aşımla,
eşlik ise tek tarafta çıkış kodu, çıktı baytı ve tanının ikinci satırı
değiştirilerek sınanır. Ayrıca ölçüm kopyasında blok ağırlığını ikiyle
çarptım. 22 639 535 982 komutta ilk tavan kırmızıya döndü.

`--deney` ek sınaması adayı da kurar. Birleştirme, büyüme, masaüstü toplamı,
sabit ağacı ve sıralı arama için her seferinde aday yerine eski gözlemi
koymak kazanım denetimini düşürdü. Bu karşılaştırma, ileride derleyicinin
kendisi hızlandığında eski deneyden ayrıca kazanç beklememek için
kalıcı tavan kapısından ayrı tutuldu.

```bash
mk=tests/drivers/mk/245-derhiz.mk
sinir=/home/msyrt/sinirli.sh
"$sinir" make -j2 -f Makefile -f "$mk" calistir_derhiz245
d=$(mktemp -d build/derhiz245.XXXXXX)
"$sinir" python3 -B tests/derhiz245/olc.py "$d"
"$sinir" python3 -B tests/derhiz245/olcek.py
"$sinir" python3 -IB tests/derhiz245/kapi.py --deney
"$sinir" python3 -B tests/derhiz245/deney.py "$d/son"
"$sinir" python3 -B tests/derhiz245/eslik.py "$d/son/aday"
"$sinir" taskset -c 12 python3 -B tests/derhiz245/eslik.py "$d/son/aday" --sure
"$sinir" env CODEGEN="$d/son/aday" bash test/codegen_bootstrap_harness.sh
```

## Kalanlar

Deney, bu tohumun LLVM yerleşimine ve Linux'a bağlı. Ürün aktarımı için
özellikle dizi başlığının yerleşimi, ağacın değişim noktaları ve küçük
girdideki RSS artışı tekrar incelenmeli. `test_secili` tabanda da bulunan
[C245-003](codex245_yamalar/C245-003.md) nedeniyle durdu. Diğer sonuçlar
[ilerleme notunda](../../otomasyon/chatgpt/codex245_ilerleme.md).
