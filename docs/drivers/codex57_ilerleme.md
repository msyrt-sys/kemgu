# Dalga 57 ilerleme kaydı

18 Aralık 2026, Spark, TSİ. Başlangıç 13.10. Ölçüm günlükleri yerel
`build/d57/` altında. Görev dosyasındaki 15 bölüm ve üç ek iş izleniyor.
Dalga 56 kayıtları tarihsel başvuru olarak korundu.

## 1. Başlangıç ölçümü · 13.14

[Ölçüm](dalga57_kapsam.md) iki araçta 192/384. İlk denemede eksik
bm_x86 nesneleri saptandı, oluşturulup yeniden koşuldu (once2.log).
Köprü 236 test, qtest iki araçta geçti. Self-host satırı çıkarılınca
rapor AssertionError ile durdu (m1.log). İlk engeller 18 yapı tanımı,
12 insertvalue ve 11 yetki tahsisi. Yapılardaki kesirli alanlar ilk hedef.

## 2. Kesirli sayılar · 13.20

İki araçla x86 ve ARM64 üzerinde 7 yeni program geçti (fp, fparm,
fparms). İşlem paketi SSE2 ve ARM FP kullanıyor. Dilim başına FXSAVE64
ve FXRSTOR64, 500.000 adımlı kesirli döngü. 10.205 ondalık örnekte
hem kısa hem dönüşlü biçim, 4.096 mantis denendi. x86 üzerinde doğrudan
IR 15 çalışma ve 16 ret, eski korpuslar 12 + 40 olumlu, 36 panik
(fpiro, fpreg). Önceki float retleri olumlu örneklere taşındı.
Çarpma yerine toplama iki konukta da 42 yerine 13 verdi (m2).
Kısa yazdırma doğrudan IR ile sınandı. Kaynakta kesirli_metin kullanılıyor.

## 3. İşlev değerleri · 13.32

İki araçta x86 15 program, ARM64 sekiz yeni program, x86 44 panik,
15 doğrudan IR ve 22 ret geçti (cl3, cla3, clneg2). F5 ret satırı
iki QMP ekranında doğrulandı (clf5). Ortam adını bir bayt kaydırmak
iki konuğun da 52 döndüren kapanışı derleme aşamasında reddetmesine
yol açtı (m3). cg_kapanis_golge ve cg_ciplak_islev_degeri ayrıca görev
başlatma gerektiriyor. Görevler kapsam ölçümünde reddedilmeye devam ediyor.
Dalga 18'in sekiz ortak kapısı ilk koşuda geçti (ilk18). Bu koşu sırasında
değişen x86 çekirdeği ayrıca tam takımda denetlenecek.

## 4. Kalan sık engeller · 13.38

İşlev değerleriyle 238/384, bu bölümde ilk taramada 253/384, sıfır
kayıp (clolc ve d4olc). Artık 352 IR da konuğa veriliyor. Mevcut i1,
ptr ve toplam dönüşlerine yeni türler eklendi. Standart 16 baytlık
yetki için oluşturma ve iptal, tek süreçli kanal ve dar işlemler
sınandı. İki araçta x86 22 program, ARM64 yedi yeni program ve x86
15 IR, 28 ret geçti (dort, dortarm, d4neg). AND yerine OR iki araçta
42 yerine 48 verdi (m4). x86 boy ölçümü ve akış çağrısıyla 131.073
bayt aynı ELF'i verdi. Hatalı son ve 2 MiB üstü retlerinde dosya yok.
C56-003 açık. Yorum satırları çıkarılmış eşdeğer birim ve tam IR
deneyleri ayrı kaydedildi (d4oz2, d4oz3). ARM aktarımı ayrı ele alınacak.

## 5. Açık ret ve dosya bütünlüğü · 13.42

C ve self için 15 çalıştırma, 42 ret (e5). FAT kökünde her reddin
kendi çıktı adı denetlendi. ARM64 KVM'de üç olumlu, 14 ortak ret
ve dört hedef reddi (a5). Sıralı eşitlik yerine sırasız eşitliği kabul
eden değişiklikte fpkars iki araçta yanlışlıkla ELF üretti, kâhin
ikisini de yakaladı (m5). Boru kapısına 22 program eklendi.
Son tarama 253/384, %65,89. Boyut nedeniyle atlanan girdi kalmadı.

## 5. Kapı haritaları · 13.47

İlk tam takımda iki harita eskimişti. Araçlarla yeniden üretildi.
calistir_kapi_yuzey ve calistir_kapi_secici ayrı geçti (kapi5).
1.974 izlenen .kem, drivers/duzenle için 114 tüketici.

## 5. Kılavuz dizini · 14.06

İlk tam takım (takim5, 13.42–14.05, 1.437 sn, çıkış 2) iki harita
ve belge15'te durdu. Kılavuzun gömülü dizini Markdown'dan yeniden
üretildi. 111 konu denetimi geçti. Boru kapısında iki derleyicinin
her biriyle 12 + 41 + 22 program çalıştı.

## Ara tam takım 5 · 14.29

Spark bd9f3f47, 14.06–14.29. Yerel
`make -k -j10 --output-sync=target test_tumu_olcum` (takim5b) çıkış 0,
1.413 sn, 264 kapı, 18 ATLANDI satırı. Geçici dizin 0 → 0.
APIC ve çocuk süreç şemsiye bütçesi uyarıları var. Derleme tavanları
değişmedi. İlk koşudaki üç üretilmiş dosya denetimi de geçti.

## 6. x86-64 öz derleme · 14.32

IrOkur 41 alanlı. Kayıt başına 64 alan, 65. alana açık ret. İki
araçta 16 olumlu + 43 ret, sınırı 32'ye çekince alan64 bozuldu
(ir6, m6). Konakta üretilen 596.498 ve 596.497 bayt IR, konukta
21.111 ofsetinde `@kem_bump = internal global i64 0` ile durdu.
Girdi FAT'ta değişmedi, ELF₁ yok. ELF₂ ve ELF₃ üretilemedi. 274 işlev,
6 yazılabilir küresel, 7 asm, main yok. Alt birim iki araçta 42
(oz6b). Bu deney sabit nokta göstermiyor.

## 7. ARM64 öz derleme · 14.34

KVM'de C/self tam IR 523.379/523.378 bayt. İlk ret 20.520 ofsetinde
aynı kem_bump tanımı, QMP'de ELF başlığı sıfır (a7b). 720.896 baytlık
kontrol kısa kontrolle aynı ELF'i verdi ve 42 döndürdü. Bir bayt fazlası
ve 64 KiB sonrası bozuk satır reddedildi. Sınırı dışlayıcı yapınca
iki araçta tam kapasite testi bozuldu (m7). Normal boyla kesir, kapanış
ve 19 ret geçti (a7reg). ELF₁, ELF₂ ve ELF₃ yok.

## 8. Öz derleme denemesinin maliyeti · 14.36

[Ölçüm](dalga57_olcum.md) üçer örnek, iki mimari ve iki araç.
Konukta ret süresi ölçüldü. Konaktaki nesne üretimiyle bir hız
oranı verilmedi (x8, a8). Bir eksik örnek, sıfır süre, düşük ve aşırı
bellek mutasyonlarının 16'sı da yakalandı (m8).

## 9. Yazmaçlar ve sabit katlama · 14.46

Korpus 12+41+23 program ve 3 ret, Dalga 54 ELF, 19 doğrudan IR,
43 ret, 44 panik ve bölge sınamaları iki araçta geçti. ARM64'te
121'er vaka ve hedef/biçim retleri. XOR yerine OR, 42 yerine 63
döndürdü (m9). [Bağımsız ölçüm](dalga57_yazmac.md) RAX'a göre
%52,27 ve %57,50 süre azalması (y9tek). Kabul 253/384 (sonra).
Ön uç tanı farkı üç tekrarda da gözlendi (oz9tek1–3). Aynı kaynakla
iki ön uçta aynı tahsis paniği (oz9c). C56-003 açık. İki mimaride
öz derleme ilk engeli değişmedi (oz9c, armoz9).

## 10. Kapsam ve karşılaştırma · 14.46

[Kapsam](dalga57_kapsam.md) 192 → 253. Tüm kaynaklarda %65,89,
ön uçtan geçenlerde %71,88. 61 yeni, sıfır kayıp. Eski günlüğü
sonuç olarak vermek eşiğe, cg1_aritmetik kabulünü iki kayıtta da
silmek kayıp denetimine takıldı. [Öz derleme](dalga57_olcum.md) iki
mimaride de kem_bump tanımında kaldı. [Süreler](dalga57_yazmac.md)
yalnız örnek programın ölçümüdür.

## Ara tam takım 10 · 15.09

Spark 8ca23e6b, 14.46–15.09. Yerel
`make -k -j10 --output-sync=target test_tumu_olcum` (takim10)
çıkış 0, 1.367 sn, 264 kapı ve 18 ATLANDI satırı. Geçici dizin 0 → 0.
Boru içinde Dalga 57 korpusu iki araçta 23 program. APIC ve çocuk
süreç şemsiye bütçesi uyarıları sürdü.

## 11. F5 örnekleri · 15.14

İki kurulum ve on F5 örneği, QMP piksel ve FAT denetimi geçti
(e11b). Dosya seçimi FAT sırasını izliyor. Kaynakları koruma ve
olmayan klasör reddi de geçti (k11). 3.75 yerine 3.76 bekleyince
iki araçta da hücre bulunamadı (m11b). [Kesir](dalga56_ekranlar/11_kesir.png)
ve [lambda](dalga56_ekranlar/11_lambda.png) ekranları yalnız belgedir.

## 12. Açık bulgular · 15.17

[Devredenler](codex56_bulgular.md) C56-001, C56-002, C56-003 ve
C53-002 açık. Konak düz metin kontrolü ve iki küçük tekrar, QEMU
dalga51-acpi ve dalga54-olcum geçti (b12, s12). Eksik tur, sıfır
pay ve %1,01 pay iki araçta reddedildi (m12). Fiziksel aygıt yok.

## 13. Yük taraması · 15.39

Spark, seçili kapı başına bir tur, ayrık iki CPU ve iki TCG yük konuğu.
`yuk-taramasi` sonuçları (y13-CPU). Süre duvar saatidir.

| Kapı | CPU | QEMU | Yük | sn |
|---|---|---:|---:|---:|
| bm_x86_smp_surec_boru | 1–2 | 14 | %100 | 227,1 |
| bm_x86_belge15 | 3–4 | 4 | %100 | 186,1 |
| bm_x86_boru | 5–6 | 22 | %100 | 563,3 |
| bm_x86_duzenle | 7–8 | 20 | %100 | 282,4 |
| kem_os_arm_ag | 9–10 | 794 | %99,7 | 710,3 |

Aynı yük yordamlarıyla 11–12 IR ve bölge, 13–14 sınır, 15–16 F5,
17–18 örnekler iki araçta da geçti. Doluluk en az %99,9.
Kılavuzda ilk tur ve üç ayrı tekrar `kilavuz ara pencere` için 15 sn
sınırında kaldı. Her baytta uzunluğu tekrar hesaplayan yolu kaldırıp
mevcut UTF-8 akış aramasına geçince belge15 yeşil. Süre değişmedi.
İki kaydı birleştiren arama reddedildi. Son kökü dışlayan mutasyon
iki araçta da yakalandı (kok13). Beş taramada eksik iz ve %60 doluluk
reddedildi (m13). Derleme tavanları geçti (tavan13), kapsam raporu
yeniden üretildi ve birebir aynı kaldı (son13).

## 14. Konuk araç zinciri · 15.40

[Durum ve yol haritası](dalga57_oz_barindirma.md). Dört tam birim
yeniden oluşturuldu (rapor14). x86-64 için 275, ARM64 için 198 işlev.
Her birinde _start adını main yapan mutasyon reddedildi. Konuk ret
ofsetleri ve boylar 9. bölümle aynı.

## 15. Teslim denetimi · 15.41

[Bulgu kaydı](codex57_bulgular.md). İlk lint görev dosyasını tanımadı.
Önceki görevlerle aynı denetimde değişmez 40017f39 kaydı eklendi.
`make -f tests/drivers/Makefile.drivers lint` geçti. Yedi yasak örnek
yol kapsam denetiminden geçmedi. Görev dosyası aynen duruyor.

## Ara tam takım 15 · 16.27

Spark 76aee385. Aynı commit'te iki ardışık yerel
`make -k -j10 --output-sync=target test_tumu_olcum` koşusu.
15.41–16.04 (takim15a, 1.383 sn) ve 16.04–16.26 (takim15b,
1.360 sn) çıkış 0. Her biri 264 kapı, 18 ATLANDI satırı ve geçici
dizin 0 → 0. İkisinde APIC ve çocuk süreç şemsiye bütçesi uyarısı,
ikincide drf_test 0,027 sn (geçmiş medyan 0,018 sn). PR ek havuzdan
sonra mevcut daldan taslak olarak açılacak.

## Ek 1. Tek komut · 16.31

`kemgu derle x.kem` için iki araçta 3.75 ve çıkış 42, beş olumsuz
koşul, kaynak ve mevcut hedef koruma, FAT ve ELF kontrolü (ek1q).
Geçici dosyayı silmeyen sürümde iki diskte de x.ll yakalandı (mek1).
Ön uç eski kipleri, kullanım ve örnekler geçti (ek1k). Kılavuz ve
yardım üretildi. Test boru kapısına da bağlı.

## Ek 2. F5 hata konumu · 16.32

Dalga 56'da tamamlanmıştı. İki araçta [tanı](dalga56_ekranlar/17_tani.png),
ilk hataya atlama, sonuç ekranı, Shift+F5 ve ret geçti (ek2).
Beklenen imleci bir sütun sağa kaydırınca her iki QMP kâhini de
hücre uyuşmazlığını saptadı (mek2). İkinci bir atlama yolu eklenmedi.

## Ek 3. Simge tablosu ve panik tanısı · 17.06

x86-64 için `kemgu derle --ayikla x.kem` ve `ir --ayikla x.ll x.elf`.
İlk sıfıra bölmede main görünüyordu. Ön ucun doğrudan panik çağrılarında
da işlev adını kaydedince üç hesap ve yardımcıdan dönen bir main
doğrulandı. İki ret, FAT ve llvm-nm denetimi geçti. İşlev adresini
bir bayt kaydıran mutasyon yakalandı. Normal kipin panik tanıları
korundu. Yardım, kılavuz, haritalar ve lint geçti (fkem, kson, lintson).

Eşzamanlı koşularda konakta panik üretmesi beklenen programlar 5 sn
sınırına takıldı. Sınırı değiştirmeden ayrı ayrı üç kez iki araçta da
geçti (ayikla5–7, mek3c1–3, sinirson1–3, armsonk1–3). x86-64'te
44 panik, 19 IR ve 43 ret, ARM64'te 121 vaka ve 19 biçim/hedef
reddi. Kapsam tablosu birebir aynı (son56kapsam). Son [süreler](dalga57_yazmac.md)
ve [öz derleme](dalga57_olcum.md) yenilendi (yson, son56oz_konuk,
armfinal, f14). Kendi tam IR'ında iki hedef yine kem_bump'ta kaldı.

## Ek havuz sonrası iki tam takım · 17.53

Spark d78a8089, her koşudan önce geçici dizinler temizlendi.
`make -k -j10 --output-sync=target test_tumu_olcum` ardışık iki kez
çıkış 0 verdi. 17.06–17.30 (takimson1, 1.445 sn) ve 17.30–17.53
(takimson2, 1.364 sn). Her koşuda 264 kapı, ATLANDI geçen 18 satır,
geçici dizin 0 → 0. İki pakette de boru kapısı tek komutla 42
dönüşünü ve beş reddi doğruladı.

İki koşuda ARM ağ, x86 boru ve çekirdek önbellek süre bütçeleri
ile APIC ve çocuk süreç şemsiye bütçeleri aşıldı. İlkinde ayrıca
v1_tam şemsiye uyarısı görüldü. İlk turdaki beş süre gerilemesi
(gezgin salt, ramdisk, kaynak editör 1 ve 6, kaynak çocuk 6)
ikinci turda tekrarlanmadı. İkinci turda drf_test 0,027 sn,
geçmiş medyan 0,018 sn. Tavanlar değiştirilmedi.

Son denetimde 56 yol görev kapsamı içinde. Bunlardan biri önceki
40017f39 commit'ine ait değişmeyen görev metni. SSH kimliği oluşturan
eski hedefleri çalıştırmamak için sürücü testleri ayrı seçildi.
