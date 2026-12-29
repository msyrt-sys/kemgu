# Dalga 126 uygulama ve sınama sırası

Taban e52574b8. Tüm yama yolları depo köküne göre. Öneriler yalnız
build/oneri altındaki kopyalarda denendi. N hız ölçümüne B ve C dahil
değil. D ayrı bir belge üretimi onarımı.

1. N126_01.patch ile N126_14.patch arasını artan numarayla uygula.
   N ile birlikte test/buyume124/bilinen.tsv içindeki C124-001 ve
   C124-008 satırlarını kaldır. Teslim dalındaki derleyici değişmediği
   için iki kayıt da burada kalıyor.
2. Modül tasarımını değerlendirmek için N üstüne B126_01.patch,
   B126_02.patch ve B126_03.patch sırasıyla gelir. B126_01 ağaç
   arşivi, B126_02 açık yığınlar, B126_03 yıldızlı ön okuma.
   [Modül ölçümlerinde](MODUL.md) CPU maliyeti ve ayrı bağlamlar var.
3. C126_01.patch N veya NB üstüne gelir. [Sınırlar](SINIRLAR.md)
   büyüme koşulunu ve kalan riskleri gösteriyor.
4. D126_01.patch bağımsızdır. İlgili üretici ve tanı kitabı izinli
   kapsamın dışında. [Kapı notu](KAPILAR.md) ayrı kopyada yapılan
   sınamayı anlatıyor.

## Hız dizisinin dayanakları

| N126 | C124 | İşlem ve geçerlilik koşulu |
|---|---|---|
| 01 | 001 | cv_esle ve cc_idx eklenen çeşitleri sorgudan önce işler. cv_ilk ve cvc_snr yük sırasını korur. |
| 02 | 002 | oz_sira anahtarı oz_dug. Modül adı yazılırken yalnız oz_onek değişir. |
| 03 | 003 | tn_yer_dizin anahtarı tn_ad. Aynı adlarda boş yer öncelikli, diğer durumda son yer geçerli. |
| 04 | 004 | pa_sira_bul son düğümü bulur. Önceki örnekler pa_base altında kalır. Tip uyuşmazsa önceki yuvalara aynı sınıra kadar bakılır. En çok 32 etkin yuvada doğrudan tarama. |
| 05 | 005 | fg_ilk kesin artan ön bölümü ikili, geri kalanını sırayla arar. Yeni örnek aynı düğümü ekleyebilir. fg_ad değişse de fg_nd değişmez. |
| 06 | 006 | uye_dizin ve mod_dizin yalnız doğru modüle bakar. bag_dizini ayrıştırmada takma ad tamamlandıktan sonra ku_tak üzerinden kurulur. Kapsam ve seçili ad süzgeçleri korunur. |
| 07 | 008 | ky_govde_sifirla her yeni gövdede hazır bitini de temizler. Boş sonuç geçerlidir. |
| 08 | 009 | desen_dizin ve desen_alan_dizin desen düğümlerini saklar. Alanların bildirim sırası korunur. |
| 09 | 010 | rt_dizin bildirim, rt_sira_dizin yürüyüş düğümüne bağlıdır. Nitelikli ad ve ön ek ilgili satırdan okunur. |
| 10 | 011 | gen_isaretli_mi mevcut gnd_x ile gen_node üyeliğini sınar. |
| 11 | 013 | pg_parca doğrudan iç modülleri biriktirir. parse_program sonunda birleştirilip boşaltılır. |
| 12 | 014 | om_kok yalnız üst bağlantıyı aynı ağacın atasına taşır. Kök ve ömür verisi korunur. |
| 13 | 015 | lin_anahtar ilk adı tutar. lin_idx son eşleşmeden geriye doğru canlı lin_ad ve lin_basla koşullarını sınar. Kapalı gölge dış bağlamayı saklamaz. |
| 14 | ortak | kh_bos_tablo bilinen kapasiteyi başta ayırır. Anahtar ve arama sırası değişmez. |

Her Ayr yeni dizinlerle başlar. Dzn için değişmez, boy'a kadar her
anahtarın ilk konumu ve sıralı eşleşme zinciridir. dz_ilk ve dzt_ilk
yalnız yeni son eki ekler. İlk kurulumda, kısalma görüldüğünde veya
2n + 16 kapasiteyi aşınca dz_hazirla baştan kurar. Boş dizide sorgu
doğrudan yok döner. Aynı uzunlukta anahtar değiştirme ya da sorgular
arasında kısaltıp yeniden doldurma bu kanıtın dışında. Bu nedenle
değişen lin_ad dizisi anahtar olamaz. Modül ve generic geçişlerinde
güncellenen değerler konumdan tekrar okunur.

dizin126.py 33 kaydın ardından sorgular. 35 öğeli program aynı tabloda
eklemeyi, 131 öğeli program yeniden kurmayı zorlar. İki program da
gölge kapatır, pa_base değiştirir ve gövdeyi sıfırlar. Her boy için
bir temiz ve bir bozuk ikili kurulur. Bozuk kopyada son güncellemeler
birlikte atlanır. 16 denetimden birinin bile hata bildirmemesi deneyi
düşürür. Ayrıca 11 kaynak ailesinin geçerli ve hatalı örnekleri iki
kipte tabanla karşılaştırılır. [Ölçümler](OLCUM.md) her adayın ayrı
kazancını ve dört birleşik ölçümü verir.

## Tekrar çalıştırma

Depo kökünde mevcut build/codegen, build/kemgu, build/kdl_runtime.o ve
selfhost/konak.kem gerekir. Her komut öncesinde MemAvailable en az
10 GiB olmalı. deney126.py geçici kopyada her adımı git apply --check
ile doğrular, uygular ve iki kuşak IR baytlarını karşılaştırır. LTO
bağlantısı için --lto ve build/kdl_runtime_lto.o kullanılır.

```bash
ulimit -s 8192
systemd-run --user --scope -p MemoryMax=2G -- python3 -B tools/derleme/deney126.py N --esle
systemd-run --user --scope -p MemoryMax=2G -- python3 -B tools/derleme/deney126.py NB --say
systemd-run --user --scope -p MemoryMax=2G -- python3 -B tools/derleme/deney126.py NBC --esle
systemd-run --user --scope -p MemoryMax=2G -- python3 -B tools/derleme/sinir126.py
systemd-run --user --scope -p MemoryMax=2G -- make -j2 -f tests/drivers/Makefile.drivers calistir_buyume124
```
