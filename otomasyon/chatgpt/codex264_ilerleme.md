# Dalga 264 · HTML okuyucu

30 Aralık, 22.30 TRT. Görev 9d2e509a4, ebeveyn 520de9d51 (h0/k120).
Paralel koşum eki gereği tam, geniş ve dayanıklılık takımları yok.
Bölüm sonlarında `python3 -B tools/kapi/kapi_secici.py --taban 9d2e509a4`
ile seçim önizlendi. `make test_secili` ilk beş bölümde tam takımı,
sonrakilerde ortak ARM ve x86 gruplarını çağıracağı için çalıştırılmadı.
ARM64 Linux, seri make ve tek QEMU. Mevcut araçlar kullanıldı, ağdan kurulum yok.

### 1. Örnek küme · 22.33

masa231_boy taban ARM64 1369160 ve PC 1556088 (45 sn). ARM çekirdeği geçti (37 sn). Linux HTMLParser, 46 kitaplık + 20 el sayfası, 31 ve 79 sütun. duzen.py 66/66. Geçici tabloda gazete adı değişince Beklenen düzen değişti ile ret.

### 2. Metin düzeni · 22.35

Eski html_belge_oku yolunda 58 sayfa farklı, yeni yolda 66/66 doğru (1,9 sn). boz.py 7/7 ret (7,44 sn). Başlık 8→0, numara 50→49, hücre ayıracı 124→33, sekme 32→105, href yerine title, çapa 11→12, gizli form 65→103. masa231_boy ARM 1377104, PC 1560000.

### 3. Yerel açılış ve gezinme · 22.40

ARM64 TCG kurulu FAT, 23/23 ve PSF Giriş geçti (önbellekle 2,83 sn). İlk PSF beklentisinde h2 için h1 rengi seçilmişti. Dalga 43 ve WEB_IKI ile düzeltildi. Yerel 65537 bayt ret, 43657 bayt dizinde 516 bağlantı. Geçici ELF üzerinde altı bozma birlikte 12 ret (31,91 sn, düzen bozmaları dahil). PgDn, F3, Shift+Tab, çapaya kaydırma, geçmiş konumu, sınır iletisi. masa231_boy PC 1564216 (+8128), ARM 1373256.

### 4. Bir MiB · 22.41

CPU 19, beş koşumun en küçüğü. Açma ms ve 16 satır okuma µs olarak yazı 37,200 / 0,537, kod 38,197 / 0,349, dizin 36,640 / 0,405. 128 konum. Eski DOM sınırında dizin 14545 satır ile kırmızı (C264-001), düzeltmede 18000. Kâhin 66/66.

### 5. Bozuk ve yarım sayfa · 22.42

kes.py (2,13 sn) tohum 264 ile 5000 kesme, 2500 ek bayt bozması ve 50 × 10 sabit tanık. 6072209 harf, takılma yok. İlk tanık koşumunda hidden input sonrası 3 yerine 0, düzeltmede 3 (C264-002). Eksik ve tümü sıfır çıktı reddedildi.

### 6. Birleşik kapı · 22.43

`make -j1 -f Makefile -f tests/drivers/Makefile.drivers D84_ARM_HAZIR=1 calistir_html264`
35,88 sn, 66/66, üç 1 MiB, 5000 kesme, PSF ve ARM 23/23.
gazete.html adını tabloda bozunca aynı make rc 2 ve Beklenen düzen değişti.
Tablo geri alındı, git farkı yok. 13a81b14a sonrasında seçici 13 hedef
verdi. Sonraki bölüm sorgularında da aynı 13 hedef çıktı.

Önizlenen hedefler

    calistir_arm_masa103 calistir_arm_surucu_ssh calistir_belge_baglari calistir_belge_kapisi calistir_bm_x86_belge15 calistir_chatgpt_kopru calistir_kapi_kayit calistir_kapi_secici calistir_kullanici_metin calistir_sabotaj158 calistir_senaryo167 calistir_x86_surucu_seri calistir_yol166

### Ek tur 2 · 22.45

CPU 19, üç en yavaş iş 1 MiB kod, yazı ve dizin açılışı. Aynı çekirdekte 11 dönüşümlü tekrar, en az ms. Kod 49,839 → 26,353, yazı 65,140 → 24,121, dizin 51,797 → 27,483. Ayrıştırıcı yalnız tüketilen bölümde başvuru çözüp bir kez UTF-8 üretiyor. İlk beşli tek koşumda dizin 41,243 ms, yük dalgalandı. calistir_html264 66 sayfa, 5000 kesme ve 23 ARM senaryosu geçti. dogrula.sh T1 html, dom, bulanik, baglanti 4/4.

### Ek tur 3 · 22.48

Metin aralıkları ikinci kez kodlanmıyor. Üç sürüm CPU 19 üzerinde 11 dönüşümlü tekrar. En az açma ms, ilk → ikinci → üçüncü. Yazı 37,132 → 16,950 → 10,038. Kod 37,540 → 21,206 → 14,924. Dizin 35,252 → 20,861 → 14,136. masa231_boy ve calistir_html264 birlikte 84,65 sn. ARM 1373352 ve PC 1564280 (+8192). Düzen 66/66, 6072209 harf, PSF ve ARM 23/23.

### Ek görsel denetim · 22.50

C264-003 ilk karede bildirim eksik. Önce OK261 eksik ama PSF (88,132) ret, sonra her iki PSF kontrolü ve ARM 26/26 geçti. 46 kitaplık dosyası aynı test FAT imajında. calistir_html264 34 sn, masa231_boy 53 sn (ARM 1373352 ve PC 1564280). Geçici kay264 kodunda 128 yerine 127 konum okuyunca harf ve satır değişmedi, toplam 13443278 yerine 13338334 ile kırmızı.

### Kapanış öncesi çizim · C264-004 ve C264-005 · 22.58

İlk calistir_masa248 terminalde kırmızı (6428174 > 6200000). Görev tabanının masaüstü güncel modüllerle 6420668. Yapı alanlarını taşımak 70 komut fark etti, çıkarıldı. Çizimi tek başvuruya geçirince 5674716. ARM64 TCG ile calistir_masa248 49 sn, yedi eşik, 1000 kapanış ve 27 bozma geçti. calistir_html264 34 sn, 26/26 ve iki ekran. İlk tekrar grubunda masa261 31 sn, masa254 29 sn, x86_masa100 93 sn, calistir_chatgpt_kopru 66 sn ve kart + 323 test geçti. Ek yol166 denetiminde tabanda ve sonda iki çağrı sayısı uyumsuz. Ayrı konak programında HTML yardımcısı bağımlılığı giderildi ve dogrula.sh iki kaynakta da geçti.

### Kaydırma ölçümünün bozması · 22.59

Geçici kay264 deneyini boz.py içinde kalıcılaştırdım. Son görünüm atlandığında ölçüm denetleyicisi 973924 harf ve 14907 satır aynı kaldığı halde 13443278 → 13338334 farkını reddetti. masa231_boy 44 sn, son ELF ARM64 1369328 (+168), PC 1552032 (−4056).


### Belgeler ve son üretim kontrolleri · 23.00

`calistir_masa261` 29 sn, 48/48, 10 RGB, FAT ve ikinci açılış.
`calistir_masa254` 29 sn, 42/42 ve FAT. İkisinde de atlama yok.
`tools/kapi/uretilenler.py` ön kontrolü tek bayat türev olarak
`belgeler/KAPI_YUZEY_HARITASI.md` bildirdi. Sabotaj aracı ayrıca
`docs/drivers/codex158_envanter.tsv` için yenileme istedi.

Belge envanteri kök ve belgeler altındaki Markdown dosyalarına ait.
Bu kümede yeni yol yok. Bu nedenle codex264_belgeler.tsv yalnız başlık
içeriyor. Yeni ölçümler ve beş küçük örnek
[bulgu raporunda](../../docs/drivers/codex264_bulgular.md).

### Kapanış · 23.02

`/home/msyrt/sinirli.sh` altında `make -j1 -f Makefile -f tests/drivers/Makefile.drivers D84_ARM_HAZIR=1`
ile, daha önce hazırlanan ARM çekirdeğiyle tek tek koşuldu.
Aşağıdaki 15 hedefin her birinde son dönüş kodu 0, atlama 0.

| Hedef | Saniye | Son denetim |
|---|---:|---|
| calistir_html264 | 7 | Önbellekle 66 belge, üç 1 MiB, 5000 kesme, 26 ARM64 senaryosu, iki PSF |
| calistir_masa261 | 29 | 48/48, 10 RGB, kalıcılık |
| calistir_masa254 | 29 | 42/42, FAT |
| calistir_masa248 | 49 | 7 ölçüm, 1000 açma ve kapama, 27 bozma |
| calistir_x86_masa100 | 65 | x86_64 masaüstü, dosya, ayar, izleyici |
| calistir_chatgpt_kopru | 66 | Kart ve 323 test |
| masa231_boy | 44 | ARM64 1369328, x86_64 1552032 bayt |
| calistir_sabotaj158 | 2 | 1176 kayıt, 447 çözülemedi, 0 hata |
| calistir_kapi_kayit | 4 | 1359 canlı satır, 1070 farklı kapı |
| calistir_kapi178 | 3 | Harita ve dört bozma |
| calistir_kapi_kapsam | 1 | 631 kalıp, 631 giriş |
| calistir_uretilenler | 5 | 65 güncel, 0 yenileme |
| calistir_belge_baglari | 2 | 163 belge |
| calistir_tarif_tasinabilir | <1 | 233 dosya |
| lint | 8 | Uyarı yok |

`tests/html264/boz.py` son koşumda iki kesme bozmasını, kaydırmayı ve
yedi düzen bozmasını yakaladı. Altı gezinme bozması tek geçici ELF ile
26 senaryonun 14'ünü kırmızıya çevirdi. Temiz ELF ile 26/26 geçti.
Sabotaj158 statik taraması bu dalgada dört dolaylı değişimin hedefini
çözemedi. Üçü bu bozma programında, biri iki ekran beklemesinde.
Geniş takım kaydı olmadığı için yaş karşılaştırması yapılamadı.

Zorunlu liste dışındaki `calistir_yol166` dönüş kodu 2.
Tabanda aynı ret var. Ayrıntı ve düzeltme önerisi C264-004'te.
Üretilen iki dosya en sonda yalnız araçlarıyla bir kez yenilendi.
`git diff --check 9d2e509a4` ve görev kapsamı denetimi 27 dosyada geçti.
