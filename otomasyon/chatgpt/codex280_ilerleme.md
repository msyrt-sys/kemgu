# Dalga 280 · İlk proje

31 Aralık, ARM64 Linux. Taban 0f6b91647 (h0/k121 e27680137 ve görev).
Başlangıç 02.38. Paralel ek gereği tam, geniş ve dayanıklılık takımı yok.
Elle koşumlar sinirli.sh altında, kapılar en çok -j2. Her bölümde
seçici önizlemesi için `python3 -B tools/kapi/kapi_secici.py --taban 0f6b91647`
kullanıldı. Tam takım seçilirse çalıştırma yerine bölüm kapısı koşulur.

## 1 · 02.40 · Arşiv

- `python3 -IB tests/proje280/kapi.py` 1,76 sn, 10 adım, rc 0.
  Paket244 üreticisiyle konak arşivi. Boş ev, geçici dizin, sistem
  PATH'i ve Landlock. Aynı süreç yolundan depo Makefile okuması reddedildi.
- Milisaniye ve ileti sırasıyla açma 43,68, sağlama 9,26, kurma 86,48
  (sessiz), sürüm 38,03 (1.0.0-aday1), kurulu şablonu kopyalama 19,64,
  derleme 173,12 (sessiz), çalışma 6,50 (27 ve 36), sınama yazma 6,84
  (sessiz), sınama 180,30 (İndirim geçti), genel imzayı çıkarma 6,03
  (sessiz, toplam imzası dosyada). Her başarılı adımda stderr boş.
- Bellekte tek eşleşmeli iki bozma, 2/2 kırmızı. Adedi üç yapınca
  derlenen sınama rc 1, özel işlevi çıkarınca Genel imza hatası.
  Seçici eşlenmemiş yeni dosya nedeniyle test_tumu seçti, çalıştırılmadı.

## 2 · 02.42 · Üç proje

- Aynı bölüm kapısı 3,62 sn, toplam 44 adım. Araç 3, kitaplık
  tüketicisi 19, iki modüllü sevkiyat 33 yazdı. Üç bağımsız sınama
  geçti. Üç belgenin içeriği ve modül sırası eşleşti.
- Derlenen kopyalarda çarpanı 8 yapmak 21, adedi 18 yapmak 26 verdi.
  Beklenen değerlerle ikisi de uyuşmadı. Yuvarlama payı 6 olunca
  17 üründe hâlâ 3 çıktı. Bu sessiz bozma ek havuzda yeniden sınanacak.
- Seçici henüz eşlenmemiş kapı ve envanter için test_tumu seçti.

## 3 · 02.43 · Yanlış kullanım

- 4,60 sn, retler 0,73 sn. Yedi hatalı araç girdisi, kaynak ve hedef
  için dört yanlış çağrı, dört kaynak tanısı. T040, T041, T002, T020
  için hem denetleme hem derleme çıkış 1. Son çalışan ikili korundu.
- Üç bozma üç kırmızı. Yedi basamağa izin verince 166667 yazdı.
  Mevcut kaynağı denetleyince ve tanımsız adı 0 yapınca OK döndü.
- C280-001 çift T040, C280-002 eksik yardım. Seçim yine test_tumu.

## 4 · 02.44 · Tek dosya değişikliği

- 4,96 sn. Ayrı proje kopyalarında GNU make izinden derleme sayısı,
  dosya baytları ve zamanından değişen ürünler, iki ikiliden gerçek sonuç
  alındı. Değişiklik yokken 0 çağrı (7,38 ms). Ana giriş 1 (160,52 ms,
  26), sınama girişi 1 (260,96 ms, yeni sınama iletisi), ortak modül 2
  (454,86 ms, belge de yenilendi, 34, eski beklenti çıkış 1).
- Altı ayrı tarif bozması 6/6 kırmızı, make her defasında çıkış 0.
  Programı zorla üretme, iki giriş bağımlılığını ve üç modül
  bağımlılığını tek tek silme. Seçici yine test_tumu.

## 5 · 02.46 · Çalışan kılavuz

- 5,82 sn. Kurulum dahil 48 komut, 6 üyeli paylaşım arşivi. Alıcı
  sıfırdan derledi, 33 yazdı, yalnız kendi girişini değiştirince 26.
  Belgelerde 164 dosya, 58 tarihsel/dış ad ve 40 kısa ad doğrulandı.
- Bellekte beş ayrı kılavuz bozması, 5/5 kırmızı. Komutu kaldırma
  (47), blok türünü değiştirme, belge yerine ikili koyma, 18 yerine
  19 (33), altı yerine beşe bölme (4). Seçici yine test_tumu.

## 6 · 02.47 · 60 saniyelik kapı

- `make -j1 -f tests/drivers/Makefile.drivers calistir_proje280` geçti,
  5,80 sn. Ayrı 280-proje.mk içinde, konak şemsiyesine bağlı.
  Kılavuzda tek çarpanı 8 yapınca aynı hedef rc 2, program rc 0 ve
  yanlış 21. Geri alma bayt bayt doğrulandı.

Harita, işaret ettiği dosyalar commit edildikten sonra denetlendi.
Proje 7,41 sn. 1426 canlı satır, 1084 kapı, 94 gerekçeli istisna.
Seçici 8 hedefe indi. Aralarında ilgisiz deneyleri de çağıran
calistir_surucu_konak var. Paralel ek gereği bu şemsiyeyi çalıştırmadım.

## Ek havuz · 02.48 · İlk iki tur

- Her projede üç ayrı, derlenebilir hesap bozması. İlk tur üç projede
  de 1/3, toplam 3/9. Üçü de aynı ölçüde geride.
- Aynı dokuz bozmada ikinci tur 6/9. Sıfır ürün, sıfır koli ve 18 ürün
  ile her proje birer ek hata buldu. Yeni 9/9 şartı hâlâ kırmızı.

## Üçüncü tur · 02.48

- Yedi ürün, üst sınırda 166667 koli, beşinci koliye geçen 25 ürün.
  Artık dokuz değişiklik de gerçek sınama ikilisinde çıkış 1. Her biri
  boş dizinde ayrı derlendi. Tüm olumlu örnekler geçti, kapı 8,02 sn.

## Ek denetim · 02.49

- 9 rakamını reddetmek ve programı yalnız son modüle bağımlı kılmak
  önceden sessizdi. Beş gerçek olumlu argüman ve ilk modülün değişimi
  eklendi. Aynı iki bozma artık 999999 ve koli değişiminde kırmızı.
  İki modül değişiminde yenilenen belgenin metni de karşılaştırıldı.
  Kapı 8,16 sn, beş artımlı durumda derleme sayıları 0, 1, 1, 2, 2.

## Kılavuzun son koşumu

Her adımda çıkış 0, standart hata boş. Süreye yalıtım ve kabuk
başlatma dahil. Çok satırlı yazma komutlarının ilk satırı
gösteriliyor. Arama yolunu doğrulamak için dışa aktarımın ardından
aynı kabukta yol okundu. Geçici ev yolu kısaltıldı.

| No | Komut | ms | Çıktı |
|---:|---|---:|---|
| 1 | `tar -xzf "kemgu-ilk-1.0.0-aday1-$(uname -m)-linux.tar.gz"` | 40,05 | sessiz |
| 2 | `(cd "kemgu-ilk-1.0.0-aday1-$(uname -m)-linux" && sha256sum --quiet -c SHA256SUMS)` | 16,04 | sessiz |
| 3 | `"./kemgu-ilk-1.0.0-aday1-$(uname -m)-linux/kur.sh" --hedef "$HOME/.local/kemgu"` | 61,20 | sessiz |
| 4 | `export PATH="$HOME/.local/kemgu:$PATH"` | 5,08 | $HOME/.local/kemgu:/bin:/usr/bin |
| 5 | `kemgu surum` | 62,39 | 1.0.0-aday1 |
| 6 | `cat > sablon.mk <<'YAP'` | 7,37 | sessiz |
| 7 | `mkdir arac` | 7,08 | sessiz |
| 8 | `printf '%s\n' 'moduller := koli.kem' > arac/Makefile` | 6,36 | sessiz |
| 9 | `cat sablon.mk >> arac/Makefile` | 4,15 | sessiz |
| 10 | `cat > arac/koli.kem <<'KEM'` | 9,41 | sessiz |
| 11 | `cat > arac/ana.kem <<'KEM'` | 6,02 | sessiz |
| 12 | `cat > arac/sina.kem <<'KEM'` | 5,64 | sessiz |
| 13 | `(cd arac && make -s program)` | 261,50 | sessiz |
| 14 | `./arac/program 17` | 5,49 | 3 |
| 15 | `(cd arac && make -s sina)` | 212,27 | Koli geçti |
| 16 | `(cd arac && make -s API.md)` | 11,55 | sessiz |
| 17 | `cat arac/API.md` | 7,22 | # Koli sayısı<br>koli_say(adet) 0 ile 999999 ürün için gereken altılı koli sayısını verir. |
| 18 | `mkdir kitaplik` | 7,92 | sessiz |
| 19 | `printf '%s\n' 'moduller := fiyat.kem' > kitaplik/Makefile` | 3,74 | sessiz |
| 20 | `cat sablon.mk >> kitaplik/Makefile` | 5,00 | sessiz |
| 21 | `cat > kitaplik/fiyat.kem <<'KEM'` | 5,90 | sessiz |
| 22 | `cat > kitaplik/ana.kem <<'KEM'` | 6,09 | sessiz |
| 23 | `cat > kitaplik/sina.kem <<'KEM'` | 7,49 | sessiz |
| 24 | `(cd kitaplik && make -s program)` | 255,15 | sessiz |
| 25 | `./kitaplik/program` | 6,11 | 19 |
| 26 | `(cd kitaplik && make -s sina)` | 191,20 | Fiyat geçti |
| 27 | `(cd kitaplik && make -s API.md)` | 16,24 | sessiz |
| 28 | `cat kitaplik/API.md` | 5,52 | # Gönderi ücreti<br>ucret(sayi) 0 ile 166667 koli için 5 lira taban ve koli başına 7 lira alır. |
| 29 | `mkdir sevkiyat` | 6,72 | sessiz |
| 30 | `printf '%s\n' 'moduller := koli.kem fiyat.kem' > sevkiyat/Makefile` | 4,22 | sessiz |
| 31 | `cat sablon.mk >> sevkiyat/Makefile` | 6,08 | sessiz |
| 32 | `cp arac/koli.kem kitaplik/fiyat.kem sevkiyat/` | 5,98 | sessiz |
| 33 | `cat > sevkiyat/ana.kem <<'KEM'` | 6,84 | sessiz |
| 34 | `cat > sevkiyat/sina.kem <<'KEM'` | 7,65 | sessiz |
| 35 | `(cd sevkiyat && make -s program)` | 185,76 | sessiz |
| 36 | `./sevkiyat/program` | 8,67 | 33 |
| 37 | `(cd sevkiyat && make -s sina)` | 180,16 | Sevkiyat geçti |
| 38 | `(cd sevkiyat && make -s API.md)` | 21,83 | sessiz |
| 39 | `cat sevkiyat/API.md` | 6,78 | # Koli sayısı<br>koli_say(adet) 0 ile 999999 ürün için gereken altılı koli sayısını verir.<br># Gönderi ücreti<br>ucret(sayi) 0 ile 166667 koli için 5 lira taban ve koli başına 7 lira alır. |
| 40 | `(cd sevkiyat && tar -czf ../sevkiyat.tar.gz ana.kem sina.kem koli.kem fiyat.kem Makefile API.md)` | 12,97 | sessiz |
| 41 | `mkdir alici` | 5,96 | sessiz |
| 42 | `tar -xzf sevkiyat.tar.gz -C alici` | 10,15 | sessiz |
| 43 | `(cd alici && make -s -B program sina API.md)` | 457,15 | Sevkiyat geçti |
| 44 | `./alici/program` | 5,93 | 33 |
| 45 | `cat alici/API.md` | 4,90 | # Koli sayısı<br>koli_say(adet) 0 ile 999999 ürün için gereken altılı koli sayısını verir.<br># Gönderi ücreti<br>ucret(sayi) 0 ile 166667 koli için 5 lira taban ve koli başına 7 lira alır. |
| 46 | `cat > alici/ana.kem <<'KEM'` | 5,61 | sessiz |
| 47 | `(cd alici && make -s program sina API.md)` | 231,29 | Sevkiyat geçti |
| 48 | `(cd alici && ./program)` | 4,11 | 26 |

## Kapanış · 02.49.35 itibarıyla

Her hedef ayrı olarak `/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers`
ile çağrıldı. Dosyalar build/d280 altında. İlk doğrulamada iki bayat
çıktı bulundu. Sabotaj158 envanteri ve kapı yüzey haritası için
yenilemeden önce rc 2 alındı. Diğer ilk sonuçların çıkış kodu 0.

| Hedef | Sonuç |
|---|---|
| calistir_proje280 | 8,60 sn, 48 komut, 15 ret, 5 ek doğru argüman, 5 artımlı durum, 9 bozma |
| calistir_paket263 | 31,5 sn, iki QEMU açılış ve kapanış. qemu-user yok, x86_64 Linux için ELF ve yanlış konak reddi ölçüldü |
| calistir_tutar266 | 14,34 sn, 42 bozma |
| calistir_ilkgun159 | 80 ret ve düzeltme, 6 komşu testi ve 500 değişiklik |
| calistir_basvuru260 | 15,41 sn, 3332 bağ, 52 program, 410 işlev, 16 bozma |
| calistir_kapi178 | 10 sınama ve 4 bozma |
| calistir_kapi_kapsam | 631 kalıp ve 631 giriş |
| calistir_tarif_tasinabilir | 247 dosya |
| calistir_sabotaj158 | 23 sınama, 1236 kayıt, 507 çözülemedi, 0 hata |
| calistir_uretilenler | 65 güncel, yeniden doğrulamada 0 yenileme |
| calistir_kapi_kayit | 1426 canlı satır, 1084 kapı, 94 gerekçeli istisna |
| calistir_belge_baglari | 164 belge, 58 tarihsel/dış ad, 40 kısa ad |
| calistir_chatgpt_kopru | Kart ve 323 test geçti, 75 sn |
| lint | Git boşluk, kılavuz ve envanter denetimleri geçti, 12 sn |

`python3 -B tools/sabotaj/denetle.py --yaz` yedi dolaylı aday ekledi.
Bunlar 507 çözülemeyen kayıt içinde. Kapı değişiklik öncesi eşleşme
sayısını ve yazılan baytları kendisi denetliyor. `make -j1 uretilenler_yenile`
yalnız yüzey haritasında kapı sayısını 505'ten 506'ya çıkardı.
Geniş takım kapalı olduğundan yerleşim, yaş ve kaynak farkı doğrulanmadı.
Son seçici önizlemesi Sabotaj158 dahil dokuz hedef gösterdi. İlk beş
bölümde tam takım seçimi, ardından paralel ekin kısa koşum kuralı
nedeniyle test_secili çalıştırılmadı.

C280-003 için ayrıca eksik çıktı diziniyle bir satırlık programı
denedim. Geçici dizini adlandıran hata çıktı. Üst dizini oluşturduktan
sonra aynı derleme ve program 0 ile bitti. C280-001, C280-002 ve
C280-003 önerileri belge olarak kaldı. [Sonuçlar](../../docs/drivers/codex280_bulgular.md).

02.54 · Yaklaşık 16 dakika. Altı bölüm ve iki ek tur tamamlandı.
İstenen 14 hedefin son çıkış kodu 0. Tam, geniş ve dayanıklılık takımı
koşulmadı. Dal değişmedi, birleştirme, rebase, push ve PR yok.
