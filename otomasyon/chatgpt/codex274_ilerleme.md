# Dalga 274 ilerleme kaydı

31 Aralık 2026 TSİ, başlangıç 01.21. h0/k121 fcaaea2be, görev
3ab0a7f5b. Yerel TCG, make -j1, elle çalıştırmalar sinirli.sh altında.
Paralel koşum eki gereği tam, geniş ve dayanıklılık takımları yok.
Seçici için görev commit'i kullanıldı. Şemsiye veya tam takım
önerisinde yalnız istenen bölüm ve teslim kapıları çalıştırıldı.

1. [Kayıt listesi](../../docs/drivers/codex274_ayarlar.md) hazır.
   Taban ARM64 ELF 1.370.056, x86_64 ELF 1.560.632 bayt.
   calistir_olcek270 400/400, çekirdek dahil 60,98 sn.
   calistir_x86_masa100 geçti, dört iş 145,28 sn. test_secili iki belge kapısını seçti.
   test_secili TABAN=3ab0a7f5b geçti, 263,63 sn, 9/9 kol, 178 komut.

2. 01.29 · Önceki okuyucu %200 görüyor. Masaüstü aynı dosyanın
   yorum satırından %125'i uyguluyor. İlk iki mimarili deneme 35,09 sn,
   her birinde yazma ve tekrar açma başarılı. Açık %100 ile ayarı
   bulunmayan makineyi ayırdım. Seçici dokuz hedef ve iki şemsiye verdi.
   calistir_olcek270 400/400 geçti. Çekirdek dahil 61,46 sn.

3. 01.30 · İki gerçek açılış × iki mimari ve konakta FAT denetimi
   40,39 sn geçti. İlk PC denemesinde klavye için özel kayıt
   bekledim. Hesapsız PC ortak dosyayı kullanıyor. İkinci denemede
   US düzende komuttaki eğik çizgi değişti. Dalga 43'ün US tuşlarını
   kullandım. ARM'de klavye kaydı F11'i siliyordu. İlk FAT'ta tema
   satırı yoktu. Düzeltmeden sonra iki diskte de tema=otomatik.
   Seçici eşlenmemiş yeni dizin için test_tumu önerdi, koşulmadı.

4. 01.34 · CRLF, son satırda LF yok, iki bayt görünüm ve yeni
   dosyayı eski ayar_coz ile okuma geçti. İlk PC bozuk dosya testi
   komşu saat satırını bekledi, fakat çekirdek dosyayı açılışta
   ayar0.bak olarak yedeklemişti. Yedek baytları ve tek seri uyarı
   ayrıca doğrulandı. ARM64 geçerli saat ve ölçeği korudu. İki
   bildirim turunda bir masaüstü uyarısı. 6 açılış 38,35 sn.
   x86_64 ELF 1.564.816. Seçici test_tumu önerdi.

5. 01.35 · Genel sekmesinde Del, iptal, yeniden Del ve Enter.
   İki mimaride de üçüncü açılışta varsayılanlar, açık %100 ve
   korunan ağ, kip ve oturum geçti. Bozuk imaj dahil sekiz açılış
   47,46 sn. x86_64 1.564.816 bayt. Seçici test_tumu önerdi.

6. 01.37 · calistir_ayar274 geçti. İlk make çekirdek yapımı dahil
   64,32 sn, tarifin 60 sn sınırı aşılmadı. Geçici ARM64 ELF'indeki
   12 bozma dört aşamada 16 ret üretti. İlk beklentide oturum
   kaybının sıfırlamada da görüneceğini atlamıştım. İkinci koşum
   3,81 sn, KIRMIZI274. Ölçümün ilk turu 4,21 sn (ELF isabeti).
   Harita commit'i 0b724764e sonrasında seçici 17 hedef verdi.
   Paralel koşumda iki şemsiye yerine kapanış listesi kullanılıyor.

Ek tur 2 · 01.38 · ARM64 TCG 12 tuş. Satır uzunluğu tek kez alındı.
F11 23.920 → 16.403, F8 18.646 → 12.756, %125 18.515 → 11.828.
Dört açılış, FAT ve bozuk imaj geçti. 31,51 sn.

Ek tur 3 · 01.38 · Önceki turun en pahalı üç tuşu F11, F8 ve F7.
Mevcut bayt kopyasıyla sırasıyla 11.839, 9.222 ve 9.462 komut.
Dört ARM64 açılışı 20,02 sn. PC ELF 1.564.816 bayt.

## Kapanış

Kalıcı sürümde 12 tuş toplamı 113.514 → 75.036 → 51.855 komut.
İlk turdan son tura %54,32 azalma. Ayrıntılar
[bulgularda](../../docs/drivers/codex274_bulgular.md).
Üretim ARM64 ELF 1.378.392, x86_64 ELF 1.564.816 bayt.
PC artışı 4.184 bayt. Derleyici kusuru gözlenmedi.

Kapanışta aynı kaynakla önceden kurulmuş ARM çekirdeği kullanıldı.
Hedefler sırayla, TCG ve ELF önbelleğiyle çalıştı. Her satır rc 0.

| Hedef | Saniye | Denetim |
|---|---:|---|
| calistir_ayar274 | 41,57 | 2 mimari × 4 açılış, FAT ve eski okuyucu |
| calistir_olcek270 | 49,13 | 400/400, geçiş hatası yok |
| calistir_masa261 | 40,28 | 48/48, ikinci açılış |
| calistir_masa254 | 27,38 | 42/42, FAT |
| calistir_masa248 | 49,54 | 7 ölçüm, 1000 aç-kapa, 27 bozma |
| calistir_x86_masa100 | 74,93 | Dört iş, kalıcı ayarlar dahil |
| calistir_chatgpt_kopru | 72,84 | Kart ve 323 test |
| tests/ayar274/boz.py | 21,71 | Büyük ekran kontrolü dahil 13 bozma, 17 beklenen ret |
| tests/ayar274/klavye.py | 2,08 | Üretim ARM64 ELF, virtio, PSF ve FAT |
| dalga43_masaustu.py --senaryo ayar-efi-d49 | 14,42 | PC F12, NTP, sürücü ve geçersiz giriş, iki açılış |
| dalga43_masaustu.py --senaryo gop | 39,59 | PC altı kip, 1547 tikte dönüş, iptal ve kalıcılık |
| calistir_sabotaj158 | 2,40 | 23 test, 1223 kayıt, 494 çözülemedi, 0 hata |
| calistir_kapi_kayit | 3,75 | 1409 canlı satır, 1080 ayrı kapı |
| calistir_kapi178 | 3,14 | 10 test, 4 bozma |
| calistir_kapi_kapsam | 1,51 | 631/631 |
| calistir_uretilenler | 6,05 | 65 güncel, 0 yenileme |
| calistir_belge_baglari | 1,23 | 163 belge |
| calistir_tarif_tasinabilir | 0,17 | 243 dosya |
| lint | 12,17 | Uyarı yok |

15 kapanış hedefi ve dört ek sınama geçti. Atlanan hedef yok.
PC'de ağ aygıtsız önyüklemede sabit profil uygulanamadı iletisi
bekleniyordu. Adresler yalnız ayar verisi olarak denetlendi.
ARM64'te 105/5 desteklenmediği için F12 kalıcılığı PC'de sınandı.

Harita denetimi, sınama dosyaları ve harita commit'lerinden sonra
yinelendi. Seçici 17 hedef döndürdü. Geniş takım ölçüm kaydı yok.
Sabotaj158 yerleşim, yaş ve kaynak farkını doğrulayamadı. Geniş
takım ve tam takım entegrasyona bırakıldı. Dayanıklılık takımı yok.

`python3 -B tools/sabotaj/denetle.py --yaz` envanteri değiştirmedi.
13 bozma geçici kaynakta uygulanıp konukta ölçüldü.
`make -j1 uretilenler_yenile` tek kez çalıştı. Yalnız kapı yüzey
haritasında 501 → 502 değişti. Son commit bu tabloya ayrıldı.
Kılavuzun kaydı codex220_belgeler.tsv satır 9'da yer alıyor.
Yeni genel belge eklenmediğinden codex274_belgeler.tsv tekil kayıt
kuralı gereği yalnız başlık içeriyor.

Görev commit'ine göre 17 yol izinli. `git diff --check 3ab0a7f5b`
temiz. Görev dosyası, derleyici, kök Makefile ve dal adı değişmedi.
Yalnız yerel commit'ler var. Birleştirme, push ve PR yok.
