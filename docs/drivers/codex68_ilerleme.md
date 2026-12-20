# Dalga 68 · Kararlılık ve kalıcılık

20 Aralık, 02.29 İstanbul. Görev 16719a77, devralınan Dalga 67 afcde1d2.
Makefile tam takımı seçtiğinden hedef kaydı ayrı 314028c0. Seçici tabanı
önceki bölümün son commit'i. Tüm imajlar build/ altında. Yerel x86_64
QEMU TCG + OVMF, aarch64 konak. Her bölümün seçimi ve sonucu aşağıda.
Dalga 41 kurulum tabanı C ve self-host geçti.

- **1** · Boş diskte açık onay, bağlı disk ve açılış diski reddi, geçici
  EFI adı, flush, ad değişimi, GPT yayını. İki derleyicide QEMU kesintisi,
  yeniden kurulum, imza dosyası, AYAR.TXT, koruyucu MBR, GPT CRC ve iki
  FAT için fsck geçti. Eski sınamalar açık onayı kullanıyor.
  Onay denetimi kaldırılınca nvme0 için KUR TAMAM görüldü, rc=1.
  314028c0 · 9 seçili hedef. İlk iki denemede üretilen bağımlılık ve
  yüzey haritaları bayattı. Haritalar yenilendi.
- **2** · USB'siz kurulu NVMe, yerel HTTP ile imzalı güncelleme ve B
  sağlık kaydı, bozuk B için iki deneme ve A'ya dönüş iki derleyicide geçti.
  Ayrılan ELF alanı 512 bayta yuvarlanır, dolgu sıfırları ayrıca ölçüldü.
  Deneme sayısı 2 yerine 1 yazılınca konak YUVA-B.DAT karşılaştırması rc=1.
- **3** · `kur dogrula` C ve self-host geçti. İmza baytı ve AYAR içeriği değişince ayrı retler alındı. Özet hatasını yok sayınca bozuk ayar kabul edildi, sınama rc=1. Ortamın yayıncı anahtarı güvenilir varsayılıyor. Yüzey ve seçici kapıları ayrı tekrar geçti.
- **4** · QEMU tanı ESP’sinde kasıtlı panik, 4096 bayt döküm, iki açılışta tek uyarı ve kalıcı `cokme rapor` geçti. Bayrak 1 bırakılınca sektör karşılaştırması rc=1. İlk klavye beklemesi Enter bırakılmadan durduğu için panik kâhini yalnız basmayı gönderiyor.
- **5** · Konak yazılım gözetçisi QMP ile kabuk turu ve LAPIC sayacını ayrı okur. İki derleyicide girdisay ile tüketici durduğunda tanı ve ikinci açılış görüldü. Yalnız tık ilerlemesini de sağlıklı sayınca 8 sn zaman aşımı. Sıfır artış denemesinde derleyici sembolü kaldırdığı için bu ikinci mutasyon kullanıldı.
- **6** · `make calistir_bm_x86_dayaniklilik` C 62,46 sn, self 57,69 sn. 2000 komut + süreç, dosya, 127.0.0.1 TCP döngüsü. Canlı heap 1951504 / 2017120 bayt, boş sayfa 45022 / 44962, FD, süreç ve soket sıfır, baş ve son eşit. İlk ölçümde ara tahsisler sayılıyordu, QMP durduğunda HLT denetlendi. Soket referansı düşürülmeyince ikinci turda TCP başarısız, rc=1.
- **7** · `sistem durum` her iki derleyicide QMP ve konuk sayaçlarıyla eşleşti. Tepe değer komut sınırlarında örneklenir. Boş sayfayı bir artıran mutasyon yakalandı.
- **8** · `sistem saat` iki derleyicide ilk örnek, süre farkı ve HPET yokluğu denetimlerini geçti. RTC düzeltmesine 1000 ms ekleyince hesap tutmadı. NTP ve saat yazımı yok.
- **9** · e1000 ve VirtIO, C ve self-host ile T1 tekil, T2 yayın, sürenin dolması, yaklaşık 1 ve 2 sn keşif aralığı ve yeni ACK görüldü. Süre bitiminde adres silinmeyince 192.0.2.2 kaldı, kâhin reddetti.
- **10** · İki sürücü ve iki derleyicide kablo kesilince TCP hata sayısı arttı, IP ve DNS önbelleği boşaldı. Bağlantı dönünce yeni kira ve DNS yanıtı geldi. TTL deneyi de geçti. VirtIO izlemden çıkarılınca 5 sn zaman aşımı oluştu.

### Seçici kayıtları

| Bölüm | TABAN | Hedef | rc |
|---|---|---:|---:|
| 1 | 314028c0 | 9 | 2 → 0 |
| 2 | e5164a66 | 4 → 8 | 2 → 0 |
| 3 | 53279488 | 7 | 0 |
| 4 | 321da243 | 5 | 0 |
| 5 | 4f008d6c | 5 | 0 |
| 6 | d9bc500d | 6 | 0 |
| 7 | 1bc88d34 | 5 | 0 |
| 8 | 5531bc89 | 5 | 0 |
| 9 | 90393c6c | 5 | 0 |
| 10 | 15dca5fc | 5 | 0 |

1. bölümün haritalarından sonra 2. bölüm yeni bağımlılıklar ekledi.
Haritalar bir kez daha üretildi. 2. bölümün ilk ölçümünde kılavuz
kaynağını değiştirdiğim için çalışan BELGE15 ile gömülü veri farklıydı.
314028c0 tabanından 1–6 tekrarında dokuz hedefin tamamı, bu dört
hedef dahil, geçti. 3–10 seçimlerinde de BELGE15 iki derleyicide geçti.

Ayrıca e5164a66 tabanından 10. bölüm sonrasında seçilen sekiz hedef
rc=0. Bu kez hem gömülü hem kaynak kılavuz sabit tutuldu.

## Ara tam takım 10

`74975237` üzerinde `make -j10 --output-sync=target test_tumu_olcum`
03.09.14'te istendi. Kilit 04.01.38'de alındı, 04.26.21'de bitti.
267 kapı, 24 dk 43 sn, rc=2. Dayanıklılık 1 dk 54 sn sürdü. İki
kırmızı kapı `calistir_bm_x86_ag_saglamlik_c_aktarim` ve
`calistir_bm_x86_ag_saglamlik_self_aktarim`. İkisinde de statik
e1000'de 450 ms bağlantı kesintisinden sonra beklenen yeniden iletim
gelmedi. İki tanı dizini kaldı.
- **10b** · Statik e1000 için iki saniyelik tolerans, DHCP kaybında hemen kapanış. Kalıcı kesintiyi canlılık yoklamasından bağımsız ölçmek için normal dinleyici kullanıldı. Süreyi 20 saniyeye çıkaran mutasyon yakalandı. İki AG18 kapısı ayrı ayrı rc=0, 100+100 MiB, aynı özet, değişmeyen heap ve sayfalar. Kalıcı kopma iki sürücüde C ve self ile geçti.
- **11** · Mevcut TCP yoklama motorunda ikinci yoklama yanıtlandıktan sonra üç yanıtsız yoklama gerekti. Sıra numarası, ACK, boş yük, tek hata, boş yuva ve bağlı arayüz iki sürücüde C ve self ile doğrulandı. Yoklama süresi sıfırlanınca ilk paket gelmedi, rc=1.
- **12** · Kurulum ve kararlılık kılavuzları, G6 için yalnız gelecek planı, bulgular. İlk lint eski görev listesinden ötürü reddetti. Dalga 68 için 16719a77 değişmezlik denetimi eklendi, beş sentetik yasak yol reddedildi, lint geçti. Dalga 41 kurulum ve sağlamlık, Dalga 54 M.2 geçti. Dalga 46 onay yarışı düzeltildi ve 3× geçti. Panik yazımı blkdebug ile reddedilince iki derleyicide de tek panik ve değişmeyen dosya görüldü. Birleştirme ve teslim ölçümü eklerden sonra.
- **ek1** · USB olmadan üç açılış, oturum yokken parola komutunun reddi, yeni hesap ve değişiklik sonrası oturum, veri FAT denetimi C ve self geçti. Parola değişikliği öncesindeki imaj geri konunca kayıt karşılaştırması rc=1.
- **ek2** · Beş açılışta dört kayıt, öncekilerin içeriği ve sıra numaraları iki derleyicide ölçüldü. Ekleme yerine güncelleme mutasyonu yakalandı. 129022/129022 küme dolu iken tek uyarı, çalışan kabuk, bayt bayt değişmeyen ESP ve temiz fsck. Panik enjeksiyonu toplu koşumda yalnız çökme bölümüne ayrıldı.

| Bölüm | TABAN | Hedef | rc |
|---|---|---:|---:|
| 10b | 74975237 | 5 | 0 |
| 11 | c6c9a236 | 4 | 0 |
| 12 | 85111dd2 | 5 | 0 |
| Ek 1 | 065ec67c | 4 | 0 |
| Ek 2 | 5a42a0ab | 5 | 0 |

## Birleştirme ve teslim denetimleri

`git fetch origin main` ardından `git merge origin/main` çalıştı.
2307d043 ana dalı 14915e5a ile çakışmasız birleşti. Rebase yok.
`git diff --name-only origin/main` 39 yol, bunlardan biri değişmeyen
Claude görev dosyası. Kaynakta yasak bölgelere ekleme yok. Kapsam,
`git diff --check origin/main`, alt Makefile ile lint ve kapı kaydı,
bütçe, seçici, yüzey denetimleri geçti.

Birleşmiş dalda `make -f tests/drivers/Makefile.drivers test-dalga68`
13 bölüm × 2 derleyici, 26/26 geçti. Dayanıklılık süreleri 56,98 ve
56,34 sn. Ayrı `dalga46-kur-onay` tekrar rc=0. Görevde dışlanan
hedefler yüzünden toplu `test-drivers` çağrılmadı.

## Son tam takım

`ed99dce1` üzerinde `make -j10 --output-sync=target test_tumu_olcum`
04.55.12'de kilidi aldı ve 05.16.36'da tamamlandı. **266 kapı, 21 dk
24 sn, rc=0**. Geçici dizin sayısı önce ve sonra 0. İki AG18 aktarımı da
yeniden iletimle geçti. Dayanıklılık toplam 1 dk 54 sn, her derleyicide
2000 komut. İlk ve son canlı heap, boş sayfa, süreç, FD ve soket
ölçümleri eşit. C için (1951504, 45019, 0, 0, 0), self için
(2017120, 44960, 0, 0, 0).

Üç süre bütçesi uyarısı görüldü. `calistir_kem_os_arm_ag` 425 sn,
`calistir_bm_x86_boru` 335 sn ve `calistir_cekirdek_onbellek` 169 sn.
Tavanlar değiştirilmedi. Takımın kendi mevcut atlamaları sürüyor.
Dalga 68'in 26 koşumunda atlama yok. Tam takım toplam iki kez koşuldu.
