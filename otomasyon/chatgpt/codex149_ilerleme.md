# Dalga 149 · H8 · Kurucuyu yeniden çalıştırma

29.12.2026 TSİ 04.57 başlangıç. Linux aarch64, dal `codex/dalga149`, görev
commit'i `3d380ad3` (üstü `27f67468`). Geçici evler ve ölçüm kopyaları bu
ağacın `build/` dizininde. Paralel koşum eki nedeniyle bölüm aralarında
seçicinin işaret ettiği tüm seri şemsiyesi yerine kendi kapılarımı koştum.
`python3 -B tools/kapi/kapi_secici.py --taban 3d380ad3` A'da
`calistir_x86_surucu_seri` seçti. Bu hedef 98, 135, 137 ve 139 gibi
başka dalgaların masaüstü ve QEMU deneylerini de başlatıyor.

## Ön ölçüm ve A · 05.04

- Eski betiklerde `python3 -B tests/surum143/kurtarma.py` ile A1–C9
  iki kabukta 22 yöntem, alt denemelerle 40 başarısızlık. İlk ölçümde
  dar PATH kabuğu da gizledi. Mutlak kabuk yoluyla yeniden ölçtüm.
- Eski D10 ölçümünde kur / güncelle / kaldır için 3 / 12 / 11 adım.
  İki kabukta 101 başarısızlık bildirildi. Buna eski betiğin kararsız
  boş dizin silme sırasından kaynaklanan iz farkları da dahil.
  Kaldırmada klasör taşıma yoktu. Güncellemede ilk silinen üye özetti.
- A1–4 işlem dizini eski ve yeni kimlikleri kaydediyor. Doğrulanmış
  sürümü önce taşı, özeti en son sil, kullanıcı eklerini eski yola koy.
  Salt okunur alt dizinin yazma izni geri verilince kaldırma tamamlandı.
  Eski dizine dönüşte taşıma yönergesi ve yedekten sonra başarılı dönüş var.
- `python3 -B tests/surum143/kurtarma.py -k test_a -k test_d` 12/12,
  75,0 sn. Gerçek adımlar 3 / 13 / 13, iki sıra ve iki kabukla 116
  kesinti. Her birinde kaldırma, kurma, sürüm ve artık denetimi.
  Hedefi erken açma ve hazır sürüm doğrulamasını çıkarma sabotajları
  ayrı geçici kopyalarda birer kırmızı verdi.

## B · 05.05

- Açık dizin tanıtıcısı ile kilit sonrası yolun aygıt ve inode değerleri
  eşleşmiyorsa tanıtıcı kapanıp baştan açılıyor. İki süreç arasındaki
  boru, kaldırmayı tam açma ile kilitleme arasına yerleştiriyor.
- `python3 -B tests/surum143/kurtarma.py -k test_b` 4/4, 1,8 sn.
  Silinen ve aynı adla yeniden oluşturulan dizinde ikinci kilit ölçüldü.
  Kimlik karşılaştırmasını kaldırınca yeniden oluşturma deneyi kırmızı.
  Seçiciye iki belge hedefi eklendi, seri şemsiyesi aynı.

## C · 05.06

- Hedef ve üst yol denetimi, tek satırlık tanılar, kurucu ve girişte
  yalıtılmış Python, sayısal aday karşılaştırması, QEMU gerçek yolu,
  argüman sayısı ve Ubuntu paket adları. Gerçek arşiv deneyindeki G/Ç
  kesintisini PYTHONPATH yerine kurucunun ölçüm kopyasına taşıdım.
- `python3 -B tests/surum143/kurtarma.py -k test_a -k test_b -k test_c`
  24/24, 7,8 sn. C8 dizini ölçmek için dar PATH'te sahte komut kullanır.
  Üst yol yasağını, iki Python yalıtımını ayrı ayrı ve argüman sayısı
  denetimini kaldırmak, sürüm karşılaştırmasını ters çevirmek birer
  kırmızı verdi. Seçici B ile aynı.

## Ek denemeler · 05.07

- Görevde ayrıca adlandırılmış ek havuz yok. Kopyanın ortasında kesinti ve
  kullanıcı notu geri taşınırken kesinti geçti. Kesinti sırasında etkin
  sürümün değiştirilmesi, kayıtsız hazır -y ağacı ve realpath de bulunmayan
  PATH'te iki QEMU tanısı önce kırmızıydı. Bağ değişiminden önce eski ağacı
  da doğruladım, hazır -y ağacını tanıdım ve araç yokluğunu önce denetledim.
  A–C tekrarında 32/32, 10,7 sn.

## D · 05.12

- `make -j1 -f tests/drivers/Makefile.drivers calistir_surum143` geçti.
  Toplam 265 sn. 34/34 yöntem 64,3 sn, ardından gerçek paket provası
  200,8 sn. Her kabukta 3 + 13 + 13 kesinti noktası, noktada iki sıra.
  Ek olarak kopya ortası, kullanıcı notunun geri taşınması ve bağ
  değişiminden önce G/Ç hatası. Prova 23 beklenen ret, sıfır atlama.
- İki üretimde dilde 87 ve sistemde 8 üye bayt bayt aynı. İlk üretimde
  Python tarfile ile 86 + 7 özeti ayrıca hesapladım. Betik içerikleri,
  0755 kipleri ve Kurulum.md eşleşti. Depo okuması kapalı, 14 konak
  komutu ve iki konukta ikişer komut geçti. aarch64 ve x86_64 sırayla
  tek açılış, paket143, kapanış. Güncelleme ve kaldırma sonrası 0 artık.
- Kılavuzun davranış tablosunda 17 yöntem ve gerçek prova işlevlerini
  Python AST ile karşılaştırdım. İlk yardımcı sayımda tablodan önceki
  `test_` öneki de sayıldı. Tablo satırlarıyla birebir eşleşme doğrulandı.
  dash ve bash ile iki betiğin sözdizimi geçerli.

## Kapanış · 05.27 · yaklaşık 30 dakika

İlk `calistir_belge_baglari` denemesi 17 yalın test adını Make hedefi
sandığı için kırmızıydı. Tabloda yöntemleri `Kurucu` sınıfıyla niteledim.
Paket provası artık tablodaki yöntemleri doğrudan sınıfla karşılaştırıyor.
Geçici kılavuzdan `Kurucu.test_a2_bozuk` çıkarıldığında tam bu yöntem
eksik bildirildi. Kullanıcının boş hedefini koruma denemesi de eklendi.

| Son kapı (make -j1) | Sonuç |
| --- | --- |
| `-f tests/drivers/Makefile.drivers calistir_surum143` | 483 sn, 34/34, 116 kesinti sırası, 23 beklenen ret. Paket aşaması 360,1 sn. İki üretim aynı, her iki QEMU geçti |
| `calistir_kitap` ve `calistir_kapi_secici` | 56 sn, 109 koşum, 32 ret, 318 kaynak bağlantısı |
| `calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari` | 8 sn, 949 kapı, 94 gerekçeli istisna, 631 kalıp ve giriş, 138 belge |
| `calistir_uretilenler` | 12 sn, 65 dosya güncel. Türev değişmediği için ayrı yenileme commit'i yok |
| `calistir_chatgpt_kopru` | 210 sn, dil kartı ve 322 test |
| `-f tests/drivers/Makefile.drivers lint` | 27 sn, uyarı yok, 65 türev yeniden doğrulandı |

Son günlüklerde atlama veya uyarı izi yok. Son kılavuzla iki arşivin
86 + 7 üye özetini ayrıca doğruladım. Son üretimin SHA-256 değerleri aşağıda.

- Dil (aarch64) `dd28d6ef1f8200844431f5e866fc6b4c8407ce8bf50eb16015609572531be04d`
- Sistem `6d4684b6602e5f2077270820123f6a12f7d483a14c3ac2da6b3251873b96845e`

Süreç kesintileri ölçüldü. Güç kaybı ölçülmedi. Kullanıcı özniteliği
olmayan dosya sisteminde son iki rmdir arasındaki kesintide boş hedef
kalabilir. Yeni C149 derleyici bulgusu yok. Seçici yalnız listeleme
kipinde kullanıldı. Paralel koşum eki gereği toplu `test_secili`, tam,
geniş ve dayanıklılık takımları çalıştırılmadı. Ana make seri, paket
girdileri en çok -j2, QEMU tek tek. Gerçek kullanıcı evine kurulum,
harici bağlantı, fetch, push, PR ve birleştirme yok.
`git diff --check 3d380ad3` temiz, değişen dokuz dosya görev kapsamında.
