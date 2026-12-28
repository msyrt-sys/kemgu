# Dalga 116 bulguları

**0 inceleme programı, 0 `acik` kaydı** (A bu dalgadan çıkarıldı, inceleme yapılmadı). **213/318 geniş kapı ölçüldü, 207 yeşil, 6 kırmızı, 0 atlama.** Bir kapıda ürün kusuru bulundu. Üç kapı güncel olmayan iki haritada durdu. İki sınama olayların sırasına duyarlıydı. Ürün beklentisi bayat olan kapı bulunmadı. Altı yerel tekrar geçti. **105 hedefin sonucu kesite yetişmedi.**

28 Aralık 2026, 14:36:46 İstanbul saati. B uygulamasının tamamlanmasından sonraki üç saatlik bekleme sınırında `kc114/build/g116` tablosunun anlık kopyası alındı. [İlerleme ve komutlar](codex116_ilerleme.md) yerel tekrarları ve çalışma koşullarını içeriyor.

## H5 · Kabuk sözleşmesi

ARM64 tabanında G200 için `ael_cocuklari_ayir` ve G242 için `av_kesme` vardı. Önce iki mimaride de aynı senaryo sınandı. Tabanın x86_64 imajında öksüz tamamlandıktan sonra PID kalıyordu. HTTP 200 yanıtından sonra seri 0x03 istemi geri getirmiyordu. x86_64 kabuğu artık havuz iadesinden sonra öksüz kaydını topluyor ve normal ön planı kesiyor. Bu dalgada `ael_dilimler` işlevine doğrudan müdahale edilmedi.

- `calistir_kabuk_eslik116` aynı programları 1 ve 4 vCPU ile her iki mimaride çalıştırır. A, B’yi bekler. B çıktıktan sonra C dosyayı yazar. Her turun ilk zincirinde C, 300 ms bekler. İki turda üçer zincir doğrulanır.
- Kesme önce etkin bir yerel HTTP bağlantısında sınanır. İki açılışta da tek `^C` satırı, istem, 143 ve boş `ps` beklenir. QMP ile 32 soket, süreç kayıtları ve çerçeve iadesi okunur. Ham olay maskesini seçen uygulama 0x03’ü kendisi alır. `kesme111.kem` bu maskeyi hazır bildiriminden önce kurar.
- Dört vCPU’da aynı 152 komut (129 farklı girdi) iki imajda ve beklenen çıktı listesiyle karşılaştırılır. Komut yankısı ve istem çerçevesi çıkarılır. Durmuş sürecin değişken dilim sayısı biçim kontrolünden sonra eşitlenir. Normal ELF çıkışında x86_64’ün PID ve durum satırı G200’de ayrıca kontrol edilir.
- ARM64 zincir işleçlerini ve betik satırlarını ortak ayrıştırıcıdan alır. Örnek dosyalarda eksik blok 2., sonsuz döngü 1., bulunamayan yol 3. satırda. `arm_kabuk_parite.py` beklentileri kaynak satırları ve x86_64 tanılarıyla karşılaştırılarak güncellendi. x86_64 boruda `cat` için `kedi.elf` kullanır ve bilinmeyen aşamayı bildirir.

## H1 · Geniş takım

[Ham tablo](codex116_genis.tsv) ayrı çalışma ağacındaki `build/g116/sonuc.tsv` dosyasından alındı. Başarı için hem `rc` hem `atlama` sıfır olmalı. Yerel tekrarlar ham sonuçların üzerine yazılmadı. Geniş takımın çalıştırılabilir envanteri 287 dalga ve 31 kök hedefinden oluşuyor. [Yinelenen sınama önerileri](codex116_yinelenen.md) ortak iddiaları ve ayrı kalması gereken denetimleri listeliyor.

| Kırmızı kapı | Sınıf | Kanıt ve yerel işlem |
| --- | --- | --- |
| `dalga39-https-qemu` | Ürün kusuru | İlk kayıtta PID 7, yerel tekrarda PID 8 TCP bağlantısı kuramadı. QMP’de sekiz yuvanın yedisi sahipsiz TIME_WAIT, biri FIN_WAIT_1 idi. Bağlantı çağrısı −105 verdi. G244 geri kazanımı yalnız 32’lik tabloda çalışıyordu. İstemci sekiz yuvada da en eski sahipsiz kapanışı, yalnız kuyruğu ve onayı boşsa geri alıyor. Sertifika ve HTTP beklentileri korunarak yerelde geçti. |
| `dalga43-kapilari` | Ortam ve sınama zamanlaması | `dalga43-arm` tek başına ve `dalga43-kilavuz` içinde geçti. Şemsiye koşumunda Enter’dan sonra `/ev/BELGELER` görünmedi. Tablet ile klavyenin ayrı kuyrukları var. Enter’dan önce seçili satırın pikselleri de doğrulanıyor. Önceki dizin ve dosya doğrulamaları korundu. Hem tek ARM sınaması hem şemsiye geçti. |
| `dalga43-kilavuz`, `dalga44-kilavuz`, `dalga45-masa-yardim` | Ortam | Üç günlükte de `calistir_uretilenler` aynı iki bayat haritayı gösterdi. Kendi ağacımda haritaları ürettim. Ortak önkoşul 65 dosyayı doğruladı ve üç yerel tekrar geçti. Dalga 43’ün aynı kaynakta doğrulanmış ortak önkoşulları bir kez sayıldı. |
| `dalga46-arm-tani` | Ortam ve sınama zamanlaması | Dış koşumda başlık ve yazmaçlar görünürken ABI satırı yoktu. İç tarif aynı beklentiyle yerelde geçti. `av_tani_panik_yaz` önce başlığı, sonra yedi sektörü ayrı ayrı yazıyor. Kâhin 15 saniyelik aynı sürede başlığı ve günlük sektöründeki ABI satırını birlikte bekliyor. Tam kapı geçti. |

## Seçiciyi sınama

`python3 -B tools/kapi/kapi_secici.py --genis --dosya <yol>` seçim yapar. Yürütme ayrıca `--calistir` ister. Geniş kipte ortak kaynaklar birden çok hedef seçebilir. Kök ve sürücü tarifleri ayrı make çağrılarına gider. Haritadaki `+` ile başlayan desenler ilk eşleşmenin kapılarına eklenir.

| Değişen dosya | Seçimde doğrulanan kapı |
| --- | --- |
| `test/ornekler/kem_os_x86_kabuk.kem` | `calistir_kabuk_eslik116` ve geniş kipte `dalga39-https-qemu` |
| `runtime/mimari/arm64/kem_vfs_hw.kem` | `calistir_kabuk_eslik116`, `calistir_arm_kesme111` |
| `tests/drivers/ekran/dalga43_surec.sh` | `dalga43-kapilari` |
| `tests/qemu/dalga43_arm.py` | `dalga43-kilavuz` |

`tools/kapi/secici_ornekleri.py` ayrıca tüm geniş hedeflerin en az bir kaynak girdisine bağlandığını ve bilinmeyen yolların varsayılan korumasını denetler.

## Sonucu gelmeyen 105 hedef

Tabloda satırı bulunmayan hedefler başarı veya hata sayısına katılmadı.

```text
dalga56-arm
dalga56-bolge
dalga56-korpus
dalga56-oz
dalga56-sinir
dalga56-yazmac
dalga57-arm-oz
dalga57-ayikla
dalga57-derle
dalga57-korpus
dalga58-g6
dalga58-pxe
dalga58-yuzey
dalga59-css
dalga59-ek
dalga59-envanter
dalga59-g6
dalga59-html
dalga59-olcum
dalga60-ag
dalga60-ekran
dalga60-envanter
dalga60-getir
dalga60-kutu
dalga60-masa
dalga60-olcum
dalga60-yerlesim
dalga61-alan
dalga61-bulanik
dalga61-butce
dalga61-cerez
dalga61-dis
dalga61-ek
dalga61-envanter
dalga61-form
dalga61-genis
dalga61-gezin
dalga61-gonder
dalga61-qemu
dalga61-resim
dalga61-resim-bulanik
dalga61-stil
dalga62-belge
dalga62-duzen
dalga62-etkilesim
dalga62-konak
dalga62-olcum
dalga62-qemu
dalga63-ahci
dalga63-akis
dalga63-bar
dalga63-buyuk
dalga63-durum
dalga63-kodek
dalga63-konak
dalga63-okuyucu
dalga63-pci
dalga63-red
dalga63-wav
dalga65-konak
dalga65-okuyucu
dalga65-seri
dalga65-ses
dalga65-sol
dalga66-belge
dalga66-defter
dalga66-hibrit
dalga66-ilkel
dalga66-qemu
dalga69-belge
dalga69-birim
dalga69-qemu
dalga73-hat
dalga73-pxe
calistir_arm_kuyruk_hazir
calistir_arm_masa100
calistir_arm_sabotaj102
calistir_arm_sabotaj103
calistir_arm_sabotaj104
calistir_arm_sabotaj105
calistir_bm_x86_rtc_1
calistir_bm_x86_rtc_10
calistir_bm_x86_rtc_2
calistir_bm_x86_rtc_3
calistir_bm_x86_rtc_4
calistir_bm_x86_rtc_5
calistir_bm_x86_rtc_6
calistir_bm_x86_rtc_7
calistir_bm_x86_rtc_8
calistir_bm_x86_rtc_9
calistir_bm_x86_rtc_stres
calistir_dalga36_seri_birim
calistir_dalga37_tasima
calistir_kem_os_dtb_arm
calistir_panik_bare_metal
calistir_sabotaj107
calistir_sftp105
calistir_uart_16550_bare_metal
calistir_uart_pl011_bare_metal
calistir_x86_ayar100
calistir_x86_gop100
calistir_x86_klavye100
calistir_x86_pencere100
calistir_x86_sabotaj100
calistir_yazdir_bare_bare_metal
```
