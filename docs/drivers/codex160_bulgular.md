# Dalga 160 · Açık belgelerin tanıları ve kılavuz penceresi

## C159-003 · Tüketicinin tanıları

Taban `2f147f5bb` ile eski yedi Node sınaması geçti. Yeni oturumda
`yan.kem` içindeki `ölç` adı yalnız bellekte değiştiğinde `ana.kem` iki
T002 beklerken listesi boş kaldı. İstek beklemeyen belgelerdeki erken
dönüşü kaldırınca aynı sınama bu defa kaydetme trafiğinde didClose ve
didOpen buldu. Güncel istemci kayıt desteğini initialize sırasında
bildiriyor. Sunucu isterse didSave ile metni de gönderiyor. Sayısal
textDocumentSync 2 ile değişiklikler sürüyor, didSave gönderilmiyor.

İki dosyayı peş peşe değiştirirken yalnız son listeye bakmak yetersizdi.
İlk düzeltmede tüketicinin listesi geçici olarak boşaldı, sonra doğru
T002 geldi. KEMGU açma, değişiklik ve kayıtta önce tüketicileri, son
olarak değişen belgenin kendisini yayımlıyor. Kapatmada önce kapatılan
belgenin boş listesini gönderiyor. İstemci sürümsüz yanıtları oturumdaki
gönderim sırasına göre eşliyor. Daha sonra düzenlenmiş bir tüketicinin
sırası gelmeden eski tanıyı göstermiyor. Açık ve güncel bir belgeye
bekleyen bildirim olmadan da tanı veya boş liste gelebiliyor.

Kapanan ya da VS Code'un silindiğini bildirdiği belge izleme dışına
çıkıyor. Bilinmeyen URI için tanı koleksiyonu değişmiyor. Aynı URI
yeniden açıldığında önceki belge nesnesi kullanılmıyor. Sürüm içeren
yayınlarda sürüm de eşleşmeli. Sürümsüz yayınların sırasını değiştiren
üçüncü taraf sunucular için eski yanıtı kesin ayırt etmek mümkün değil.
Dışarıdan yapılan dosya değişiklikleri izlenmiyor.

Gerçek `build/kemgu --lsp` oturumunda tanım isteğinin yanıtı bir önceki
yayın grubunun sonunu belirliyor. Dosya ağacı doğrudan tüketici,
yeniden dışa aktaran ara modül, dolaylı tüketici ve ilgisiz belgelerden
oluşuyor. Yeniden başlatma sonrası diskteki bozuk metin yerine bellekteki
düzeltilmiş metinle açılış doğrulandı. VSIX arşivi geçici bir kullanıcı
dizinine açıldı. VS Code API'si taklit edildi, başlatıcı ve sunucu gerçek.
Grafik arayüz çalıştırılmadı.

```sh
python3 -B tools/surum/vsix.py editor/kemgu.vsix
make -j1 calistir_duzenleyici160 calistir_lsp_test
python3 -B tests/lsp153/sabotaj.py
```

## C157-007 · Başlık, düğme ve renkler

Tabanda `3af4ca46a` düzeltmesi zaten var. İlk kök koşumu bayat
`belgeler/KAPI_YUZEY_HARITASI.md` nedeniyle konuk açmadan durdu.
Aynı tarifin doğrudan QEMU koşumunda 320×200 pencere ve klavye adımı geçti.
Bu yüzden tabanda eski görüntü kusuru tekrarlandı denemez.

Kâhin sağ üstteki düğme konumunu pencere genişliğinden, dört piksellik
boşluktan ve 22 piksellik kenardan hesaplıyor. Başlık 28 piksel. İçine
ortalanan düğmenin üst payı üç piksel. Kılavuz örneğinde düğme
[262,284) × [27,49) bölgesinde. Kırmızı zemin b91c1c üzerinde ortadaki
10×10 alanın iki beyaz köşegeni var. Odaklı başlık 326fb2, odaksız
başlık 384c65, kenar 72839a ve gövde 17283b. Kabul koşulu 64.000 pikselin
tamamının eşitliği. Süre dolarsa ilk farklı pikselin koordinatı ve iki
renk raporlanıyor. Beklenen görüntü için konuk karesi okunmuyor.

`tests/lsp160/pencere.py` sabit örnekte başlığın tamamını ve bitişik
pikselleri mutlak koordinatlarla sınar. Ayrı odaksız örnek küçültme
düğmesini de kapsar. `python3 -B tests/lsp160/boz.py` geçici kopyalarda
aşağıdaki hataları ayrı ayrı doğruladı.

| Bozma | Beklenen ret, her biri rc=1 |
| --- | --- |
| Kuyruk boşken yayını at | beklemeyen belgeye yayın kayboldu |
| Eski sürümü kabul et | eski sürüm güncel tanıyı sildi |
| Düğmeyi sağa kaydır | pencere (262,27) beklenen b91c1c görülen 326fb2 |
| Eski kırmızıyı kullan | pencere (262,27) beklenen b91c1c görülen ba4c58 |

## C160-001 · Ekran görüntüsü sınamasının pencere verisi eksik

`dalga42-ekran-goruntusu` gerçek konuk açıldıktan sonra
`tests/drivers/disk/dalga42_ekran_kahin.py:69` satırında durdu.
`duvar=True` kolu üç elemanlı `(1, 64, 64)` bilgisini
`tests/qemu/masa_model139.py:84` konumunda beş alana ayırmaya çalışıyor.
Ortak `kare` çağrısı ancak 75. satırda yapılacaktı. Çağıran ve model
kapsam dışında. Aşağıdaki deneme, tabanın ortak kâhinini başa alarak
QEMU olmadan aynı hatayı veriyor.

```python
from dalga42_masaustu_kahin import ekran
ekran(None, ((1, 64, 64),), 1, (0, 0), {1: ['> ']}, 'başlangıç',
      gen=1280, yuk=776, duvar=True)
# ValueError: not enough values to unpack (expected 5, got 3)
```

## C160-002 · Boşta koşumda seri kabuk kurucusu

`tests/drivers/disk/dalga41_bosta_qemu.py:103` tek bağımsız değişkenle
`SeriKabuk(bag)` çağırıyor. `tests/qemu/seri_akis.py:6` içindeki kurucu
`surec, cikti` istiyor. Kısa deneyde konuk açıldı, ilk masaüstü
karşılaştırmasından önce `TypeError: SeriAkis.__init__() missing 1 required positional argument: 'cikti'`
alındı. İki dosya da kapsam dışında. Altı saatlik koşum yapılmadı.

## Ortak çizimi kullanan kapılar

Liste, `kare` işlevini doğrudan ya da `ekran`, `pencere_kos` ve
`terminal_kos` üzerinden çağıran senaryoları kapsıyor. Yalnız fare
hareketi, yazı veya renk sabiti alan içe aktarmalar bu çizimi çalıştırmıyor.
Sürücü hedeflerinde `make -j1 -f Makefile -f tests/drivers/Makefile.drivers`,
kök hedeflerde `make -j1` kullanıldı. Her satır ayrı koşum. Süreler
paylaşımlı makinede duvar saati, performans eşiği değil.

| Hedef ve kip | Sonuç | sn |
| --- | --- | ---: |
| calistir_bm_x86_belge15 | Tabanda doğrudan tarif geçti, son kök koşumu ilerleme notunda | 508 |
| calistir_bm_x86_ekran_fare_bolum_ps2 | 10 tur ve masaüstü geçti | 379 |
| calistir_dalga33_x86 DALGA33_X86=pencere | Geçti | 21 |
| calistir_dalga33_x86 DALGA33_X86=terminal | Geçti | 22 |
| calistir_dalga36_terminal | Geçti | 29 |
| calistir_dalga36_tus | Geçti | 40 |
| calistir_dalga36_fare | Geçti | 24 |
| calistir_dalga37_masaustu | build/dalga37 oluştuktan sonra geçti | 30 |
| dalga41-oturum | Geçti | 66 |
| dalga41-durum | Düzeltmeden sonra 2 × 32 örnek geçti | 86 |
| dalga41-bosta | Kısa deney C160-002 | 5 |
| dalga42-odak | Geçti | 14 |
| dalga42-islemler | Geçti | 17 |
| dalga42-cizim | 12 kare geçti | 15 |
| dalga42-dose | Geçti | 16 |
| dalga42-ekran-goruntusu | C160-001 | 12 |
| dalga42-ssh | Geçti | 43 |
| dalga42-saglamlik DALGA42_SURE=15 | Pencere ve kısa bellek deneyi geçti | 38 |
| dalga43-profil | İki kip geçti | 62 |
| dalga43-etki-olcum | 3 × 2 × 12 kare geçti | 111 |
| calistir_kem_os_arm_ag | İki RAMFB senaryosu ve ana kapı geçti | 609 |
| calistir_dalga33_arm DALGA33_ARM=masaustu | Geçti | 88 |
| dalga42-arm | Geçti | 102 |
| yedi97 | İlk oturum geçti | 32 |

`yedi97` için ikinci makefile `tests/drivers/mk/97-belge.mk`.
Dayanıklılık takımını başlatmadan onun iki tüketicisinin pencere
adımlarını kısa süreyle çağırdım. Boşta denemesi için
`python3 -B tests/drivers/disk/dalga41_bosta_qemu.py build/codegen build/d160/bosta.jsonl --sure 30 --ornek-aralik 5 --kullanim-aralik 15 --masa-aralik 30`
kullanıldı. Kısa sonuçlar 30 dakikalık veya altı saatlik dayanıklılık kanıtı
sağlamıyor. Ayrıca konakta `tests/qemu/sabotaj146.py` iki pencere bozmasını
da yakaladı.

ARM kapılarının her birinde beş açılışta RAM en çok 1 GiB olduğu için üst
bellek deneyi atlandı. Aynı günlüklerde “atlandi” içeren beş veri satırı daha
var. RAMFB sınamaları her üç kapıda da çalıştı. Yeni bir QEMU kapısı
eklenmediği için `tools/kosucu/bellek.tsv` değişmedi.

### Kurulu görev çubuğu

İlk `dalga41-durum` koşumunda iki pencere doğruydu, ancak görev çubuğu
karşılaştırması süreyi doldurdu. `masa_cubuk` ölçümleri yalnız sekmeler
bittiğinde yeterli alan varsa çizer. 640 pikselde ölçüm başlangıcı 272,
sekme sonu bir pencerede 184, iki pencerede 360. Kâhin artık ikinci
sekmenin tamamını koruyor ve tek sekmede iki yüzdeyi ipucu rengiyle
arıyor. Karşılaştırma yine çubuğun tamamında. Ek QEMU deneyinde her iki
kurulu disk imajında önce iki sekme doğrulandı. Ardından (452,140)
noktasından ikinci pencere kapatıldı. Tek sekmede disk %2 ve %40,
bellek iki durumda da %33 olarak piksel piksel doğrulandı.
