# Dalga 259 ilerlemesi

30 Aralık 2026, TSİ. Başlangıç 20.50. Dal codex/dalga259, h0/k120
808494326, görev d69f670c2. Yerel build/d259 günlükleri, make -j1,
seri TCG. Bölüm sonlarında test_secili için önce
`python3 -B tools/kapi/kapi_secici.py --taban h0/k120` ile seçim okundu.
Paralel koşum eki tam, geniş ve dayanıklılık takımlarını yasaklıyor.

1. 20.54 · calistir_kem_os_arm ve onbellek197_pc rc=0. İlk keşif
   ARM 34, PC 39. ARM yerleşik grep seçenekleri okumuyor, PC doğrudan
   ELF bitişinde ayrıca PID basıyor. Aynı programları çağıran 40 işte
   ARM 40, PC 31. 17–23, 26 ve 27'de açık baslat yönlendirmesi kırmızı.
   Üç FAT dosyası iki konukta doğrulandı. Seçim test_tumu, koşulmadı.

   x86_64'te baslat öneki komut ve joker ayrımından önce çıkarıldı.
   Üretim kabuğu 2ccfb706e75e ile 40/40 + 40/40, 11,36 sn.

2. 20.56 · Açılmayan dosya ile bozuk -n ayrıldı. grep bilinmeyen
   seçenek ve eksik desen için ayrı yol gösteriyor. Önce 38/40,
   her mimaride dört ileti reddi. Sonra 40/40, 17,87 sn.
   Bozuk sayı ve üst sınır tanıları korundu. Seçim test_tumu.

3. 21.03 · PC tuşları 15/20 → 20/20. Ctrl+R, Ctrl+K, boruda baslat
   programı tamamlama, başarısız ve başarılı geçmiş sorgusundan sonra
   durum kodu. ARM ortak tuşlar 3/3, iki konuk 40/40, toplam 12,34 sn.
   ARM'ın ayrı seri döngüsü bu değişikliği kullanmıyor. Seçim test_tumu.

4. 21.04 · Her mimaride sekiz ek betik adımı doğru (11,43 sn).
   İç çağrıdan dönüşte $1, koşullu döngü içindeki liste, işlevin
   dönüş kodu, -e ile ELF hatası ve değişkenle yönlendirme. Konuk
   betiklerinde $1 → $2, süt → bal, 9 → 8 ve once → fark
   aynı koşumda 1, 2, 4 ve 5. adımları iki mimaride reddettirdi.
   Seçim test_tumu.

5. 21.05 · Üretim çekirdeklerinde --olc --incele 13,39 sn,
   --olc 12,92 sn. 40 + 8 ortak, 3 ortak tuş, PC 17 ek tuş.
   Dört FAT sonucu aynı. ARM seri okları, Ctrl+R, Ctrl+K, Tab ve
   UTF-8 geri silme farkı doğrudan ölçüldü. En yüksek üç ELF
   sayımı iki kez aynı, ARM 23183/23487/24557, PC 26043/26415/27827.
   Seçim test_tumu.

6. 21.06 · calistir_kabuk259 12,40 sn, toplam 14 sn. Geçici konuk
   girdisinde wc -c, iki Ankara araması, geçerli DNS, iç betik $2
   ve ek x ile iki tarafta 14/20/21/39, betik 1, tuş 1 kırmızı,
   make rc=2. Geri alındı. İlk kayıt ve 178 denemesi henüz izlenmeyen
   docs/drivers/codex259* satırını reddetti. C259-001…004 kaydından
   sonra 1318 canlı satır ve 1064 kapı, 178'de 10 test ve 4 bozma
   geçti. Kapsam 631/631, taşınabilir tarif 227 dosya. Seçim 15
   hedefe çıktı. Paralel ek uyarınca şemsiyeler yerine kendi kapıları
   ve ekin belirttiği hedefler koşuluyor.

Ek tur 2 · 21.08 · 19, 20 ve 21 düz aramaları için ortak bul
önek tablosu. ARM 14274/13235/14242, PC 15885/14854/16200.
Eski ve yeni sürümde 13 ek arama geçti. Küçük eşleşmeyen ASCII
desende ek iş var (ARM 4965 → 5073, PC 5632 → 6083).

Ek tur 3 · 21.09 · Aynı üç işte düz deseni ayrıca Regex olarak
derlemeyi kaldırdım. ARM 6724/5788/6685, PC 7494/7127/8008.
Eşleşmeyen ASCII 3903 ve 4705'e indi. İki tabloda 40/40 + 8/8 +
13/13, tuşlar 3/3 ve 20/20, 19,03 sn. Ölçüm duvar süresi değil.

21.10–21.17 · Ek arama bozmaları. Baş veya son çapasını yok sayınca
`^aba` ve `aba$`, U+FFFD korumasını kaldırınca bozuk UTF-8, süslü
ayraç denetimini kaldırınca `a{2}` kırmızı. Dört üretim değişikliği
geçiciydi. Dördü de ilk konuk ARM64'te durdu. Üçüncü koşumun
AssertionError satırında iki nokta yoktu. Sürücü betiğinin hata
eşlemesini kontrol edip dördüncüyü ayrı koştum.

Belge97 bozması ilk denemede “HATA grep Desen” ile başlayan iki
tanı buldu. Eksik desen iletisini “Arama deseni eksik” yaptım.
calistir_belge_baglari tekrarında rc=0. Kullanıcı kılavuzu ve
kilavuz137 belge denetimleri geçti. İki teknik kabuk eki zaten
codex92_belgeler.tsv içinde. Yinelenen yol oluşturmamak için
codex259_belgeler.tsv yalnız başlık içeriyor.

UDP port yönlendirmesiyle ARM64 süre aşımına uğradı. Dalga 31'in
Ethernet eşiyle build altında iki Unix soketine geçtim. A ve
NXDOMAIN iki konukta da doğru. Kaydı .7 yerine .8 yapınca ilk
konukta paket karşılaştırması rc=1 verdi. Toplam 15 bozma uygulaması
(4 betik, 6 kapı girdisi, 4 arama, 1 DNS). Aynı betik girdisi iki
ayrı deneyde kullanıldı. Ürün veya beklentide bozma kalmadı.

21.17–21.19 · Son kapıda iki konukta 80 günlük iş koşumu, 16 ek
betik adımı, 30 ek arama, 29 seri adım (3 ARM, 26 PC), 2 geçersiz
program yolu, 4 DNS yanıtı, 10 kılavuz adımı, 10 FAT içerik
denetimi. Ölçümlü tekrar 17,84 sn, --pc olmadan 18,58 sn.
x86_64 borusunda 8.008–8.010 komut görüldü. Diğer iki aramada
fark yok. Sonuçların kapsamı ve beş bulgu
[raporda](../../docs/drivers/codex259_bulgular.md).

| Ürün kapısı | rc | Süre (sn) | Denetim |
|---|---:|---:|---|
| calistir_kem_os_arm | 0 | ilk hazırlıkla birlikte | 5 KEM-OS OK, 5 küçük RAM açılışında üst bellek alt deneyi atlandı |
| calistir_kabuk259 | 0 | 17 | 60 sn içinde 14,85 sn, atlama yok |
| calistir_surec242 | 0 | 59 | Mimari başına 12 sayaç bozması, PC 10.000 komut dizisi, 177.858 bayt |
| calistir_kilavuz | 0 | 110 | 36 komut ve çıktı aynı |
| calistir_arm_kabuk_tahliye | 0 | 86 | 120 × 10 komut, 19 tahliye, ikinci yarı büyüme 0. Tahliyesiz olumsuz örnek yığını doldurdu |
| calistir_bm_x86_kabuk_tahliye | 0 | 161 | 150 tur, 4 tahliye, kabuk 2.197.696 baytta kaldı |
| calistir_chatgpt_kopru | 0 | 71 | Kart ve 323 test |
| calistir_uyg192 | 0 | 9 | Ek kontrol, desen 13.184 komut, 82.032 öbek baytı, üç tekrar |
| calistir_kabuk_eslik116 | 0 | 50 | Ek kontrol, 152 komut eşit |

Kök make ile sürücü tanımları gereken hedeflerde
`make -j1 -f Makefile -f tests/drivers/Makefile.drivers` kullandım.
uyg192 için ikinci dosya tests/drivers/mk/192-uyg.mk. Hazır ARM
çekirdeğini kullanan çağrılarda D84_ARM_HAZIR=1. Tüm konuklar sırayla
koştu. Diskler build altındaydı.

## Kapanış

21.21 TSİ, yaklaşık 31 dakika. Altı bölüm ile ikinci ve üçüncü tur
tamamlandı. Görevin 14 kapısı, köprü ve iki ek kapı rc=0. İlk
üretim denetimi ve lint eski yüzey haritasını reddetti. Bütün
kaynaklar kaydedildikten sonra tek `make -j1 uretilenler_yenile`
çağrısı yalnız belgeler/KAPI_YUZEY_HARITASI.md içinde kapı sayısını
485'ten 486'ya çıkardı. Sabotaj envanteri zaten günceldi.

| Son denetim | rc | Süre (sn) | Sonuç |
|---|---:|---:|---|
| calistir_sabotaj158 | 0 | 3 | 1.159 kayıt, 430 çözülemeyen, 0 hata. Geniş takım yaş kaydı yok |
| calistir_kapi_kayit | 0 | 3 | 1.318 canlı satır, 1.064 kapı |
| calistir_kapi178 | 0 | 3 | 10 sınama, 4 bozma reddi |
| calistir_kapi_kapsam | 0 | 1 | 631/631 |
| calistir_uretilenler | 0 | 5 | 65 güncel, 0 yenileme |
| calistir_belge_baglari | 0 | 2 | 163 belge |
| calistir_tarif_tasinabilir | 0 | <1 | 227 dosya |
| lint | 0 | 8 | Uyarı ve atlama yok |

Son seçici önizlemesi h0/k120 için 18 hedef gösterdi. Paralel koşum
eki uyarınca test_secili yürütülmedi. Tam, geniş ve dayanıklılık
takımları koşulmadı. ARM64 seri döngüsü ve yerleşik araç farkları
C259-003/004'te, ASCII harf sınırı C259-005'te kayıtlı. Görev
commit'ine göre 18 yol kapsamda. git diff --check h0/k120 temiz.
Görev dosyası değişmedi. Yerel dalda birleştirme, push ve PR yok.
