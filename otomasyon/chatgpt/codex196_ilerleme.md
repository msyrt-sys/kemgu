# Dalga 196 · yerel ilerleme

30 Aralık 2026 TSİ. Taban b6747d83c, ebeveyni 4f71b93e6. Paralel koşum ekine
göre tam, geniş ve dayanıklılık takımları entegrasyona ait. Seçiciyi
önce çalıştırmadan inceledim. İlk eşlenmemiş dosya test_tumu, eşlemeyle
ilk üç kapıdan biri ARM şemsiyesi. Ortak tcp.kem tek başına 209 hedef
seçiyor. Paralel ekin 1. maddesi uyarınca yalnız görev kapıları koşuldu.

## 1. Zaman çizgisi

00.19–00.25. calistir_kem_os_arm KVM geçti. 186 işinin üç çiftinde
32 KiB medyanları 7,70 / 0,115 ms, 4 MiB 960,80 / 7,88 ms. Ayrı TCG
koşumunda 24 veri paketi, 2 173 372 ağ komutu. Bağımsız pcap ayrıştırıcı
sağlamaları, sunucu her baytı denetledi. İlk iz okuyucusunda bir kayıt
kayması ilk çağrıyı gizledi. Başlığın arkasına yazıp aynı adresten
okuyunca ilk olay 78/4096 oldu. İkinci izde CNTVCT 11 255 632, bunun
10 302 672'si bildirimden iade görülene kadar. Tık ve WFI sıfır.

## 2. Bekleme ve onay

00.25–00.27. Minshall ile bir tam kesit grubunun son kısa parçası
öncekilerin ACK'sini beklemiyor. Önceki kısa kesit kısmen onaylanırsa
ikinci kısa yazı hâlâ bekliyor. Sıra deliği, ölçekle sıfıra inen
pencere ve önceden hazır onay 25 ms geriye itilmiyor. Beş TCP testi ve
176'nın TCP deneyi geçti. Geçici kopyalarda dört bozma çıkışı 2, 3, 7, 9.

## 3. Gönderim maliyeti

00.27–00.36. ARM64 ELF VirtIO yazısı kullanıcı alanından doğrudan
TX halkasına kopyalanıyor. Ortak TCP seçicisi yeni verinin başlığını
ayırıyor. Başlık ve bir veya iki halka aralığı tek zincir. Hazır
zincirler bir bildirimle çıkıyor. Aygıt iadesini bekleyen çağrı mevcut
olay yoluna dönüyor. İlk TCG örneği 602 925 toplam komut, 24 veri
kesiti. Ağ alt toplamına yeni av_tx yardımcılarını da ekledim. Sonraki
örnek 369 530 ağ komutu. Eski ve yeni ELF'leri ayrı dizinlerde sakladım.
İlk denemede geçersiz döngü çıkışını koşula çevirdim. Derleyici
değişikliği gerekmedi. calistir_kem_os_arm geçti.

## 4. Bellek

00.36–00.40. İlk deneyde aynı süreçteki fd sınırına ulaşıldı. Üç
iç içe süreçle 12+12+8 soket açıkken 33. deneme ENOBUFS döndürdü.
Kapatıp yeniden açma aynı konukta iki kez geçti. 181'in ayırıcı
modelinde kuyruk doluyken erken bırakmayı bozan sürüm 46 ile yakalandı.
Sıfır pencerede 64 KiB dolduktan sonra 7 680 ek yazı EAGAIN döndürdü.

## 5. Doğruluk

00.36–00.44. TCP, halka ömrü ve DMA olumlu örnekleri ile 12 bozma
beklenen çıkışları verdi. Sıra deliği, tekrar, bozuk sağlama, kayıp
ve yeniden iletim, sıfır pencere ve yarım kapanış sınandı. x86_64
calistir_bm_x86_tcp_ ön ekli temel (59 sn), kayip (108), secenek (52),
verim_olcekli (33), verim_olceksiz (32) ve verim (61) ayrı ayrı geçti.

### Kısa yazı denetimi

00.44–00.45. Sarmalı üç baytlık veri için eski dolgu yolunun ikinci
kopyasını kaldırdım. Dolgu ayrı ve sıfırlanmış bir aralık. Bozması
49 ile yakalandı. Kısmi yazı sınırı önceki tampon boyunda. Yeni imajla
calistir_kem_os_arm (30,5 sn), calistir_ag196 (5 sn), calistir_onarim181
(3 sn) ve calistir_hizos186 (4 sn) geçti.

### Ölçek sınırı

00.46–00.49. Üç boş bayt iki bitlik ölçekle sıfır ilan edilir.
Bir bayt okuyunca ilk temsil edilebilir pencere yeniden ilan edildi.
Birleştirilmiş sınama ilk taslağın özel alana erişimini yakalamadı.
Modül denetimi T045 verdi. Test şimdi SYN ve SYN+ACK ile anlaşır.
Özgün modül ve birleştirilmiş sınama ayrı ayrı kapıda. Ölçek bozması
24 ile yakalandı. Beş TCP testi ve calistir_chatgpt_kopru (323 test,
82 sn) geçti. calistir_kapi_kayit 941 canlı satırla geçti. Ön
denetimde yüzey haritası ve sabotaj envanteri yenileme bekliyor.

### Son iade ve ARM ağ kapıları

00.49–00.52. 181'in soket modelini geçici dizinde genişlettim.
Kullanım sürerken yazılabilir biti kapalı, iade görülünce açık.
Zaman aşımı süresini geçiren kapalı soketin iki halkası da iade
sonrası bırakıldı. Üç ömür bozması 46, 52, 53 ile yakalandı.
calistir_kem_os_arm_ag (389 sn, ARM56 123 girdi) ve
calistir_arm_http111 (6 sn, iki kez 152 bağlantı, sıfır yineleme) geçti.

## 6. Ölçüm

00.52–00.54. calistir_hiz176 (21 sn) geçti. TCG'nin imajla eş ELF
üzerinde saydığı tüm komutlar 32 KiB'de 2 488 515 → 644 990, 4 MiB'de
285 363 021 → 55 597 786. Her iki durumda da veri sayısı aynı kaldı
(24 ve 3 072). Ağ komutları paket başına 91 696 → 14 922 ve
89 029 → 13 571. Taban iki sayımda da yeni kapının tavanını aşıyor.
11 değişimli KVM çiftinde medyanlar önce / sonra / Linux sırasıyla
3,683 / 1,935 / 0,187 ms ve 627,870 / 229,049 / 4,017 ms. Üç kat
komut hedefi geçti. İki kat Linux süresi hedefi açık. Yeni imajın
izinde sekiz toplu bildirim, bir boş onay bildirimi, bir WFI görüldü.
Sunucu son yanıtı 40 ms tuttuğunda 12 WFI ve vade geçmiş altı uyanış
sayılmış olması, damgaların uyku ve tık sınırlarını gördüğünü doğruladı.

### İz aracının çapraz denetimi

00.54–00.56. Saklanan birleşik kaynağı yeniden derlemek eski TCP'yi
kendiliğinden getirmedi. İlk yeniden derlemede yazı başına üç
kesitin hemen çıkması, dalga başındaki iki kesit gözlemiyle çelişti.
Bu karma iz atıldı. b6747d83c TCP modülü ayrı deney dizininden
yüklenince sekiz kez 2920 baytta durma yeniden görüldü. Saklanan
ikili ve ELF ile yapılan süre ve TCG koşumlarına bu yeniden derleme
girmedi. Yeni çizelge 48 kesit. Özgün 186 aracıyla beş ayrı çiftte
32 KiB 5,920 / 5,213 / 0,082 ms. calistir_ag196 imajı baştan
derleyerek 41 sn, son araç değişikliğinden sonra hazır imajla 6 sn.
16 bozma da hedeflenen kodla kırmızı. Derleyici kusuru saptanmadı.

## Kapanış

00.56–00.58. Yerel çalışma yaklaşık 39 dakika. Görevdeki 17 kapı
(lint dahil), altı ayrı x86 TCP hedefi ve köprü yeşil. Dalga 196
dosyasında ek havuz yok.

| Son koşum | Sonuç |
|---|---|
| calistir_ag196 | 41 sn derlemeyle, 6 sn hazır imajla, 32 soket iki tur, 16 bozma |
| calistir_hiz176, calistir_onarim181, calistir_hizos186 | 21, 3, 4 sn |
| calistir_kem_os_arm, calistir_kem_os_arm_ag, calistir_arm_http111 | geçti, iki bağlama yolunun imajı aynı |
| calistir_bm_x86_tcp_temel, calistir_bm_x86_tcp_kayip, calistir_bm_x86_tcp_secenek | geçti |
| calistir_bm_x86_tcp_verim_olcekli, calistir_bm_x86_tcp_verim_olceksiz, calistir_bm_x86_tcp_verim | geçti |
| calistir_chatgpt_kopru | dil kartı ve 323 test |
| calistir_kapi_kayit, calistir_kapi178, calistir_kapi_kapsam | 1001 kapı, 631 çağrı kalıbı |
| calistir_kapi_butcesi | 58 birim testi içinde bir atlama, shellcheck kurulu değil |
| calistir_sabotaj158 | 860 kayıt, 135 statik olarak çözülemedi, 0 hata |
| calistir_tarif_tasinabilir, calistir_uretilenler | 164 tarif dosyası, 65 güncel ürün |
| calistir_belge_baglari, calistir_belge154 | 150 belge ve olumsuz denemeler |
| make -j1 -f tests/drivers/Makefile.drivers lint | 10 sn, geçti |

Belge kapısı ilk denemede kapsam dışı envanter satırlarını reddetti.
Denetleyici yalnız kök ve belgeler/ içindeki Markdown dosyalarını
kapsıyor. 186 gibi yalnız başlık kaldı. İki belge kapısı tekrar geçti.
Sabotaj aracı geniş takım kaydı olmadığı için yerleşim ve yaş
doğrulaması yapamadı. Paralel koşum ekine göre geniş takım çalıştırılmadı.
Yüzey haritası ve sabotaj envanteri yalnız kendi üreticileriyle
yenilendi. Araçlar tabanda bekleyen diğer dalga satırlarını da güncelledi.
ARM64 değişiklikleri kem_vfs_hw.kem içindeki soket alanıyla sınırlı.
İki kat süre hedefi ve paket başına ayrı fiziksel kesme kenarının
gözlenememesi bulgularda açık. Diğer ağaçlara, derleyiciye veya
görev metnine yazılmadı. Birleştirme, push ve PR yok.
