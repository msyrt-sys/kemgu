# Dalga 173 · H6 hız ölçümü

29 Aralık 2026, İstanbul. Dal `codex/dalga173`, taban `272a7394f`.
Paylaşımlı koşum eki gereği tam, geniş ve uzun takımları başlatmadım.
Her bölümde `python3 -B tools/kapi/kapi_secici.py --taban 272a7394f`
ile seçimi önce sorguladım. Tam takım seçilirse bölüm kapılarını doğrudan koştum.
İndirme yapmadım. Konakta derleyici, LLVM, OVMF ve QEMU 8.2.2 hazırdı.

## A · 18.03–18.21

- Dalga 115 komut sayacı, 93 açılış işaretleri, 51 sürükleme, 111 bellek
  ve TCP düzenekleriyle iki ayrı tek vCPU oturumu. QMP ve PCAP ile çapraz
  denetim. İki süreç takımı aynı anda koşmadı.
- İlk denemelerde `>=` ayrımı, tamsayı dönüşümü ve eklentinin anahtar=değer
  parametreleri düzeltildi. Açılışın `TAHSIS PANIK` bellek satırını panik
  sayan denetim kabuk çıktısına taşındı. Beklenen #PF yalnız ilgili ELF'i bitirdi.
- `tools/hizos/olc.py` 35 kayıt, rc 0, 31,93 sn, atlama yok. Ham kayıt
  `build/h173/a2.log`. FAT sektör arama 51.065.686 komut. Üç diskin
  her birinde 32 istek, 131.072 bayt. Her iki TCP yönü 65.536 bayt.
  32 süreç dört sekizli grup. 32 yuva deneyi gerçek seçiciye yapay maske verir.
  Seçici `test_tumu` istedi.

## B · 18.21–18.22

- Konak aarch64, /boot altındaki NVIDIA çekirdekleri kullanıcıya kapalı.
  Aynı x86_64 OVMF konuğunda hazır Linux bulunmadığından alt sınırı seçtim.
  Ham A kaydından 30 oran hesapladım. Sıralı istekte 8×, dağınıkta 1×,
  TCP veri çerçevesinde 47/45. QMP görüntüsünde değişen piksel başına
  sunum 3,769–240,629×.
- `oranlar` üç ayrı bozmada tek baytlık sunumu, tek dağınık isteği ve
  tek TCP çerçevesini reddetti. Sağlam girdi rc 0. Seçim `test_tumu`.

## C · 18.23–18.26 · FAT

- Son sektör izini yalnız tek zincir yürüyüşü boyunca tutuyorum. Arama,
  sonraki ve yeni değer okuma toplamı 64.948.240 → 18.516.918 komut.
  Aynı 35 iş rc 0, 72,52 sn. TCG süresi donanım hızı değildir.
- `bash otomasyon/chatgpt/dogrula.sh tests/drivers/fs/fat32_sektor_test.kem`
  geçti. LBA eşitliğini geçici olarak hep doğru yapınca derleme geçti ama
  çalıştırma exit 2 ile yakaladı. Geri alınca tekrar geçti. Seçim tam takım.

## C · 18.26 · Masaüstü

- Boşluğun seçim ve arka plan işlemlerini koruyup glif çağrısını atladım.
  Kaydırmada gövde ve glif 5.926.857 → 4.081.929 komut. Dört karede
  alan ve değişen piksel sayısı aynı. 35 iş, 68,47 sn, rc 0, seçim tam takım.
  Karşılaştırma için görev çubuğu dışındaki RGB özetini de kaydettim.

## D · 18.27–18.31 · Kapı

- `make -j1 calistir_hizos173` ile iki ayrı kaynak geri alma deneyi.
  Yalnız eski masaüstünde 1.635.448 > 800.000 glif komutu, yalnız eski
  FAT'ta 51.065.686 > 2.000.000 arama komutu. İkisi de beklenen nedenle rc 2.
  FAT anahtarları 5156b5ad9096 ve 5ccf151a1de1. Dört karenin görev çubuğu
  dışındaki RGB özetleri üç koşuda birebir aynı. İki onarım birlikte
  35 ölçüm ve sekiz bozma, 36,44 sn, rc 0. Ham kayıtlar `build/h173/`
  içinde `geri-masa.log`, `geri-fat.log` ve `ci-calistir_hizos173.log`.
- Bağımsız x86 sınıfı ekleyince kapsam dışındaki bellek tablosu haklı
  olarak reddetti. Deney, diğer masaüstü ölçümleri gibi sürücü alt
  yapımındaki seri QMP altında. Kökten ayrı çağrı da var. İlk denemede
  kökte boş seri hedef oluştu, bağı yalnız alt yapımda kurunca kayıt ve
  bütçe geçti. Sabotaj envanteri bayat, kapanışta aracıyla üretilecek.
  Haritalar yenilenene kadar seçici tam takım istedi.
- Hazır konak tanımını korumak için doğrudan make çağrılarında
  `-o selfhost/konak.kem` kullandım. Kök yapım dosyası değişmedi.

## Belge envanteri

`tools/kapi/belge_baglari.py` yalnız depo kökünü ve `belgeler/` dizinini
sayar. Bu dalgada orada yeni sayfa yok. Üç çalışma belgesini TSV'ye
yazınca denetim üçünü de fazla buldu. Bu nedenle
`docs/drivers/codex173_belgeler.tsv` yalnız başlığı içerir.

- [H6 hız özeti](../../docs/drivers/codex173_hiz.md) masaüstü ve çekirdek geliştiricilerine.
- [Bulgu kayıtları](../../docs/drivers/codex173_bulgular.md) sürücü ve çalışma zamanı geliştiricilerine.
- Bu ilerleme notu entegrasyon sorumlusuna.

## D · 18.33–18.40 · Doğrulama ve ek deneyler

- Kök graf alt yapımda okunan `is.kem` dosyasını ilk üretimde görmedi.
  Gerçek girdileri hem seri şemsiyede hem bağımsız hedefte bildirdim.
  `python3 -B tools/sabotaj/denetle.py --yaz` ve
  `make -j1 uretilenler_yenile` ile yenilenen iki dosya yalnız
  `dd867c99b` commit'inde. 65 türev yeniden denetlendi, fark yok.
- `calistir_kapi_kayit`, `calistir_kapi_kapsam`, `calistir_kapi_butcesi`,
  `calistir_uretilenler`, `calistir_sabotaj158`, `calistir_tarif_tasinabilir`,
  `calistir_belge_baglari`, `lint` ayrı ayrı rc 0. Belge envanteri
  düzeltmesinden sonra `make -j1 -f Makefile -f tests/drivers/mk/154-belge.mk calistir_belge154`
  ve doğrudan bağ kapısı geçti. Bütçede 58 koşucu sınamasından
  shellcheck isteyen biri araç bulunmadığı için atlandı. Sabotajda 23
  birim geçti, 820 kayıt ve 96 çözülemeyen aday var, hata yok. İkisi
  deney çekirdeğine sayaç ekleyen iki metin değişimimiz. Önceki geniş
  koşum kaydı olmadığından yerleşim ve yaş doğrulanamadı.
- `calistir_bm_x86_surec` 10 açılış 209 sn, `calistir_x86_bolum_kesinti`
  iki tohumda 20 kesinti 100 sn, `calistir_x86_akicilik89` 60 saniyelik
  boşta ölçüm dahil 107 sn. Üçü de rc 0.
- Ek deneyde son dilim girişinden bir sonraki sistem çağrısına kadarki
  16 dönüş toplam 624 komut. Son hız kapısı 41,62 sn. Ayrıca
  `make -j1 KEMGU_ELF_ONBELLEK=0 KEMGU_CEKIRDEK_ONBELLEK=0 calistir_hizos173`
  137,09 sn. İkisinde 35 ölçüm ve 8 bozma geçti. Önbellekli, önbelleksiz
  ve iki geri alma dahil beş koşunun dört ayrı RGB özeti eşleşti.
  TCG süresi donanım hızı değildir.

## Teslim · 19.02

- 18.35–19.01, `KEMGU_ELF_ONBELLEK=1 make -j1 -o selfhost/konak.kem test_secili TABAN=272a7394f`
  1.598 sn, rc 0. `build/h173/secili.log` içindeki 14 seçim aşağıda.
  Hız kapısı seri QMP altında 31,42 sn, 35 ölçüm ve 8 bozma geçti.
- `calistir_arm_masa103` beş senaryo, `calistir_belge_kapisi`,
  `calistir_bm_x86_belge15` 178 komut, `calistir_bm_x86_surec` 10 açılış,
  `calistir_chatgpt_kopru` kart ve 322 test, `calistir_kapi_kayit`,
  `calistir_kapi_secici`, `calistir_kullanici_metin`, `calistir_sabotaj158`,
  `calistir_senaryo167`, `calistir_x86_akicilik89`, `calistir_x86_bolum_kesinti`,
  `calistir_x86_surucu_seri`, `calistir_yol166` geçti.
- GOP 144 kare. ARM, PS/2 ve USB'de ayrı ayrı 2.000 basma, bırakma
  ve yazma, sıfır hata. Dört çözünürlükte iki ölçek, her birleşimde
  22 piksel bozması. ARM açılışındaki üst bellek öz sınaması 1 GiB veya
  daha az RAM nedeniyle atlandı. Yeni H6 ölçümlerinde atlama yok.
- Tabanla karşılaştırma 23 dosya, yalnız görev kapsamı.
  `git diff --check 272a7394f` temiz. Tam, geniş ve dayanıklılık takımları
  çalıştırılmadı. Birleştirme, dal değişikliği, push veya PR yapılmadı.
