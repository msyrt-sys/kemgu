# Dalga 143 · H8 · yerel paket provası

Taban `252e245e`, dal `codex/dalga143`, Linux aarch64. Başlangıç 29.12.2026 02.38 TSİ.
Koşumda en çok iki make işi, bir QEMU ve derleme başında en az 10 GiB kullanılabilir bellek.
Tam takım ve yayımlama entegrasyona bırakıldı.

- A1 · 02.42 · Tek içerik listesi, iki arşiv, yerel tohumdan gelen konak derleyicisi, çalışma zamanı ve ayrı dizinlerde yeniden kurulan sistem imajları. Liste denemesinde 84 dil ve 7 sistem üyesi, eksik ARM diski reddedildi. Gerçek arşiv sayıları sonraki eklerle aşağıda.
- A2 · 02.44 · Tarama kullanıcı, ev, e-posta ve üç özel IPv4 aralığını reddetti. NUL sonlu LLVM sembollerinin birleşmesinden doğan sahte e-postayı ayırdım. USB'de gömülü kılavuzun üç sanal adresi gerçekten yakalandı. Yalnız özel yapım dizinindeki örneği aynı bayt boyunda TEST-NET-1 ile değiştirdim. Her paketlemede tohum bağlamayı yineleyen ilk ölçümü kestim, kök make'in güncel derleyicisini girdi alıyorum. İki konuk çekirdeği her seferinde ayrı dizinde derleniyor.
- A3 · 02.50 · Giriş betiği sürüm, tip denetimi, standart kütüphane ile 1 ve 3 çıktıları, boşluklu Türkçe çıktı dosyasında Merhaba verdi. Derleyiciye öneri yalnız yama olarak eklendi. `git apply --check` başarılı.
- A4 · 02.51 · `ilk ev Ş` altında kurulum, aday1 → aday2 güncelleme ve kaldırma başarılı. İki sürüm de 42 verdi. Doğrulanmış dizini etkinleştiren bağ atomik değişir. Yalnız doğrulanan dosyalar ve boşalan üst dizinleri temizlenir.

## Doğrulama günlüğü

- 02.55 · `python3 -B tools/surum/paketle.py --surum 1.0.0-aday1 --cikti build/surum` başarılı. Çıktıları prova kapısının ilk üretimiyle ayrıca `cmp` ile karşılaştırdım. İki arşiv de aynı.
- 02.57 · `make -j1 calistir_kapi_kayit calistir_kapi_kapsam` geçti. 949 kapı, 94 gerekçeli istisna, 631 çağrı kalıbı ve 631 giriş.
- 02.58 · `make -j1 calistir_uretilenler calistir_kitap` ilk denemede yalnız KAPI_YUZEY_HARITASI.md bayat olduğu için kitap başlamadan durdu. Türev yenilemesi kapanışa bırakıldı.
- 03.00 · Ek kurucu denemesi, kullanıcı dosyası ve yabancı bağ çakışmasını reddetti. İkinci kurulum aynı sürümde başarılı. Listede olmayan dosya kurulmadı. Değişen SURUM kaldırmayı durdurdu. Geri alındığında kullanıcı dosyaları ve boş dizini korundu.
- 03.02 · `make -j1 calistir_chatgpt_kopru` geçti. Dil kartı ve 322 test, atlama ve uyarı yok.
- B5 · 03.02 · `make -j1 -f Makefile -f tests/drivers/mk/143-surum.mk calistir_surum143` 348,1 sn, 19 beklenen ret. 87 dil ve 8 sistem üyesi, liste ve üstveri denetimi, iki ayrı dizinde birebir üretim. Landlock altında Makefile okuması reddedildi. Dar PATH ve geçici Türkçe boşluklu evde 42, Merhaba, sirali + arama (1 ve 3), bit (3), iki dosya (33), T002. İki QEMU ayrı ayrı tek açılış, paket143 yanıtı ve kapanış verdi. Bağ değişimi G/Ç hatasında aday1 çalıştı, tekrarında aday2 çalıştı, kaldırma sonrası hedefte 0 dosya.
- B5 · Ölçüm düzeltmeleri. Landlock ilk denemede dizinler arası taşıma izni olmadan EXDEV verdi. İzni yalnız prova ağacına verdim. Tip denetimi açıklamalı T002, LLVM üretimi kısa `T002 1 30` verdi. Beklenen sütunu UTF-8 baytlarından hesapladım. Sabotajlar iki ev yolu, kullanıcı adı, e-posta, üç yerel ağ aralığı, eksik girdi, üst dizin, iki kipte hatalı program, kaynağı ezme, eksik kaynak, yanlış komut, iki eksik araç, bozuk sürüm, taşan özet yolu ve kesintiydi.
- B6 · 03.03 · Kurulum belgesinin 14 konak satırı ve iki konukta ikişer satır doğrudan belgeden işlendi. `make -j1 calistir_belge_baglari` 138 belgeyle geçti. Hedef tablosu, uyumluluk taslağı ve kılavuz karşılaştırmasıyla yayın numarası, betikler, küçük USB, fiziksel kabul ve seri paket sınırları netleştirildi.
- C · 03.04 · `python3 -B tools/kapi/yuzey_haritasi.py --yaz` yalnız kısa takım sayısını 377'den 378'e çıkardı. Ardından `make -j1 calistir_uretilenler calistir_kitap calistir_kapi_secici calistir_belge_baglari` geçti. 65 güncel türev, 109 kitap koşumu, 32 beklenen ret, 138 belge. `make -j1 -f tests/drivers/Makefile.drivers lint` uyarısız geçti.
- C · 03.07 · Kılavuz 137 iki kez kırmızı, neden ve ölçüm C143-001. Ayrıca 42 standart kütüphane kaynağını Git listesiyle ve arşivlerin 86 + 7 özetini bağımsız olarak doğruladım.
- B5 ek · 03.09 · Belgede geçen `uname -m` alt komutunu da dar PATH içinde çalıştırdım. Dosya çakışması, yabancı bağ, değişmiş kurulum ve tekrar kurma denemelerini kalıcı kapıya aldım. Belgelenen `make -j1 -f tests/drivers/Makefile.drivers calistir_surum143` ile son koşum 300,4 sn, 22 beklenen ret, atlama yok. İki üretim yeniden aynı, iki seri kabuk ile tüm kurulum ve kaldırma adımları geçti.
