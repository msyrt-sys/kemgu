Dosyalar, iki mimaride de ilk bin yenilemede iş başına 258,56 bayt büyüdü.
C111-001'deki büyümenin sahibi ön plan komutunun kabuk tur bölgesi ve izlenen 11 ek blok komut bitince serbest kaldı.
Üretimde tahliye yalnız sunucuda açık kaldı.

## A2 · C111-001 ve blokların sahibi

[Daha önceki kapanış deneyi](codex112_bulgular.md) bölgeye işaret etmişti. Bu defa geçici x86_64 imajında her yeni blok için hem adresi hem de o bloğu gerektiren çağrıyı kaydettim. Dört sanal işlemciyle, aynı kabuğun ön planında bir kez açılan masaüstünde her iş yeni terminal, betik, yerel HTTP indirmesi ve terminalin kapanışından oluştu. Kabuk eşiği bu tanı imajında 65.536 bayt. Üretim eşiği ve derleyici değişmedi.

| İndirme | Çekirdek canlı B | Boş çerçeve | Kabuk turu blokları | Turda kullanılan B | Yeni blok açan çağrılar |
|---:|---:|---:|---:|---:|---|
| 0 | 3.480.512 | 36.987 | 3 | 134.200 | Hazırlık sonu |
| 1 | 3.448.048 | 36.987 | 3 | 135.848 | Yok |
| 2 | 3.448.048 | 36.987 | 3 | 148.136 | Yok |
| 5 | 3.448.048 | 36.987 | 3 | 182.408 | Yok |
| 10 | 3.513.632 | 36.987 | 4 | 240.672 | Bir bayt dizisi eklemesi |
| 20 | 3.644.800 | 36.987 | 6 | 363.856 | Bir boş yanıt ve bir bellek okuması |
| 40 | 3.907.136 | 36.987 | 10 | 604.432 | Üç bellek okuması ve bir bayt dizisi eklemesi |
| 50 | 4.038.304 | 36.987 | 12 | 724.336 | Bir boş yanıt ve bir bayt dizisi eklemesi |
| 60 | 4.169.472 | 36.987 | 14 | 841.584 | İki bayt dizisi eklemesi |
| Kapalı | 3.503.824 | 40.581 | 3 | 122.712 | Ek blokların hiçbiri canlı değil |

**Ön plan komutu açık kaldıkça iş başına bellek birikiyor.** Birinci işten 60. işe kadar bölgedeki artış 705.736 bayt, ortalama 11.962 bayt/iş. ELF canlı baytı 3.624.720, açık dosya ve soket sayıları sıfır kaldı. 40. ve 50. işler arasında iki yeni blok ayrıldı. Bir blok 65.536 bayt kapasite, 24 bayt bölge başlığı, 16 bayt ayırıcı başlığı ve hizalama ile 65.584 bayt tutuyor. İki blok 131.168 bayt. Dalga 111'in 131.040 baytlık net ölçümüyle aradaki 128 baytın tarihsel kaynağı belirlenemedi.

- `test/ornekler/kem_os_x86_kabuk.kem:13957` o kabuk turunun bölgesini kaydediyor. `runtime/kem_heap.kem:220` istek mevcut bloğa sığmadığında yeni blok açıyor. 40–50 aralığında `0x27abdb0` adresinde `drivers/ortak/gc.kem:14` içindeki `gc_bos → kdl_dizi_olustur`, `0x27bbde0` adresinde `kdl.ekle.i8 → kdl_dizi_ekle_tam` son isteği yaptı. Bloğu açtıran küçük bir istek bütün bloğun sahibi sayılmadı.
- Birinci örnekten sonra en çok istenen bayt `runtime/mimari/x86_64/kem_gc_yurut.kem:37` içindeki `bm_bellek_oku → dizi_olustur(n)` yolundan geldi. Kapasite ayarının payı 228.112, dizi kuruluşunun payı 46.528 bayt. `gc_bos` boş dizileri 126.368 bayt istedi. Bu değerler çağrı noktalarındaki isteklerin toplamı. Hizalama, iç tahsisler ve işaretlenmemiş yollar nedeniyle kullanımdaki net artışla eşit olmaları gerekmiyor.
- Konuk durunca BSP'nin HLT durumunu kontrol ettim. Serbest blokları çıkardım ve bölge zincirlerini sahiplerine göre yürüdüm. İş yapmadan arka arkaya alınan iki ölçüm eşitti. Son işte ilk örneğe göre eklenen adresleri aynı önyüklemede kapanıştan sonra canlı bloklarla karşılaştırdım. Kesişim boştu. Sürekli açık bırakılan ön plan komutuna bir üst sınır bulunmuş değil.
- Ölçümün konuğa eklediği sabit alan 3.073 × 8 bayt istek sayacı, 2.048 bayt kayıt halkası, iki 8 baytlık konum sayacı ve 8 bayt FD işaretçisi ile 26.656 bayt. Bunlar statik alanda. Ek komutlar kod bölümünde. Ziyaret edilen adreslerin kümesi ve geçmiş örnekler konakta. Yığın farkına bunları eklemedim. İlk izde blok kayıt halkası yoktu, bir fazla boş çerçeve ve yine 11 ek blok gözlendi. Çağrı işareti ortak olduğundan eşzamanlı başka bir yürütücünün araya girmesi tek bir çağrı etiketini etkileyebilir. Sahiplik ölçümü bu işarete bağlı değil.

## B3 ve B4 · Uygulama kararları

- [Adres incelemesi](codex140_adres.md) 164 işlev konumunu ve çağrıdan uzun yaşayan alanları ayırıyor. Depoda `TAHLIYELI` tanımı Makefile'da bulunmuyor. Gerçek tanım `tests/qemu/surec_elf.py:52` içinde ve görev kapsamının dışında. Deneyler listeyi yalnız Python sürecinde geçici olarak değiştirdi.
- Sunucunun başlığı değer olarak saklanıyor. Her kısmi gönderimde metin adresi yeniden alınıyor. Tahliye kapatıldığında 1.000 istekte ELF 3.607.120 bayt büyüdü. Açıkken net 65.584 bayt azaldı. Döngü içinde artış ile toplamanın farklı evreleri örneklendiğinden, pozitif regresyon eğimi tek başına kalıcı büyüme göstermiyor.
- Terminal, düzenleyici, tarayıcı, İzleyici, masaüstü ve nc'nin seçilen işlerinde iki kipte de artış yok. Ek bayrak için ölçülmüş kazanç yok. Masaüstünün başka çizim yolları, uzun bir gerçek kullanıcı oturumu ve gerçek donanım bu sonuca dahil değil.
- Kimliği doğrulanmış iki SSH kanalında bugünkü canlı kullanıcı yığını bütün noktalarda 166.448 bayt. Tahliyeli ölçümde en küçük örnek bile 428.976 bayt. Üç devirle testere dişi oluştu. Negatif eğim üstünlük anlamına gelmiyor. Yalın yolun her pakette genel bölgeyi geri sarması `kem_ssh_yon.kem:64,92` içinde görülüyor. Tahliyeli tek yönlü deneyde etkin bölge yaklaşık 96 B/iş büyüdü.
- Dosyalar'da `ge_liste` her yenilemede listeyi yeniliyor. `ge_kes` bir dosya adını `malloc` ile kopyalıyor. Beş baytlık ad ve sonlandırıcı, hizalama ve başlıkla birlikte 32 bayt ediyor. 1.000 işteki 294.336 bayt net artış tam olarak 32.000 bayt ile dört adet 65.584 baytlık bloktan oluşuyor. 6.000 işte iki tahliye net artışı 1.569.264 bayttan 520.448 bayta indirdi. Ayrı tahsislerin ömrü hâlâ sınırsız. Pencere ve çift panelde eski adların son kullanımından sonra geri verilmesi, hata dönüşlerinde yarım listenin de bırakılması gerekiyor.

### Dosyalar'da döngü biçimi ve adres ömrü

Pencereli yolda `ge_pencere_kos` durumu çağırandan ödünç alıyor. İki ek deneyde aynı `&değişken GeDurum` ile dizini yeniledim. Yeni listeyi oluşturmadan önce her turda bir önceki satırın adını, etiketini ve liste uzunluğunu okudum. Test ELF'inde eşik sıfırdı.

| Koşul | Tahliye | Kullanıcı eğimi / sapması | ARM64 çerçeve eğimi / sapması | x86_64 çerçeve | Çekirdek |
|---|---:|---:|---:|---:|---:|
| `iken doğru` | 1.000 | 58,64 / 47 | 58,46 / 1.974 | 0 | 0 |
| `iken m.odak>=0` | 0 | 258,56 / 25.041 | 257,68 / 3.053 | 0 | 0 |

İki mimaride de eski satır doğrulandı. Birinci satırdaki en uzun duraklama ARM64'te 29,856 µs, x86_64'te 1.874,478 µs. İkinci satır `dosyalar.kem:315` koşulunu kullanıyor. Üretilen LLVM'de `ge_pencere_kos` gövdesinde tahliye çağrısı yok. Bu yüzden 6.000 işlik sonsuz döngünün kısmi kazancını pencereli kullanıma taşıyamıyorum. Bu gözlemi derleyici kusuru saymadım. Uygulama ve derleyici kaynaklarına dokunmadım.

### Masaüstü duraklama deneyi

Normal dört döngüde etkin bölge boş kaldı. Üretilen koşul kullanımın eşiği **aşmasını** beklediği için yalnız eşiği sıfırlamak devir üretmedi. Ayrı bir geçici ELF'te her turda sıra numarasını metin olarak sonraki tura taşıdım ve değerini doğruladım. Terminal, tarayıcı, İzleyici ve hasar hesabı için ısınmadan sonra ayrı ayrı 1.000 devir gerçekleşti. Dört dizinin kullanıcı, çerçeve ve çekirdek eğim ve sapmaları iki mimaride de sıfırdı. Tüm süreçteki en uzun devir ARM64'te 582,368 µs, x86_64'te 4.863,717 µs. İkisi de 8 ms altında. Bu süreye ekranın tamamını çizme veya görüntüyü sunma dahil değil. Gerçek olay döngüsünde aynı üst sınırın sağlanacağı kanıtlanmadı.

Tüm işlerin sayısal karşılaştırması, kapıların çağrıları ve test sonuçları [ilerleme notunda](codex140_ilerleme.md).
