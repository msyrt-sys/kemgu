# Dalga 111 ilerleme kaydı

27 Aralık 2026, İstanbul. Dal `codex/dalga111`, oluşturulduğu nokta `6a66301d`, görev metni `5c0e258e`. Görev metni değişmedi. Yalnız bu çalışma ağacındaki QEMU süreçleri, geçici diskler ve yerel test sunucuları kullanıldı. Paylaşımlı makinede üç QEMU yuvası, tek işçili make ve üretilmiş programlar için `~/sinirli.sh` kullanıldı. Disk kapısının güç kesme işçileri de sırayla çalıştı.

## A · İlerleme ve yük

- 19.20–19.38 arası önceki beklemeleri ölçtüm. On işlemci işçisi 165 saniye çalıştı. Devamındaki tekrarlar paylaşımlı makinenin kendi yükünde yapıldı.
- 19.31 sonrası sekiz kapıda tekrarları başlattım. İlk yüklü turda GOP renkleri, çocuk çıkışları, klavye, fare, PS/2, disk ve görev sayaçlarında kayıp kanıtı çıkmadı. Tam sayılar kapanış tablosunda.
- 19.51'de `tests/qemu/bekle111.py` geçti. QMP durumu prelaunch olan iki vCPU'lu gerçek konukta bekleme 15,00 saniyede kesildi. Sanal saatli testler ilerleyen, duran, gerileyen, sahte ilerlemeli ve kapanan süreçleri ayırdı.
- 19.52'de `python3 -B tools/kapi/kapi_secici.py --taban 6a66301d` sonucu `test_tumu` oldu. Paralel koşum kuralı gereği bu seçimi çalıştırmadım. Bölüm kapılarını doğrudan koştum.

## C · Ağ kapanışı ve kabuk kesmesi

- 19.39'da x86 üzerinde bir kalıcı bağlantı açıkken 32. kısa bağlantı sıfırlandı. ARM64 aynı koşulda 500 yanıtı verdi. 19.43'te eski iki kabuğun kesme sınaması kırmızıydı.
- 19.49–19.51 arasında `python3 tests/qemu/kapanis111.py` ile x86_64 üzerinde iki alt deneyi ayrı, aarch64 üzerinde birlikte çalıştırdım. İkisi de geçti. `make -j1 calistir_arm_kesme111` ve ARM çekirdeğinin kendi açılış kontrolleri geçti.
- 19.55'te `bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/tcp_test.kem` geçti. 20.00'de alım kuyruğu koşulunu geçici kopyada kaldırınca aynı test 24 ile durdu. Seçici yine `test_tumu` istedi, bu takım çalıştırılmadı.

### A ek ölçümleri

- 19.56'daki ilk kanal denemesinde ARM64'te maskesiz çalışmayı yalnız veri kaybına bakarak yakalayamadım. 20.02'de `python3 tests/qemu/dalga101_sabotaj.py` iki mimaride geçti. Klasik ve yerleşik kanalların sağlam sürümlerinde sıra, tekrar ve kayıp sayısı sıfırdı. Korumasız dört sürümde yazma anındaki açık kesme görüldü.
- 20.06–20.08 arası geçici imajlarda Pause, PS/2 ışıkları, dolu halka, Ctrl+C, GOP rengi ve SMP işlemci numarası bozuldu. Altısı da kırmızı verdi. İlk IRQ bozulması sayaç simgesini derlenmiş imajdan kaldırdı. İlk ekran ve hesap denemelerinde ortak `merhaba.elf` eksikti. Bu üç denemeyi kanıt saymadım.

### C tekrarları

- 20.20'de x86 kapanış seçimini mevcut yuva dolaşımına taşıdım. Ek işaretçi, MMIO yazısı veya ayrı bir güvensiz blok gerekmiyor. Uygun aday ancak boş yuva bulunmadıktan sonra doğrudan yeniden kullanılıyor.
- 20.24–20.25 arasında `make -j1 calistir_kapanis111_uzun` her mimaride tek açılışta G244 ve G246 için geçti. 500 kısa bağlantı sırasında açık bırakılan bağlantı, en son istekten sonra da doğru veriyi döndürdü.

### A · Bozma sonuçları

- 20.06–20.08 arasında geçici yük betiği `yuk` paketiyle çakıştı. On işçi istemeden ikinci kez başladı. Yaklaşık 113 saniyede yalnız bu işçileri durdurup betiği yeniden adlandırdım. İlk deneme de ikinci deneme de üç dakikayı aşmadı.
- 20.09–20.15 arasında geçici imajlarda sekiz disk bozmasının yedisi ile eksik hazırlığı düzeltilen IRQ, ekran ve hesap bozmaları kırmızıydı. Ekranda 55 saniyelik mutlak sınır da gerçek bir konukta görüldü.
- 20.20 ve 20.29'da xHCI konum denetimiyle önce ayrı kopyada, sonra son çekirdekte iki eşli koşu yaptım. Dalga 12 çoklu USB bozması iki kez `xhci olay halkasi konumu degisti` verdi. Sağlam sürümler iki kez `DALGA12_KANIT OK multi` verdi.

## B · Uygulama belleği

- 19.34–20.14 arasında iki mimaride ilk ölçümleri, yalnız tahliye bayrağının etkisini ve düzeltilen yolları karşılaştırdım. `bash otomasyon/chatgpt/dogrula.sh` ile UTF-8, geçmiş, indeks ve TCP denetimleri geçti. Geçici kopyada hatalı UTF-8 ve bozuk geri alma sırasıyla 92 ve 19 ile döndü.
- 20.16–20.20 arasında ilk ölçeri aynı ısınmayla eski uygulamalar üzerinde tekrarladım. 20.25–20.29 arasında `python3 -u tests/qemu/bellek111.py` ile aarch64 ve x86_64 için son ölçeri koştum. Her mimaride altı kez 1.000 iş geçti. Sayaçları QMP'den okudum.
- 20.30–20.33 arasında eski uygulama ve SSH terminal kaynaklarını geçici derleme girdisi yapıp son ölçerle tekrar koştum. On iki satırın her biri önceki eşit ısınmalı denemenin sayılarıyla aynı çıktı. Karşılaştırma bulgular belgesinde. Seçici `test_tumu` döndürdü. Paralel koşum gereği çalıştırmadım.

## D · Kapılar

`tests/drivers/mk/111-omur.mk` iki kısa ve üç uzun hedefi kaydeder. Kök Makefile değişmedi. Var olan son masaüstü parçası tek bir include ile yeni parçayı çağırır. Görevin 10. maddesi gereği beş hedefin bellek satırları `tools/kosucu/bellek.tsv` dosyasına eklendi. Sürüm belgesinde zaten bulunan “Kaynağını güncelle” bölümü, zorunlu bölüm sırasına alındı. Başlık veya kapı kontrolü kaldırılmadı.

| 20.28–20.30, `make -j1 --trace calistir_bellek111 calistir_kapanis111` | Saniye |
|---|---:|
| Ortak önkoşullar ve ARM çekirdek derlemesi | 37,86 |
| Bellek ve sanal saat örnekleri | 24,78 |
| Ctrl+C ve 48 kısa bağlantı | 11,53 |
| İki yeni tarifin takıma ek süresi | 36,31 |
| Tek başına çağrının tamamı | 74,17 |

Her iki mimarinin ölçüm ELF'leri bu koşuda derlendi. x86 çekirdek imajı önbellekteydi. Süreler bu makinedeki örneklerdir. Toplam ek süre 60 saniyenin, bellek tarifinin ek süresi 40 saniyenin altında kaldı. Ortak derlemeyi de içeren bağımsız çalıştırmada bu süreler aşılabiliyor. Net bir sınır koymak için konuk işini yarıda kesmedim.

`test_tumu`, `test_surucu_genis` ve `test_dayaniklilik` çalıştırılmadı. Seçicinin tam takıma yönlendirdiği durumlarda yalnız bölüm hedefleri çalıştırıldı.

## A · Kapanış tablosu

Sekiz kapıda 40/40 geçiş. Sütunlar iş numarasına göre, saniye cinsinden kapı süreleridir. Kuyruk sırası nedeniyle hesap kapısının 4 numaralı işi 5'ten sonra bitti. 21.11.52'de son iş tamamlandı. Her biri `make -j1 <kapı>` ile koşuldu. İç içe QEMU havuzları tek işçiyle sınırlandı.

| Kapı | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| `calistir_bm_x86_klavye16` | 220.75 | 242.27 | 237.18 | 233.87 | 222.44 |
| `calistir_bm_x86_cok_surec_hesap` | 140.43 | 276.22 | 138.75 | 139.36 | 125.57 |
| `calistir_x86_erken_gop` | 75.63 | 74.69 | 61.08 | 58.17 | 54.38 |
| `calistir_bm_x86_ps2_irq` | 280.59 | 295.59 | 249.46 | 252.78 | 256.58 |
| `calistir_bm_x86_disk` | 524.64 | 517.11 | 537.36 | 517.34 | 519.64 |
| `calistir_bm_x86_ekran_fare_bolum_ps2` | 270.00 | 269.31 | 257.66 | 261.01 | 264.10 |
| `calistir_bm_x86_smp_surec_hesap` | 130.98 | 131.13 | 134.03 | 146.29 | 132.50 |
| `calistir_bm_x86_es101` | 53.50 | 63.73 | 51.18 | 48.80 | 48.84 |

Beş ömür deneyi de 100.000 iş sonunda 200.021 konuk kesmesi ve sıfır canlı iş bildirdi. Süreler 16,14, 13,82, 13,22, 15,53 ve 15,85 saniyeydi. QMP, seri kayıt ve bekleme kanıtları bulgular belgesinde.

Bu seri ortak yardımcı devreye girdikten sonra diğer bölümlerle birlikte yürüdü. İlk turlarda kısa duraklama eşiğinin son ayarı, xHCI devir denetimi ve TCP değişiklikleri henüz tamamlanmamıştı. Turların tamamında bit düzeyinde aynı çekirdeğin veya sabit 50–70 yükün kullanıldığı sonucu çıkarılamaz. Paylaşımlı ortamda başlatılan işlerin bazılarında yük ortalaması 30'lara indi. Son disk ve klavye işleri 56,14 ortalama ile başladı.

## E · Kabuk, masaüstü ve HTTP

- 19.57–20.27 arasında `python3 -u tests/qemu/oturum111.py aarch64` ile dört vCPU ve iki ısınma turundan sonra 55 kez terminal, betik, indirme ve pencere kapatma sınandı. 1.800,5 saniyede tüm sayaçlar geri döndü. Kapanışta serbest çerçeve sayısı 3.584 oldu. Ölçer değişikliğinden sonra 20.53'te bir tur daha geçti.
- 20.20–20.50 arasında x86_64 ön plan deneyi kırmızıydı. `C111-001` ayrıntıları bulgular belgesinde. Çekirdeğin varsayılan eşiği yerine test imajı için 65.536 bayt seçilmişti. Sıfır eşik ortam değişkeniyle verilince konak derleyicisi de çok yavaşladı. Ön derleme bitti, aynı derlemenin ikinci kopyasını durdurdum. Ardından tahliye ayarını yalnız geçici konukta değiştirdim. Altı indirmeli ön plan tanısı büyümeyi gösterince bu kısa tanıyı sonlandırdım.
- 20.38–21.09 arasında kurulu x86_64 imajında sayaçlar 1.800,3 saniye sonunda eşit çıktı. S5 denetiminde kurulu masaüstünün dört ekran özeti beklenmediğinden kapı kırmızıydı. Özet satırlarının biçimi, sırası, PID ve sıfır çıkış doğrulandıktan sonra S5'in beklediği seri kaydı güncelledim. İlk düzenlemede yerel ad, kullanıcı kaydı işlevini gölgeledi. Adı düzelttim.
- 21.10–21.40 arasındaki kurulu imaj tekrarında 1.800,2 saniye, 46 tur ve kapanış geçti. Geçici ayırma sırasında örnek alınabildi. Ayrı kısa denemede bu fark başlangıçta 189.808 bayttı ve son örnekte kayboldu. Ölçüm bu yüzden Dalga 43 gibi BSP'nin HLT anına taşındı. 21.13'te kısa doğrulama geçti. Seçici yine tam takımı işaret ettiğinden yalnız bölüm deneylerini koştum.
- 21.13–21.44 arasında `python3 -u tests/qemu/oturum111.py x86_64` ile son sürümde 1.800,5 saniye ölçüldü. Isınma sonrası 46 turun tümünde aynı altı sayaç okundu. Kapanış ve indirilen dosyanın FAT üzerinden doğrulanması geçti. Ayrıca `--on-plan --sure 1` ile ayrı yeniden üretim yolunun ilk turu geçti. Bu tek tur C111-001'in uzun gözlemini geçersiz kılmaz.

## Teslim denetimi

- 21.44'te `git fetch origin` ve `git merge --no-edit origin/main` çalıştı. `cd7db113` zaten geçmişteydi. Uzak depoda `refs/heads/entegre/112` bulunmadı. Dal değiştirilmedi ve rebase yapılmadı.
- 21.45'te `make -j1 uretilenler_yenile` üç türevi güncelledi. Ek bekleme tablosunda 400 kaynak, 78 tüketici grubu, 102 ölçüm satırı ve 4.904 bekleme örneği var. Yüksüz gözlem yapılamadı. Diğer kapılarda tüm bekleme paylarının en az beş olduğu doğrulanmadı.
- 21.46'da `make -j1 calistir_kapi_kayit calistir_uretilenler calistir_chatgpt_kopru calistir_belge_baglari calistir_paylasim_denetimi lint` sıfırla çıktı. 900 kapı, güncel 65 türev, dil kartı ve 322 test, 135 belge ve sıfır paylaşım çakışması. Kayıt denetiminde yazdırılan takım büyüklükleri çalıştırılan test sayısı değildir.
- `git diff --check origin/main` temiz. Görev dosyasının geldiği `5c0e258e` ile ana dal arasında baştan beri 361 farklı dosya vardı. Görevden sonra değişen yollar ayrı denetlendi. Derleyici kaynaklarına, görev metnine, kök Makefile'a ve CI'a müdahale edilmedi.
