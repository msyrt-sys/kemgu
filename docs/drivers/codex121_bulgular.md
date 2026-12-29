# Dalga 121 bulguları

Dört döngü yaması birlikte PCM işleminin ortanca kullanıcı süresini %87,91 azalttı.
Yerel yapı alanındaki birikim PGM yazımında tepe belleği 173.136 KiB'den 1.592 KiB'ye indirdi.
Modül ayrılınca görülen yaklaşık 8 MB artışı, yedi AST sütununun 33 düğüm yüzünden kapasiteyi ikiye katlaması açıklıyor.

## H0 ve H4 kararları

[Uygulama sırası](codex121/SIRA.md) ve [tekrar komutları](codex121/OLCUM.md)
88c401bf tabanına aittir. Derleyici ve çalışma zamanı depoda değişmedi.
A1–A4 aynı PCM işinde birikimli ölçüldü. A1'de sıfırlama memset oldu.
A2 ve A4'te farklı adlar aynı tamponu gösterebilir. LLVM adresleri çalışma
anında karşılaştırıyor. A3'te aynı ad ve indeks derlemede doğrulanıyor.
[B](codex121/B.md) yalnız alanı hızlandırdı. Göze ve kapanışta tam kopya sürüyor.
[C6](codex121/C6.md) bellek sınırını aşağı çekti. İç gövdede süre %5,1 arttı.
[C7](codex121/C7.md) süre eşiğini geçmedi. [D](codex121/D.md) son IR'ı
masaüstü ve ARM OS'ta %9,21 ve %7,88 küçülttü. Kabukta %2,17 ile sınırlı.

## Derleyici içinde ilk on işlev

Linux ARM64, birleştirilmiş kabuk ve 5.000, 10.000, 20.000 işlev girdileri.
Her kipte yedi geçiş, sırayla ileri ve geri. PIE kopyasında 1 ms ITIMER_PROF
ile örneklenen komutun simgesi sayıldı. Bunlar kullanıcı ve çekirdek zamanına
dayanan doğrudan örneklerdir. Alt çağrı süreleri üst işleve eklenmedi.
Dışarıda veya simgesiz kalanlar dahil toplam 4.931 ve 9.135 örnek.
Sırasıyla 1.312 ve 2.761 dış örnek sıralamaya girmedi.
Süre karşılaştırmalarında sayaç yüklenmedi.

| Sıra | --check | Örnek | --llvm | Örnek |
|---|---|---|---|---|
| 1 | kh_ara | 557 | kh_ara | 924 |
| 2 | tok_ekle | 199 | tok_ekle | 395 |
| 3 | lex_et | 158 | kdl_dizi_olustur | 297 |
| 4 | kdl_dizi_olustur | 150 | lex_et | 265 |
| 5 | kontrol_dugum_ic | 134 | dugum0 | 183 |
| 6 | yerel_topla | 121 | kdl_bolge_ayir_dene | 138 |
| 7 | dugum0 | 103 | parse_oncelik | 125 |
| 8 | kdl_bolge_ayir_dene | 100 | kdl_tahliye_metin | 121 |
| 9 | sayisal_mi | 66 | kontrol_dugum_ic | 119 |
| 10 | dugum_n | 64 | yerel_topla | 114 |

## Boyut ve süre

Süre hücreleri n, 2n, 4n için kullanıcı ms en az/ortanca. Yedi tekrar.
İşlev dosyası dışında bir ölçü 12 süreç ortalaması. p = log₄(t₄ₙ/tₙ)
ortancalardan hesaplanan gözlemsel üs. Küçük girdilerde süreç başlatma
ve zaman çözünürlüğü baskın. Negatif üsler hızlanma kanıtı sayılmaz.

| Biçim | Başlangıç | Kip | n | 2n | 4n | p |
|---|---|---|---|---|---|---|
| Açık türde dizi | 4 | --check | 0,219/0,311 | 0,154/0,205 | 0,146/0,296 | -0,03 |
| Açık türde dizi | 4 | --llvm | 0,113/0,332 | 0,075/0,263 | 0,230/0,268 | -0,15 |
| Türü çıkarılan dizi | 5 | --check | 0,115/0,210 | 0,109/0,276 | 0,059/0,208 | -0,01 |
| Türü çıkarılan dizi | 5 | --llvm | 0,201/0,328 | 0,266/0,317 | 20,384/20,822 | 2,99 |
| Çağrı | 4 | --check | 0,053/0,186 | 0,383/0,503 | 40,949/42,032 | 3,91 |
| Çağrı | 4 | --llvm | 0,241/0,351 | 0,358/0,428 | 41,131/42,293 | 3,46 |
| Yapı literali | 16 | --check | 0,149/0,434 | 0,000/0,224 | 0,232/0,332 | -0,19 |
| Yapı literali | 16 | --llvm | 0,309/0,417 | 0,267/0,411 | 0,290/0,841 | 0,5 |
| ve | 64 | --check | 0,294/0,390 | 0,294/0,377 | 1,016/1,189 | 0,8 |
| ve | 64 | --llvm | 0,195/0,417 | 0,671/0,709 | 1,135/1,413 | 0,88 |
| veya | 64 | --check | 0,253/0,289 | 0,160/0,460 | 1,033/1,140 | 0,99 |
| veya | 64 | --llvm | 0,250/0,409 | 0,485/0,704 | 1,301/1,506 | 0,94 |
| Çeşit | 125 | --check | 0,146/0,246 | 0,171/0,191 | 0,361/0,596 | T052 |
| Çeşit | 125 | --llvm | 0,065/0,394 | 0,248/0,426 | 0,397/0,583 | T052 |
| Alan | 250 | --check | 0,055/0,263 | 0,216/0,269 | 0,421/0,568 | 0,55 |
| Alan | 250 | --llvm | 0,297/0,372 | 0,404/0,523 | 0,688/0,880 | 0,62 |
| İşlev | 1250 | --check | 1,763/2,034 | 1,791/5,139 | 5,084/9,138 | 1,08 |
| İşlev | 1250 | --llvm | 2,266/5,573 | 7,497/7,657 | 17,711/21,611 | 0,98 |

500 varyant, 256 sınırında T052 ile reddedildi. Bu satırda 4n ret maliyeti.
[C121-001](codex121/C121-001.md) için 13–20 düzeylerini ayrıca ölçtüm.
İki kipte de süre her adımda yaklaşık ikiye katlandı. 32 düzeyde 25 s doldu.
[C121-002](codex121/C121-002.md) türü çıkarılan dizide yalnız IR üretiminde görüldü.
İki durumda da tek bir sabit polinom üssüyle kestirim yapılmamalı.

## 1.0 sonrası

Özel birim dışındaki sürücü simgelerini elemek için bağlantıdaki tüm
çağıranları bilmek gerekir. Dışarıya açık simgeler korunmalı.
Aynı generic için farklı adlarla üretilmiş eşdeğer gövdeler araştırılmadı.
Atıfsız metin ayıklama ve generic tekilleştirme için bu dört girdide
%3 boy payına ulaşan bir gerekçe bulunmadı.
