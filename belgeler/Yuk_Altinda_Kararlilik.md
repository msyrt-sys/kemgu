# Yük altında kararlılık

Bir kapının tek başına geçmesi, yüklü kırmızıyı açıklamaz. İlk iş hangi gözlemin eksik veya yanlış olduğunu bulmaktır. Dalga 74'te kayıplı TCP kapısı yük altında 20 kez sıfırla çıktı. İki derleyicide de konuk ile pcap yalnız dört turda uyuşuyordu.

## Aralıklı kırmızıyı inceleme

1. **Yeniden üret.** Commit, QEMU hızlandırıcısı, CPU yerleşimi, tohum, önbellek ve eşzamanlı işleri kaydet. Tek başına üç tekrar al. Yapay yükle ve yapay yük olmadan aynı kapıyı ölç. QEMU başlamadan biten derlemeleri ayır.
2. **Sınıfla.** Seri dosyası ve QMP ile konuğun ilerlemesini karşılaştır. Paketi pcap'ten, kalıcı yazıyı imajdan da oku. Aynı veriye yanlış anlam veren kâhin, konuğun eksik işi ve QEMU davranışı farklı incelemeler gerektirir. Kanıt yetmiyorsa açık bırak.
3. **Ölçütle onar.** Beklenen olayı, son durumu ve üst süreyi belirt. Geçiş anında eski durumun hâlâ okunabileceğini denetle. Kontrolü geciktirmek için süre ekleme. Hız, canlılık ve çıktı doğruluğunu ayrı raporla.
4. **Sabotaj yap.** Gerçek girdiyi veya kâhindeki bir hesabı tek noktadan boz. Beklenen nedenle hata alındığını günlükten doğrula. Geri alıp C ve self sonuçlarını yeniden karşılaştır. Sıfır çıkış kodunun yanında her beklenen başarı işaretini say.

## Tek kapıyı ölçme

Depo kökünde Linux ve Python 3 ile çalıştır. İlk komut sahte hedefleri kullanır, yük üretmez. Sonraki iki komut farklı koşum dizinleri yazar.

```sh
make calistir_yuk_arac
python3 -B tools/yuk/tekrar.py calistir_bm_x86_paket --n 10 --yuk yok
python3 -B tools/yuk/tekrar.py calistir_bm_x86_paket --n 20 --yuk paralel --tohum 74 --sure 1180
```

Her turun başında tohum bir artar. `build/yuk/<hedef>/<profil>-*/sonuc.json` içinde rc, atlama, saniye, günlük yolu ve tamamlanan turların oranı bulunur. İlk üç kırmızının günlükleri ayrı tanı dizinlerine taşınır. Aynı deneye ait dosyaları seç. Farklı sürümleri tek sonuçta toplama. Örneğin bir kapının son koşumunu şöyle inceleyebilirsin.

```sh
python3 -B tools/yuk/rapor.py "$(ls -t build/yuk/calistir_bm_x86_paket/paralel-*/sonuc.json | head -1)"
```

`tekrar.py` make başarısı ve açık atlamayı sayar. `rapor.py` aşağıdaki beş kapıda günlük işaretlerini de arar, eksik veya yinelenen turları reddeder. İki kipte de `KEMGU_YUK_TARAMASI=1` geçerlidir. Bu kipte çekişme tekrarı yapılmaz ve ARM SMP hız eşiği ayrı bildirilir. Kabul için normal kapıyı ayrıca çalıştır.

### Yük sınırları

`paralel` 18 işlemci işçisi, 128 MiB bellek ve 4 MiB döngüsel dosya kullanır. Tek başına kısa bir deneme için aşağıdaki komut yeterlidir.

```sh
python3 -B tools/yuk/uret.py --cpu 4 --bellek 128 --gc 4 --tohum 74 --sure 15
```

Yük varken üretici Spark'ın `/home/msyrt/.kemgu_takim.kilit` dosyasını flock ile tutar. Kilit sırası süreye girmez. Yük başına en çok 1190 saniye, tekrar aracında tur başına en çok 1180 saniye ayrılır. Bellek baskısı fiziksel belleğin dörtte biriyle sınırlıdır. Dosya yükü yalnız `build/yuk/` altındadır. `yuk.jsonl` içindeki başlatılan PID kümesiyle bitiş kaydını karşılaştır. İşçi kalması hatadır. Tohum işçi girdilerini belirler, işletim sisteminin zamanlamasını belirlemez.

## Spark ölçümü, 20 Aralık 2026

AArch64 konakta ARM TCG ve KVM, x86_64 TCG kullanıldı. Taban sütunlarında açık atlama olmadan make başarıları, son sütunda ayrıca günlük denetiminden geçen turlar var. Süre son başarılı turların medyanıdır.

| Kapı | Yapay yüksüz taban | Yüklü taban | Yüklü son | sn |
|---|---:|---:|---:|---:|
| arm_zaman_orani | 10/10 | 18/20 | 20/20 | 131,36 |
| bm_x86_paket | 7/10 | 7/20 | 20/20 | 97,40 |
| bm_x86_tcp_kayip | 10/10 | 20/20 | 20/20 | 141,78 |
| x86_usb_cikar_tak | 10/10 | 17/20 | 20/20 | 63,19 |
| arm_smp_paralel | 10/10 | 20/20 | 20/20 | 160,30 |

Paylaşımlı makinede grup deneyleri tek kilit altında 12 işlemci işçisi, 128 MiB, 4 MiB ve eşzamanlı kapılarla koştu. ARM son örnekleminde sanal saat düzeltmesinden sonraki sekiz grup ölçümüne 18 işçi altında 12 ek ölçüm katıldı. Farklı önbellek ve çekişme düzeyleri hız karşılaştırmasını sınırlar.

- **ARM zamanı.** Seri ve QMP değerleri aynı konuk penceresinde eşleşir. CNTFRQ × tık / CNTVCT farkı 75–125 Hz içinde olmalı. TCG oran deneyinde `-icount shift=8,sleep=off` kullanılır. KVM ve duman imajları değişmedi. QMP beş saniye içinde 50 yeni kesme arar. 50 Hz sabotajı iki derleyicide de yüklü ve yüksüz reddedildi.
- **Paket.** Kaldırılan komutun hata satırından sonra hazır isteminin tamamını görmeden kapanış çıktısının başlangıcını belirleme. Gerçek eksik paket HTTP 404 ile reddedildi.
- **G50.** Kapanmış pcap'te ısınma ve ölçüm akışlarını ayrı izle. Konuktan çıkan veri daha önce görülen baytları yeniden taşıyorsa bir iletim say. Yeniden bölme başlangıç sıra numarasını değiştirebilir, sırasız ilk gönderim tekrar sayılmaz. Yinelenen SYN ve FIN de sayılır. İki yönde tam kapsam ve içerik özeti, iki akış toplamında konuk sayacıyla tam eşitlik zorunlu. Bir eksik ve bir fazla sayım reddedildi.
- **G56.** QMP portu, HID seçimi, PS/2 halka indisleri, yeni tık ve ilk komut ayrı gözlenir. Silme isteği gönderilmezse port beklemesi düşer. İlk tuşun kaybı yeniden görülmedi. Üç taban zaman aşımı USB adımından önceydi. Son seri sıcak ELF önbelleğiyle geçti.
- **G26.** KVM'de 8 vCPU ve 4 parçayla 50 ek tur doğru. İlk parçayı bir azaltan beklenti reddedildi. Son taramanın 15/20 turunda hızlanma düşük kaldı. Tüm parça sonuçları doğruydu.

## Beklemeler ve yük duyarlılığı

[Bekleme envanteri](yuk_beklemeleri.tsv) Python kaynaklarındaki doğrudan uyku çağrılarını ve açıkça çözülebilen en çok beş saniyelik sınırları listeler. Dinamik süreler ve örtük varsayılanlar için kaynak incelemesi gerekir. NTP ve TCP ACK gecikmeleri protokol girdileridir. Koşul yoklamaları ve örnekleme aralıkları korunur.

| Önceki konum, 2b6772bb | Eski bekleme | Yeni gözlem |
|---|---|---|
| ag_dayaniklilik.py:61 | 0,5 sn | Eş yeniden iletti veya seri istem geri geldi |
| usb_hub_kahin.py:124 | 70 tık | Tablet veya alt hub portu ve donanim ağacı |
| usb_hub_kahin.py:138 | 70 tık | Depo artık iki ağaçta da yok |
| usb_hub_kahin.py:145 | 70 tık | Aynı depo iki ağaçta da var |
| usb_hub_kahin.py:159 | 80 tık | Yeni ortamın sınıfı ve konuk envanteri |
| usb_cikar_tak.py:156 | 80 tık | Fare portu ve konuğun fare seçimi |

```sh
python3 -B tools/yuk/beklemeler.py > build/beklemeler.tsv
python3 -B tools/yuk/duyarlilik.py build/olcum74/taban/zaman.tsv build/olcum74/yuk/zaman.tsv > build/duyarlilik.tsv
```

İkinci komut iki ayrı, başlangıçta boş `ZAMAN_KAYDI` yoluyla aynı hedefleri aynı paralellikte çalıştırdıktan sonra kullanılır. [Duyarlılık tablosu](yuk_duyarliligi.tsv) her kapının tarif sürelerini toplar. Çarpan yüklü süre bölü yapay yüksüz süre, sıra mutlak saniye artışına göredir. Bütçeler `test/kapi_butce.tsv` dosyasından gelir. `test/olcum/` sabit örnekler içerir. Gerçek ölçümde 15 hedef ve iki önkoşuldan 16'sı iki kez geçti. Yükte konuğun süre sınırına takılan `arm_smp_asiri` sıralama dışıdır. Aşağıdaki ilk on yalnız bu örneklemi temsil eder.

| Kapı | Yüksüz sn | Yüklü sn | Çarpan |
|---|---:|---:|---:|
| arm_mcs_ilerleme | 75,908 | 301,650 | 3,974 |
| bm_x86_guc | 45,857 | 109,925 | 2,397 |
| bm_x86_uefi | 34,905 | 96,032 | 2,751 |
| arm_smp_tlb | 16,789 | 72,828 | 4,338 |
| kem_os_arm | 23,181 | 72,354 | 3,121 |
| arm_smp_ipi | 18,693 | 65,101 | 3,483 |
| arm_smp_kilit | 18,839 | 64,815 | 3,440 |
| arm_smp_bellek | 16,971 | 51,022 | 3,006 |
| bm_x86_usb_hub | 46,013 | 79,666 | 1,731 |
| arm_smp_surec | 18,182 | 50,273 | 2,765 |

## İlk kırmızı commit'i arama

Bilinen bir iyi ve onun soyundan gelen kötü bir commit seç. Hedefin her iki uçta da bulunması gerekir. Güvendiğin yerel geçmişte aşağıdaki değişkenlere bu iki commit'i ver.

```sh
python3 -B tools/yuk/tekrar.py calistir_bm_x86_paket --n 5 --yuk paralel \
    --ikiye-bol "$IYI" "$KOTU" --imza AssertionError
```

Her commit aynı tohum dizisiyle beş kez sınanır. Bir veya daha fazla hata kırmızı sayılır. İsteğe bağlı `--imza` ile aradığın hataya özgü metni belirt. Farklı bir hata, eksik hedef, kapı atlaması veya dış süre sınırı aramayı kararsız bırakır. İyi uçta hata çıkarsa ya da kötü uç tamamen geçerse aday verilmez. Aralıklı hata beş turda görülmeyebilir. Aday ve ebeveyninde daha fazla turla teyit et.

İkiye bölme `iyi..kotu` ilk-ebeveyn soy yolu üzerinde araçta yapılır (`git bisect` durum dosyalarına bağlı değildir; CI git 2.56.1 ile yerel 2.43 farklı davranıyordu). Her aday ayrı bir geçici depoda derlenir. Yerel nesneler paylaşılır, kullanıcının dalı ve indeksi korunur. Adayların geçici kaynak ve derleme dizinleri kaldırılır. `build/yuk/bol-*/adimlar.jsonl` kararları ve günlük yollarını, `ilk.txt` ilk kırmızı adayını tutar. Aday bulunduğunda araç 0, karar veremediğinde 2 döndürür.

### Süre tablolarını yeniden üretme

`duyarlilik.py` tekil hedeflerin dört sütunlu kaydını ve ölçümlü takımın sınıf eklenmiş beş sütunlu kaydını okur. Başarısız veya eşlenmemiş kapıları ve sıfır tabanı ayrıca bildirir. `kapi` alanı üzerinden gerçek bütçe tablosuyla eşleştir. Eksik bütçeler `-` ile gösterilir. Süre çarpanını hesaplamadan önce atlama ve kısmi ilerleme satırlarını günlükte ayrıca denetle. Ölçümlü takımların ikisi de yapay yüksüzse bunların oranı yük çarpanı olarak kullanılamaz.

### ARM SMP kesme ölçümü

`calistir_arm_smp` her işlemcide 50 yeni kesmeyi, CPU listesini ve kayıtları normal QEMU koşusunda doğrular. Çok CPU'lu TCG hücresinde ilk hız ölçümü bant dışıysa ve CPU çekişmesi ölçülürse aynı imaj bir kez de komut saatiyle çalışır. Günlükte `icount=8` görülen satırlarda 75–125 Hz bandı her işlemcinin konuk sayacına uygulanır. Bu saatte konak süresi yalnız tanı verir. İlk koşudaki ve tekrardaki doğruluk hataları koşumu durdurur. Yük taramasında tekrar yoktur. `YUK_ILERLEME bant-disi` satırlarını ayrıca say.
