# Dalga 112 · İlerleme

Taban `5580f724`, dal `codex/dalga112`. Linux AArch64 konak, yerel QEMU ve geri döngü sunucuları. Üretilen programlar `~/sinirli.sh` altında. Paylaşımlı koşumda tam takımlar çalıştırılmadı. Seçiciye `make -j1 test_secili TABAN=5580f724` verildi. İç make çağrısındaki sabit -j10, yalnız build altındaki sarmalayıcıyla -j1'e indirildi. Hazır ARM imajı tekrar kullanılan koşularda D84_ARM_HAZIR=1 seçildi.

## A · H0 ve H4

- [Bulgular](codex112_bulgular.md), 225 ölçüm ve 11 ayrı profil. C'nin en kısa dolu koşusu 1,092 sn. Beş küçük işin her birinde C2 de çalıştı. Üçüncü bir program sürümü olarak iki kaynak değişikliği ayrıca ölçüldü.
- `make -j1 calistir_olcum112` 15,99 sn, 11 çıktı karşılaştırması ve 99 sayaç değeri geçti. İfade için beklenen ayırma sayısını 858'den 859'a çekmek sayaçta, ondalık çarpanı 10'dan 11'e çekmek 18. baytta reddedildi.
- A seçimi 9 kapı. Köprüde kart ve 322 test geçti. Kapı kayıt denetimi geçti. Seçici önkoşulunda üretilen yüzey haritası bayat olduğu için çıkış 2. Haritalar kapanışta tek sefer yenileniyor.

## B · C111-001

- `tests/qemu/omur112.py` için aarch64 ve x86_64 ayrı ayrı 50 kapanış geçti. İlk oturum 60 tur. İlk denemede aynı dizini tekrar oluşturmayı deneyen hazırlığı tek seferle sınırladım. Sonraki oturumların her biri betik ve indirme yaptı. İki mimaride adres izli tekrarda da 1, 10 ve 50. kapanışlar ilk koşuyla aynıydı. İlk ARM64 koşusu 320,2 sn, adres izli tekrar 330,5 sn.
- `denetle` işlevine son çerçevesi eksik, tabanı artan ve ek bloğu canlı kalan üç ayrı 50 elemanlı dizi verdim. Üçü de beklenen nedenle reddedildi. Bu bozma yalnız ölçeri sınıyor. Olumlu ölçümler gerçek QEMU üzerinde.
- B seçimi 11 kapı. Ağ, bellek, betik, köprü, hizmet, kapanış, bütçe ve kayıt geçti. Aynı yüzey haritasında çıkış 2. Uzun deney `calistir_oturum111` önkoşulu. `tools/kosucu/bellek.tsv` içindeki mevcut tek konuk, 512 MiB satırı geçerli. Yeni kısa konak kapısında QEMU yok. Kapsam dışındaki bütçe dosyasına satır eklenmedi.

## C · Yüklü konakta üç tekrar

- `calistir_hizmet111` aynı güncel ARM imajıyla 124, 149 ve 121 sn. İki mimaride ELF ve ARM çekirdek hizmetleri geçti. Tahliyesiz derlenen sunucu boş HTTP yanıtıyla reddedildi.
- `calistir_girdi98` sürücü alt yapımında 7, 8 ve 7 sn. Her seferinde 79 denetim, generic LLVM oranı 7,2 / 7,0 / 7,2. Geçici kopyada CRLF beklentisi 3 yapılınca 2 geldi. Yalnız generic LLVM büyük girdisi 8n yapılınca `olcek-generic-llvm` süre hatası verdi.
- `calistir_x86_surucu_seri` 17, 20 ve 16 sn. FTDI ürün kimliği 24577 yerine 24578 olan geçici çekirdek derlendi. USB seri günlüğü sıfır baytla 6,000 saniyede reddedildi. `bekle111.py` durmuş gerçek QEMU'yu 15,00 sn'de reddetti.
- C seçimi belge kapısında tabandaki üçüncü düzey sürüm başlığı yüzünden çıkış 2 verdi. Başlık ve yeni kitap envanteri düzeltildikten sonra `calistir_belge_baglari` 136 belgeyle geçti.

## D · Teslim

- `git fetch origin` ve `git merge --no-edit origin/main` tamamlandı. Ana dal `d1728817`. Uzakta `entegre/113` yoktu. Tabanın ana dala göre 49 dosyalık farkı var. Bu dalganın 36 dosyası kapsam içinde. Ana dala göre toplam 79 yolun beş kapsam dışı satırı tabandan aynen geldi. Bunlar Dalga 111'in üç belgesi, 111-omur.tsv ve tools/kosucu/bellek.tsv. DOKUNMA listesindeki kaynaklar değişmedi.
- `make -j1 uretilenler_yenile` 65 dosyadan yalnız `belgeler/KAPI_YUZEY_HARITASI.md` dosyasını yeniledi. Çıktı ayrı commit'te. `make -j1 calistir_kapi_kayit calistir_uretilenler calistir_belge_baglari calistir_paylasim_denetimi calistir_editor_gramer lint` çıkış 0. Kayıt 909 kapı, 94 gerekçeli istisna. Paylaşım 397 kaynak, 1.812 kayıt, sıfır çakışma. Gramer 4.297 kaynak, 2.619.383 karşılaştırmada sıfır fark. Lint uyarısı yok.
- 22.26–22.38 arasında `make -j1 test_secili TABAN=5580f724` 15 kapı seçti. Ağ, belge bağlantıları, belge kapısı, bellek, betik, x86 kılavuzu, köprü (kart ve 322 test), hizmet ve kapanış geçti. Koşucu bütçe testinde o anki kullanılabilir bellek yaklaşık 8 GiB idi. Sahte işçi konuk havuzunu −2.645 MiB hesapladı. Seçim çıkış 2 ile durdu. Kod veya eşik değişmeden `taskset -c 5,6 make -j1 calistir_kapi_butcesi` geçti. 58 testten 57'si çalıştı, shellcheck bulunmadığı için bir test atlandı.
- Seçici yeniden okundu, aynı 15 kapıyı verdi. Kalan `make -j1 calistir_kapi_kayit calistir_kapi_secici calistir_kitap calistir_olcum112 calistir_x86_surucu_seri` 22.39'da çıkış 0 ile bitti. Böylece 15 kapı iki aşamada geçti. Tam takım, geniş sürücü ve dayanıklılık takımları çalıştırılmadı.

## E · Hızlı program yazmak

- `tools/belge/ornek_denetle.py belgeler/kitap/17-hizli-program.md` iki örnek, iki başarılı koşum. Yanlış puan dizisi 2 yerine 3, sekiz rakam sınırı 999999999 yerine −1 verdi. İki derlenebilir bozma da çıkış 1.
- E seçimi 15 kapı. Bağlantı ve belge örnekleri geçti. Üretilen yüzey haritası henüz yenilenmediği için önkoşuldan çıkış 2. Son seçim bütün bölümlerin değişikliklerini kapsıyor.
- İlk `calistir_kitap` denemesinde `test_alistirmalar` üç çözüm bağlantısının eksik olduğunu buldu. Bölüme üç alıştırma ve `cozumler.md` içine üç çalışan çözüm eklendi. Beş yeni koşumun tamamı geçti. Kitap genelinde 13 altyapı testi, 106 koşum, 31 beklenen ret ve sıfır parça. Bağlantılar yeniden geçti.
