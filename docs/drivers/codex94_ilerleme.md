# Dalga 94 · H2 ve H8

Taban `origin/entegre/86-90` (`66ae80ac`). Görev metni `6a15323e`.
Makine aarch64 Linux. Başlangıç 25.12.2026 04.05 TSİ.

## A · Programlar

On iki giriş dosyası ve konu modülleri derlendi. Ortak modül, argüman,
dosya ve uzun ömürlü çerçeve kiplerini sağlıyor. Satır sayısı için
her girişin kendi ve ortak KEMGU modüllerini birer kez sayıyorum.
Standart kitaplığı saymıyorum. Satranç açılışı perft(3) 8902.
HTTP bağlantısını Python kabul ediyor. Başlık, dosya okuma, yanıt ve
TCP istemcisi KEMGU. Sürücü, QEMU imajı ve derleyici değişikliği yok.

04.25 · A kapısı 12/12 yerel derleme ve örnek koşumu geçti.
`make -j2 test_secili TABAN=origin/entegre/86-90` beş kapı seçti,
üretilenler henüz kitap kapısına bağlanmamış 26 dosyayı bildirdi (rc 2).
Seçicinin içte sabit -j10 kullandığı yerde yerel MAKE sarmalayıcısı -j2
uyguluyor ve üç yasak takım adını reddediyor. Harita yenilemesi sonda.

## B · Doğruluk

04.25 · `python3 -B tests/programlar/kapi.py --genis` 11,76 sn. Her
program için Random(9400), 200 üretilmiş girdi ve ayrıca sınır örnekleri.
Kip başına 3.745 kayıt. Düz, tahliye, tahliye eşiği sıfır ve ASan
(eşik sıfır) birbirine ve kâhine eşit. LLVM işlevleri işaretli, runtime
da ASan ile derlendi. Bu bir adres denetimi, LSan kapalı.
Depo yeniden açma sınamasında yarım kayıt farklı bir değer taşıyor.

| Program | Kayıt/kip | Karşılaştırma |
|---|---:|---|
| JSON | 205 | Python json ve özgün sayı gösterimi |
| Markdown | 204 | html.escape ile kurulmuş beklenen bloklar |
| Desen | 203 | re.fullmatch |
| Tablo | 204 | Python aritmetiği ve beklenen bağımlılık sırası |
| Sıkıştırma | 404 | gidiş dönüş, bozuk giriş |
| Betik | 205 | sum ve açık hata örnekleri |
| Depo | 703 | dict, yeniden açma, kesilmiş günlük |
| Satranç | 207 | şah komşulukları, açılış ve Kiwipete perft |
| Işın | 201 | isqrt ile piksel başına P3 |
| Fark | 405 | bilinen değişikliklerden doğrudan betik ve birleşim |
| HTTP | 603 | http.client ve KEMGU istemcisi, 127.0.0.1 |
| Zaman | 201 | heapq ve aynı tohum dizisi |

`python3 -B tests/programlar/kapi.py --uzun` ile yinelenebilir. İlk ölçüm
`--llvm --tahliye`, clang -O1 ve `python3 tests/programlar/uzun.py build/p94`.
04.10–04.20, aynı üç süreçte 600,00 sn, 60.001 tur. Her tur bir döngülü betik,
depo yazma ve okuma, gerçek TCP GET. 12 turda bir daraltma.
Linux VmHWM (KiB), sırasıyla betik, depo, sunucu. Başlangıç 1664/1668/1656,
60, 120, 180, 240, 300, 360, 420, 480, 540 ve 600. saniyelerin her birinde
2236/2240/2168. Sunucunun sayısı KEMGU sürecine ait, Python dinleyicisi hariç.
Seçili beş kapıdan kayıt geçti, üretilenler rc 2 (yalnız yüzey haritası).

## C · Dil günlüğü

04.27 · `codex94_dil.md` içinde 13 gözlem, ilk on için öneriler.
P046 ve T045 küçük örneklerle yeniden üretildi. Beklenen iki ret de
rc 1. Seçili koşumda kayıt geçti, yüzey haritası bayat (rc 2).

## D · Başarım

04.29 · `python3 -B tests/programlar/basarim.py` 5/5 tam çıktı eşit.
Yedişer zaman/RSS çifti ve dört perf profili bulgulara işlendi.
Seçili koşumda belge ve kayıt geçti, yüzey haritası bayat (rc 2).

## E · Kitap ve kapı

04.31 · `make -j2 -f Makefile -f tests/drivers/mk/94-programlar.mk calistir_programlar`
12/12, 2,72 sn. Kitap 16 örneği 1/1 ve aynı kapı 2,66 sn.
Kök Makefile değişmedi. Kısa koşum kitap kapısında, ayrı hedef ayrıca
geniş derlemede, on dakikalık koşum yalnız dayanıklılık tarafında.
Her bozma tek eşleşme ile uygulandı. Derleme başarılı olduktan sonra
aşağıdaki çıktı farklarıyla kırmızı görüldü. Her deney sonunda kaynak
birebir geri alındı, ikililer geçici dizinle silindi.

| Bozulan | Gözlenen fark |
|---|---|
| JSON virgülünü noktaya çevir | İlk dizide virgül yerine nokta, make rc 2 |
| Markdown liste öğesi | li yerine ul |
| Desen olumlu sonucu | a.* ve abbccbx için 1 yerine 0 |
| Tablo çarpımı | A1=184, B1=741 ile C1 değeri 549634’ten saptı |
| LZ açma | ğğcğcca🐈ğaba yerine boş |
| Betik toplama | 9136 yerine -9064 |
| Depo okuma | 942386 yerine boş |
| Perft yaprağı | 40 yerine 80 |
| Işın başlığı | P3 yerine P6 |
| Fark ekleme işareti | +sol yerine -sol |
| HTTP gövdesi | çay satırları yerine bozuk |
| Zamanlayıcı iz çarpanı | 53758982 yerine 187198670 |
| Betik kâhininde toplamı çıkar | beklenen 9004, gelen 9136, make rc 2 |

İki uçtan uca bozma aynı make hedefini, diğer on bir bozma doğrudan
`python3 -B tests/programlar/kapi.py AD` yolunu kullandı (rc 1).
Seçili altı kapıda köprü kart + 321/321, kayıt 834 kapı. Üretilenler yalnız yüzey haritasında kırmızı (rc 2).

## Ek havuz

Dört program başka bir programın modülünü kullanıyor. Hesap tablosu ve
sanal makine `betik/aritmetik`, oyun `zaman/rastgele`, takvim
`markdown/satirici` alıyor. Ortak G/Ç modülü bu dört kullanıma dahil değil.
`kullan` ile erişilen proje modülleri birer kez sayılınca program başına
400–649 satır. Bunların 227 satırı paylaşılan `ortak.kem`.
Akış döngüsü her girişte görünür, böylece tahliye izini doğrudan o
girişin LLVM çıktısında kontrol edebiliyoruz.

- Takvim 227 kayıt. Python date ve calendar ay matrisi. Haftanın gününü
  bir gün ötelemek 2945-12-19 için Paz yerine Pzt verdi.
- Oyun 203 kayıt. Aynı tohumla sıra ve yasal hamle modeli. Alınan taşı
  çıkarmak yerine eklemek 14 taşta ilk hamleden itibaren farklı sonuç verdi.
- Assembler ve sanal makine 205 kayıt. Etiketli döngü üçgensel toplam
  formülüne karşı. Dur komutunun çıktısını sıfırlamak 4601 yerine 0 verdi.

Üç bozma da derlendi, kâhin rc 1 oldu, kaynaklar geri alındı.
04.36 · Dört kip × 15 program, 4.380 kayıt/kip, 14,25 sn.
Kip denetimi LLVM’de çağrı izini de arıyor. Depo doluyken yazma
reddedildi ve eski içeriğin baytları değişmedi. Yarım kayıt yeni değer
ve eksik UTF-8 karakteriyle de sınandı. Komut satırı, dosya, standart
girdi ve çerçeveli kipte birer aynı istek, ayrıca kısa veri, bozuk boyut,
NUL ve iki kusurlu UTF-8 örneği 15/15 programda beklendiği gibi.
Ek havuzun seçili koşumunda köprü kart + 321/321, kayıt 834 kapı. Yalnız yüzey haritası bayat (rc 2).

Ortak girdi doğrulaması geniş kapıya eklendi. 04.38 koşumunda
`programlar94-genis` 60/60, 16,30 sn. Ana senaryolar dışında
her program ve kipte dört çağrı biçimi ve beş olumsuz çerçeve sınandı.
