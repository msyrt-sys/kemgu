# Dalga 55 ilerleme kaydı

Spark, aarch64, yerel x86_64 TCG. Başlangıç 18 Aralık 2026 03.47 TSİ.
Günlükler bu çalışma ağacının build/d55 dizinindedir. Mutasyonlar
geri alındı. ELF önbelleğinin anahtarı birleşik kaynağı içerir.

## 1. IR ve denetim akışı

Dalga 54 tabanı iki derleyiciyle 3 doğru dönüş, 3 ret (base.log).
İşlev, sekiz parametre, yerel, dallar, eşzamanlı phi, tam32/tam64,
karşılaştırma, dönüşüm, bölüm/kalan ve sıfır paniği eklendi.
dalga54-elf ve dalga55-ir iki derleyicide geçti (1.log). İkinci
kapıda 6 çalışma ve 2 ret var. Kalanı bölümle değiştirmek iki
konukta da EBOB sonucunu 42'den 66'ya çevirdi (m1.log). 03.53.

## 2. Kullanıcı çalışma zamanı

Yazma ve çıkış çağrıları ELF içinde çözülüyor. Sabit UTF-8 metin,
satır sonu, işaretli tamsayı ve hata akışı destekleniyor. Ret tanısında
konum ve IR satırı var. Yazma yalnız başarılı bağlamadan sonra başlar.
dalga54-elf ve dalga55-ir iki derleyicide geçti (2.log). Sayılardan
sonra satır sonunu kaldırmak her iki konukta -23 ile 0'ı birleştirdi,
bayt karşılaştırması reddetti (m2.log). 03.55.

## 3. Bağımsız korpus

dalga55-korpus, iki derleyicide 12 program ve 2 ret geçti. Konak
build/codegen --llvm + clang -O0 ile çalışma sonucunu hesaplar.
Konuk kaynaklardan başlayarak üç süreci başlatır. FAT üzerindeki
IR, stdout ve ELF yapısı ayrıca sınanır. İlk koşuda süreç eşlemesi
normal dosyayı reddetti (3.log), boru üzerinden aktarım geçti (3b.log).
Dönüş koduna bir eklemek iki turda 42 yerine 43 verdi (m3.log).
Tam takımın boru kapısına bağlandı. Kapsam haritası 1.968 kaynak,
köprü 236 test ve qtest geçti. 03.57.

## 4. Ölçüm

[Tablo ve yöntem](dalga55_olcum.md). İki konukta derleme 150–200 ms,
çalışma 20–30 ms. 3b.log üzerinden 12 satır üretildi. Bir ölçümü
silmek ve tek ELF boyunu bir artırmak ayrı ayrı reddedildi
(m4eksik.log ve m4boy.log). 03.58.

## 5. Düzenleyici F5

Kayıtlı kaynağın F7 denetiminden sonra geçici dizinde LLVM ve ELF
üretilir. Çıktı ve dönüş kodu panelde görünür. Küçük pencerede
üçüncü satırdaki IR hatası görünmüyordu. İlgili satır öne alındı.
İki derleyicide QMP piksel karşılaştırması, tanıdan imlece geçiş,
kirli dosya ve float reddi geçti (f5b-*.log). F5'i yalnız F7'ye
yönlendirmek Sonuç satırını kaybettirdi (m5.log). Kılavuz ve yardım
yeniden üretildi. [Ekran](dalga55_ekranlar/05_f5.png). 04.02.

Tekil boru koşumu korpus sırasında SIGTERM aldı (143), başarı
sayılmadı. Birleşik kapı aşağıdaki tam takımda yeniden sınanacak.

## Ara tam takım 5

Spark 41d810bf, 04.02–04.24. `make -k -j10 --output-sync=target test_tumu_olcum`
çıkış 0, 22 dk 16 sn, zaman raporunda 265 kapı. Büyük harfli ATLANDI
izi 18, geçici dizin 0 → 0. Boru iki derleyicide tam korpusla geçti.
APIC, çok süreç çocuk ve v1 tam için toplam süre bütçesi uyarısı
vardı. Kayıtlar takim-5.log ve 5-zaman_raporu.txt.

## 6. Örnekler

Kare, EBOB, faktöriyel, Fibonacci ve toplam örnekleri iki defa
kuruldu. F5 ile her biri iki derleyicide de beklenen sonucu verdi.
QMP doğrulaması dar pencerede son dosyaya kaydırır. FAT açıklamaları
ve dalga52-token ile kullanıcı dosyasının korunması geçti (6b-*,
6token). EBOB girdisi 30 yerine 28 olunca 6 pikseli bulunamadı
(m6.log). [Fibonacci](dalga55_ekranlar/06_fib.png). 04.28.

## 7. cAVS ve HDA

dalga44-hda tabanı iki derleyicide çıkış, çift yön, kodeksiz ve
aygıtsız açılışı geçti. Intel 06c8 için 040100 ve 040380 DSP
sınıfları atlanıyor. 040300 mevcut süre bekçili HDA yolunda.
dalga55-cavs, QEMU ICH9'un yalnız kimlik ve sınıf okumalarını
değiştiriyor. İki derleyicide QMP bağlanma değeri, ESP ve veri
raporları, HDA kodek ve çıkış yolu 3 → 2 doğrulandı. Kodek kaydını
önce yanlışlıkla seride aradım, doğru kaynak donanım raporu
(7b-*). DSP'yi HDA'ya bağlamak 0 yerine 97 verdi (m7.log).
PCI saf testi de geçti. Gerçek DSP ve kodek sınanmadı. 04.31.

## 8. xHCI

[Kimlik, devralma ve güç riskleri](../../belgeler/G6_Mini_Donanim.md).
Yerel pci.ids Intel 06ed kaydını doğruladı. dalga55-usb iki
derleyici ve iki QEMU modelinde 8 kök, 2 bağlı, 8 PP açık, USBLEGSUP
yok (8.log). PP'yi resetten çıkarmak saf testte portsc hatası verdi.
QMP örneğinde PP'yi silmek iki turda reddedildi (m8 ve m8q).
Gerçek G6 firmware devri ve güç durumu açık. 04.32.

## 9. İlk açılış için risk özeti

Ses, USB, ağ ve ekran yolları ayrıntılı donanım raporunda ve ESP
okuyucusunda yer alıyor. Deneysel I219-LM ayrıca işaretli.
dalga54-g6, dalga55-cavs ve dalga55-usb iki derleyicide geçti (9.log).
Eski rapor kabul edildi. Eksik, yinelenen ve denetim karakterli
özetler reddedildi. Alan sırasını ve sayısını denetlememek ilk bozuk
özeti geçirdiği için test kırmızı oldu (m9.log). 04.35.

## 10. ARM64 fizibilitesi

[Karar ve ölçüm](dalga55_arm64.md). calistir_kem_os_arm geçti.
Model B KVM iki derleyicide yedi IR ve iki ret doğruladı. Giriş
kopyasında hedefi x86_64 yapmak ilk IR karşılaştırmasında reddedildi
(10-*, m10). ARM64 ELF üretimi uygulanmadı. 04.36.

## Ara tam takım 10

Spark 4dacc445, 04.36–04.58. `make -k -j10 --output-sync=target test_tumu_olcum`
çıkış 0, 21 dk 56 sn, 264 kapı, 18 ATLANDI izi, geçici dizin 0 → 0.
APIC ve çok süreç çocuk için toplam süre uyarıları, runtime link
testinde 3 ms → 4 ms uyarısı var. Kayıtlar takim-10.log ve
10-zaman_raporu.txt.

## 11. Kılavuz

Konuk araçlarının kurulumu, F5, komutla kalıcı ELF üretimi ve G6
riskleri eklendi. Kılavuz dizini 111 konu, örnek kapısı 200 örnek,
520 satır ve 161 kâhin geçti. Belgelenen ir.elf üretimi 42.880 B.
Yalnız Markdown'da F5 açıklamasını bozmak bayat dizin hatası
verdi (m11.log). Geri alma sonrası dizin geçti. 04.59.

## 12. Performans

[Tablo](dalga55_olcum.md) üç açılışın medyanıyla yenilendi.
12-1, 12-2 ve 12-3 günlüklerinde iki derleyicide toplam 72 doğru
çalışma, 12 ret. Derleme 160–200 ms, çalışma 20–30 ms, ELF
4.246–4.698 B. Bir turun Fibonacci ELF boyunu bir artırmak medyan
hesabından önce reddedildi (m12.log). 05.01.

## 13. Dalga 54 bulguları

[Ölçüm sonuçları](codex55_bulgular.md). İki derleyicide dalga53-llvm,
dalga51-acpi ve dalga54-olcum geçti. Sağlam SSDT yerine bozuk
sağlandığında pozitif C1 ve PSS denetimi reddetti (m13.log).
MWAIT ve toplam açılışta %1 hedefi açık. 05.12.

## 14. Seçili yük taraması

05.12–05.17. Spark, kapı başına bir tur, ayrı işlemci çiftlerinde
ikişer sürekli TCG yük konuğu. Tümünde çıkış 0, doluluk %99,7–100.
`yuk-taramasi --tur 1` ile boru (CPU 5–6, 18 QEMU), düzenleyici
(7–8, 20 QEMU), donanım (9–10, 4 QEMU) geçti. Üç kaydın her
birinde QEMU izlerini kaldırma ve doluluğu %60 bildirme reddedildi.

Ek sürücü hedefleri aynı dalga48_yuk.yuk_konuklari ve kapi_kos
ile çalıştı. CPU 11–12 üzerinde dalga55-ir ve dalga55-usb,
13–14 üzerinde dalga55-cavs, 15–16 üzerinde dalga55-f5, 17–18
üzerinde dalga55-ornek geçti. İki derleyicinin ayrı sonuç
satırları denetlendi. Kayıtlar 14-*.log ve yuk-*/make.log.

## 15. Öz barındırma

[Alt küme ve sınırlar](dalga55_oz_barindirma.md) yazıldı.
İmza incelemesinde C55-001 bulundu ve giderildi. Çağrı türünü
ve parametre sayısını bozan IR ilk olarak iki araçta da kabul
edildi (m15.log). Düzeltmeden sonra dalga54-elf, dalga55-ir
(8 çalışma, 3 ret), dalga55-korpus (12 program, 2 ret) geçti.
İki derleyici aynı sonucu verdi (15.log). 05.35.

## Ara tam takım 15

Spark bf08e3d0, 05.35–05.56. `make -k -j10 --output-sync=target test_tumu_olcum`
çıkış 0, 21 dk 44 sn, 264 kapı, 18 ATLANDI izi, geçici dizin 0 → 0.
APIC ve çok süreç çocuk için toplam süre uyarıları görüldü.
İki korpus turu da geçti. Kayıtlar takim-15.log ve 15-zaman_raporu.txt.

## 16. Karşılaştırmalı ilk açılış

[İki modelin kontrol listesi](../../belgeler/KEMGU_OS_Gercek_Donanim_Kilavuzu.md#mini-masaüstünde-ilk-deneme)
dört risk satırıyla güncellendi. dalga54-model, dalga55-cavs ve
dalga55-usb iki derleyicide geçti (16.log). Alan adları kabukla,
aday kimlikler donanım tablosuyla karşılaştırıldı. G6 xHCI kimliğini
M900 değeriyle değiştirme reddedildi (m16.log). 06.08.

## 17. Ardışık tam takımlar

Spark, 0a4db86e. Her koşudan önce temizlik, ardından yerel
`make -k -j10 --output-sync=target test_tumu_olcum`.

| Kayıt | TSİ | Duvar | Kapı | ATLANDI izi | Çıkış |
| --- | --- | --- | ---: | ---: | ---: |
| takim-17a.log | 06.08–06.29 | 21 dk 27 sn | 264 | 18 | 0 |
| takim-17b.log | 06.29–06.51 | 21 dk 27 sn | 264 | 18 | 0 |

Her iki kapı listesi aynı. TSV'de şemsiye ve önbellek durumları
ayrı. Bir kapıyı düşürmek veya çıkış kodunu 1 yapmak reddedildi.
APIC ve çok süreç çocuk toplam süre uyarıları sürüyor. Yeni geçici
dizin yok. Ek havuz sonrasında taslak PR açılacak.

## Ek 1. Sabit katlama ve ölü kod eleme

İki araçta 13 çalışma ve 3 ret (ek1.log). Kullanılmayan sıfıra
bölme yine 134, taşma ve geri kenarlı phi beklenen sonucu verdi.
Katlamayı ve elemeyi ayrı kapatmak boy denetimini iki araçta
da bozdu (me1.log, me1b.log). Tasarruf 18 ve 17 bayt.
[Ölçüm tablosu](dalga55_olcum.md) iyileştirmelerden sonra üç
açılışla yenilendi (e1-1, e1-2, e1-3.log). 06.56.

## Ek 2. F5 süre ve bellek

İlk örnekte çocuk, liste okunmadan önce bitebildi. Ayrıntılı süreç
listesinin isteğe bağlı 9. biti, beklenmemiş bitmiş çocuk için de
giriş adresinden sabit tahsis boyunu verir. Eski kip canlı blokları
göstermeye devam eder. Sayfa tabloları dahil 14.376 KiB, başlangıçtan
bekleme sonuna kadar 10 ms çözünürlüklü süre. İki araçta QMP hücreleri
ve olumsuz yollar geçti (e2b-*). Çerçeve boyunu yarıya indirmek
piksel denetiminde reddedildi (me2.log). Kılavuz ve dizin geçti.
[Ekran](dalga55_ekranlar/19_olcum.png). 07.00.

## Ek 3. Masaüstü uygulama kısayolu

Shift+F5 tek kalıcı uygulamayı /ev/f5uyg.elf olarak derler. F5 ELF
simgesi terminal açar. Aynı hedefin üzerine yazılmaz. Kılavuz,
yardım ve dizin güncel. Ekran denetimi terminal renklerini ve önceki
oturumdan geri gelen pencereleri hesaba katıyor. İki araçta çift
tıklama, Sonuç ve 49, ikinci eklemenin reddi, FAT'ta ELF ve ikinci
açılışta simge geçti (e3d-*). Hedefi eksik dosyayla değiştirmek
terminal çıktı denetiminde reddedildi (me3.log).
[Ekran](dalga55_ekranlar/20_simge.png). 07.06.

## Eklerden sonra teslim denetimi

Spark bb1c2779, her seferinde temizlikten sonra
`make -k -j10 --output-sync=target test_tumu_olcum`.

| Kayıt | TSİ | Duvar | Kapı | ATLANDI izi | Çıkış |
| --- | --- | --- | ---: | ---: | ---: |
| takim-sona.log | 07.06–07.27 | 21 dk 45 sn | 264 | 18 | 0 |
| takim-sonb.log | 07.27–07.49 | 21 dk 29 sn | 264 | 18 | 0 |

İki koşuda da yeni geçici dizin yok. Kapı adları aynı. Eksik kapı
ve yanlış çıkış kodu reddedildi. [Süre uyarıları ve açık bulgular](codex55_bulgular.md).
İlk lint, Dalga 43 kapsam listesinde yeni görev kaydı bulunmadığını
gösterdi. Son iki takımdan sonra yalnız raporlar ve kapsam aracının
görev tablosu güncellendi. Görev dosyası c4f44e06 ile aynı. Yanlış
commit ile denetleme reddedildi (mpin.log). Son
`make -f tests/drivers/Makefile.drivers lint` uyarısız geçti
(lint-son.log). `git diff --check origin/main` temiz. 40 yolun
biri değişmeden kalan görev dosyası. Toplu test-drivers, kapsam dışı
eski kimlik hedeflerini de çağırdığı için ilgili alt hedefler seçildi.

## Özet

18 Aralık 03.47–07.55 TSİ, yaklaşık 4 sa 8 dk. 17 bölüm ve 3 ek
tamamlandı. Yedi yerel tam takım geçti. Altı yeni sürücü hedefi,
12 program ve 2 ret içeren korpus, ayrıca 13 çalışma ve 3 ret içeren
IR sınaması var. 30 farklı mutasyon denetlendi. Bölüm 1–16 ve eklerde
21 ayrı günlük, yükte 6 kayıt bozulması, takımda 2 kayıt bozulması
ve lint için 1 yanlış görev kimliği. Kayıt mutasyonlarının tekrarları
yeniden sayılmadı. C55-001 kapandı. Fiziksel ölçüm ve C1 MWAIT açık.
