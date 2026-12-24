# H5 ve H4 kabul koşusu

Depo kökünde, aynı anda yalnız bir hedef seçin. QEMU kipinde araç geçici
bir disk imajı ve anahtarlar üretir. SSH, HTTPS ve DNS eşleri yalnızca
127.0.0.1 üzerinde dinler. Kullanıcı ağı dışarıya kapalıdır. Konukta
10.0.2.100 adresine giden üç bağlantı bu eşlere yönlendirilir.

| Komut | Kullanım |
|---|---|
| `make -j1 calistir_kabul_egilim` | Kök takımda yalnız yapay günlük sınaması |
| `make -j1 calistir_kabul_10dk` | Seçiciye kayıtlı QEMU provası, sonuç KISA |
| `make -j1 kabul_2s` | Dayanıklılık sınıfında tek konuk, 120 gerçek dakika |
| `make -j1 kabul_24s` | Aynı QEMU iş yüküyle 1440 gerçek dakika |

## Seri kip

Bu kipte ağ ve deney uçları koşudan önce hazırlanır. Seri kabuk açık
olmalı. 1024 × 768 ekranlı masaüstü H6 turunun başlangıç durumunda ve
tek kullanıcı süreci olmalı. Konukta güvenilen sunucu anahtarı, istemci
anahtarı, HTTPS kök sertifikası ve DNS ayarı önceden bulunmalı. İki
komutu da **konuk** çalıştırır. SSH komutu, çıktısı bir satır
`DALGA41 SSH OK` olan oturumu açar. İkinci komut, sonundaki tek LF
dahil 17 baytlık `KEMGU87 HTTPS OK` yanıtını `/ram/indir87.bin`
yoluna indirir. Her iki komut için de ELF adı ve çıkış kodu denetlenir.

```sh
python3 -B tools/kosucu/kabul87_kos.py --dakika 1440 \
  --seri "${SERI:?115200 baud konsol veya unix soketi}" \
  --ssh "${SSH_KOMUTU:?baslat ile ssh.elf komutu}" \
  --indir "${HTTPS_KOMUTU:?baslat ile indir.elf komutu}"
```

Seri kipte her iki komutun örneği `tools/kosucu/kabul87_kos.py`
dosyasının QEMU dalındadır. Adresler ve yollar kurulan ortama göre
seçilir. Gizli anahtar içeriği komut satırına yazılmaz. Seri kipi ayrıca
`.seri` uzantılı ham iletişim kaydı bırakır. Bu yerel kayıt paylaşılmadan
önce incelenmelidir.

## Gözlem ve karar

Her tur SSH ve indir süreçlerinin kapanmasını, indirilen veriyi, geçici
dosya yazma, okuma ve silmeyi, ardından H6 masaüstü turunun dört ekran
bölgesini sınar. Dakika sonunda `dayanim 1`, `sistem durum` ve
`ps -kaynak` sayaçları alınır. Konak monoton saatinden geçen süre
`gecen_sn`, Unix zamanı `zaman`, konuk sayacı `konuk_ms` alanındadır.
`cpu_us` masaüstü sürecinin birikimli işlemci süresidir. Artması olağan
olduğundan bu sayaç süreklilik denetiminde kullanılır.

Her dakika ayrı bir JSON satırı diske aktarılır. Başlarken basılan
`build/kabul87/*.jsonl` yolunu saklayın. Kesinti sonrası program yeni
adla BAŞTAN başlar. Kısmi kayıt korunur. Konuktaki rastgele RAM dosyası
kaybolursa, açılış tekrarlanırsa, PID değişirse veya sayaçlar geri
giderse koşu başarısız olur. Eksik dosya başarı sayılmaz. Tek bir dosya
için kararı yeniden üretmek üzere aşağıdaki komutu kullanın.

```sh
python3 -B tools/yuk/kabul_egilim.py "${KAYIT:?JSONL dosyası}" --dakika 120
```

24 saat için 1440 girin. İlk 60 dakika süreklilik denetimine girer,
eğime katılmaz. Kalan turların sıra numarasına göre en küçük kareler
eğimi hesaplanır. Çekirdek yığını (bayt), açık tanıtıcı, TCP yuvası ve
soket sayısında artış, boş çerçevede azalma olumsuz yöndür. Her kaynak
için sınır o serinin artıklarından bulunan Newey–West standart hatasının
dört katıdır. Bartlett ağırlığı ve örnek sayısının küpkökünün tam kısmı
kadar gecikme kullanılır. Dört katsayısı sabittir. Bayt veya adet
cinsinden sınır ölçüme göre değişir. En az bir olumsuz eğim kendi
sınırını aşarsa sonuç KIRMIZI olur. Gürültü yüksekken kısa bir gözlem
küçük bir sızıntıyı ayıramayabilir. KISA kararı yalnız iş yükünü ve
sürekliliği doğrular.
