# Dalga 200 ilerleme

30 Aralık 2026, codex/dalga200. Taban codex/dalga197 (2253ceebc), görev d6d9b6917.
Saatler TSİ. Tek QEMU ve en çok iki make işi. Paralel koşum ekine göre
tam, geniş ve dayanıklılık takımları entegrasyona bırakıldı.

## 1. Harita

01.39–01.46. Önce 186, 193 ve 197 kâhinleri ve ölçüm kuralları okundu.
Üçer tur KVM, TCG ve Linux. On iki ayrı pencere, borudan türetilen geçiş
ve istem ölçüldü. Dört görüntü özeti üç ortamda Python hesabına eşit.
İlk PC deneyi sanal kart olmadan 31 döndü. E1000 ile dışa kapalı kullanıcı
ağı kuruldu, çift yalnız 127.0.0.1 UDP kullanır. Kaydırmayı bir satırdan
dörde çıkarınca 1386339448 → 1637519494 ile eski resimden ayrıldı.

Kendi kapısı ARM ve x86 TCG'de 12'şer pencere ve 4'er resimle geçti
(hazır ARM imajıyla 13,60 sn). İlk seçici önizlemesi eşlemesiz dosyalar
için test_tumu istedi. Harita eklendi. Paralel koşum ekindeki dar liste
uygulandı, test_secili'nin geniş şemsiyeleri çalıştırılmadı.

Köprü kart ve 322 testi geçti (72,55 sn).

## 2. En yüksek beş bağımsız oran

- 01.49 Kaydırma. Üç açılışta 9 406 → 2 294 ns. PC 110 348 → 28 808
  komut/iş. ARM TCG toplam 5 023 181 → 2 053 510. Dört özet korundu.
  256 hizalama, yön ve kırpma durumunda her piksel eşit. Dördüncü
  sözcük yerine üçüncüyü taşıyan kopya 51 ile reddedildi.
- 01.49 Bileştirme. Kopyanın ardından 4 290 → 1 932 ns, ilk taban 7 194 ns.
  İki açılışta PC 25 273 komut/iş, ARM TCG 1 678 917 komut/pencere.
  Rengi 32 yerine 31 bit kaydıran bozma 52 verdi. Bekçiler dahil 256 durum geçti.
- 01.52 Çift ve boru. Tek BSP'de iki seçim taramasını atlama deneyi
  TCG'de 494 159 → 483 919 ve 642 654 → 610 398 komut verdi.
  Dokuz dönüşümlü KVM çiftinde süreler 8 842 → 8 851 ve 14 160 → 14 176 ns.
  Kazanmayan zamanlayıcı değişikliği kaldırıldı. Yedi ayrı ölçümde
  128 ve 192 seri yoklama toplam sürenin %71 ve %66'sını aldı.
  Yoklama davranışı korunursa iki kat bu çağrılarda erişilemez.
  Soket uygulamasına dokunulmadı.
- 01.54 Ek boru aktarımı. 256 KiB dokuz çiftte 559 440 → 454 224 ns,
  ARM TCG 3 372 468 → 1 738 192 komut. Birleşik ARM kaynağının iki
  geçici kopyasında dördüncü sözcük ve sekizinci bayt ayrı bozuldu.
  Dalga 186 sınır ELF'i gerçek imajda 0, ikisinde de 46 döndürdü.
- 01.55 Yazı. 16 yarım satır biçimi iki renk ile anahtarlanıyor.
  İki turda 1 299 → 492 ns, PC 27 994 → 7 611 komut/iş, ARM TCG
  2 372 869 → 779 658 komut/pencere. Anahtarı yok sayan bozma 53 verdi.
  Dört renk geçişinde 64'er piksel tek tek doğrulandı.

## 3. Çizim

01.56. Renkli karede eşit satırın RAM kopyası, tam şeritte fark yoksa
sunum atlanıyor. KVM 2 276 → 1 784 ns, PC 33 241 → 24 406 komut.
Dalga 179'un 2 048 olayında bütün pikseller eşit. Bozmalar 55 ve 56
ile reddedildi. İlk son-piksel örneği tek renk etiketine denk gelip
sonraki olayda 12 verdi. Önce renkli yuva kurulunca tam o adımda 56 verdi.

02.02. İlk hiz176 denemesi gerçek modül sınırında T045 verdi. Özel
Yuzey alanları yerine yüzeyin açık satır API'si kullanıldı. İki mimaride
tam masaüstü ve ölçüm ELF'leri derlendi. Ölçüm programı da artık üretim
modülünü içe aktarıyor. 256 sınır durumu, 2 048 olay ve beş bozma yeniden
geçti. Eski masaüstünü aynı koşullarda ölçmek için --taban seçeneği,
sıfır, tavan ve her bozuk özet için ayrı ret sınamaları eklendi.

## 5. Küçültmeler

02.04. C200-001 ve C200-002 için build/kemgu ve build/codegen ile
ARM64 IR ve clang -O2 dökümleri eşleşti. Dar indisin kaldırılabildiği
örnekte 6 → 4 döngü komutu, tek okumalı örnekte 4 → 3 komut var.
Genel volatile ve taşma davranışına dokunulmadı. Ön denetimde envanter
ve kapı yüzey haritası bayat. İki tablo kapanışta araçlarıyla yenilenecek.

02.09. ARM ağ kapısı 303 sn ve 123 ARM56 vakasıyla, süreç103 13 sn,
masa103 65 sn ile geçti. Masaüstünde açılış, klavye, dosya, izleme ve
100 pencere turu tamamlandı. Seçiciye masaüstü ve yüzey modülünün
Dalga 200 bağlantısı eklendi. 186 parçası ARM FD dosyasını zaten seçiyor.
Önizlemede önceki dalgalarda kullanılan iki desen çakıştı. Uzantıdan
bağımsız tekil desenle seçimde 16 hedef var, tam takım geri dönüşü yok.

## 4. Açılış

02.12. KEMGU ile Linux 7.0.0-1028-nvidia'yı ARM64 KVM'de aynı 256 MiB
ve tek vCPU ile üçer kez açtım. Linux için yerel çekirdeğin gzip kopyası
yalnız build altında açıldı, deneme sonunda kaldırıldı. Statik BusyBox,
C istemcisi ve seri konsol arşivi geçici. KEMGU'da FAT ve aynı on baytı
yazan ELF var. Komut yankısı çıkarılmış toplamlar 103,587 ve 446,088 ms.
PC'de 995 423 208 TCG komutu. Donanım beklemeleri korundu.
x86 boru 364 sn, ekran 3 sn, kem_os_x86 12 sn ve kullanıcı metin 1 sn geçti.

## Son ölçüm

02.15. Aynı modülle çalışan taban ve yeni imajda üçer ölçüm tamamlandı.
Kaydırma 3,993×, bileştirme 3,746×, yazı 2,714×, sabit kare 1,255×.
Boru akışında Linux zamanı oynadığı için KVM önce/sonra kullanıldı
(1,223×). Yedi yeni ölçümde boru ve çiftin yoklama payları her turda
%65'in üzerinde. Dar kapı 40 sn (önceki 59 sn), 12'şer pencere,
4'er görüntü, 5 kaynak bozması, 24'er sayaç ve 4'er özet reddi geçti.
ARM önkoşulunun RAM ≤1 GiB koşullu üst bellek notu ve [34] durum
satırı dörder kez çıktı. Ölçüm yükü atlanmadı. hiz176 düzeltmeden sonra
33 sn, dört sabit SHA-256 ve Ctrl+C ile geçti.

## Kapanış denetimleri

02.17. hiz179 (68 sn) ve arm_fd (26 sn) geçti. Gerçek PC masaüstü için
173 sayacı ayrıca 1 109 317 284 komutun %82,74'ünü OVMF ve EFI'de gördü.
Belge denetimi önce dalga raporlarını envantere koyduğum için reddetti.
Araç yalnız kök ve belgeler/ altındaki Markdown dosyalarını envantere
alıyor. Bu sınıfta yeni belge yok, 186 ve 197 gibi başlık korundu.

Kök make ile -j1, sürücü alt hedeflerinde -f Makefile -f tests/drivers/Makefile.drivers.
ARM imajı hazırken bağımlı kapılarda D84_ARM_HAZIR=1. Tam kapanış
ölçümünde calistir_cekirdek200 bu bayrak olmadan çalıştırıldı.

| Kapı | Saniye | Sonuç |
|---|---:|---|
| calistir_kem_os_arm | — | 42 işaret ve KEMGU KEM-OS OK |
| calistir_hizos186 | 5 | geçti |
| calistir_onbellek197 | 44 | geçti |
| calistir_sabotaj158 | 2 | 870 kayıt, 145 çözülemedi, 0 hata |
| calistir_kapi_kayit | 2 | geçti |
| calistir_kapi178 | 3 | geçti |
| calistir_kapi_kapsam | 1 | geçti |
| calistir_kapi_butcesi | 4 | geçti, 58 koşucu testinden shellcheck gerektiren biri atlandı |
| calistir_uretilenler | 8 | 65 dosya güncel |
| calistir_kapi_secici | 9 | geçti |
| calistir_belge_baglari | 2 | geçti |
| calistir_belge154 | 4 | geçti |
| calistir_tarif_tasinabilir | <1 | geçti |
| lint | 9 | uyarısız geçti |

Geniş koşum kaydı olmadığından sabotaj158 yaş ve yerleşimi doğrulamadı.
14 yeni dolaylı adayda statik çözümleme hedef sayısını çıkaramadı.
Kaynak bozmaları geçici dosyalarda derlenip beklenen çıkışlarla sınandı.
Üretilen ortak tablolar yalnız python3 -B tools/sabotaj/denetle.py --yaz
ve make -j1 uretilenler_yenile ile yenilendi.

02.22. Son doğrulamada calistir_chatgpt_kopru 64 sn, kart ve 322 test geçti.
Tek tek ek masaüstü kapıları da geçti.

- calistir_masa135, 48 sn, 36 sahne.
- calistir_masa139, 118 sn, 144 GOP karesi.
- calistir_masa141, 190 sn, ARM, PS/2 ve USB'de 2 000'er olay hatasız.
  Dört çözünürlük × iki ölçek, her durumda 22 piksel bozması.
  Normal kullanıcının tarih satırını atlaması beklenen gezinme davranışı.

Harita ham sonuçlardan tekrar üretilerek bayt bayt karşılaştırıldı.
16 satırın oranları, bağlantılar ve git diff --check codex/dalga197 temiz.
Kapsamda 22 yol değişti. Taban farkındaki 23. yol Claude'un görev dosyası,
d6d9b6917 ile aynı. Görevde ayrı ek havuz listesi yoktu. Aktarım,
seri yoklama payları, iki bozuk ARM imajı, Linux konuk açılışı ve ek
masaüstü kontrolleri yapıldı. Tam, geniş ve dayanıklılık takımları ile
birleştirme entegrasyona bırakıldı. Push veya PR yapılmadı.
