# Dalga 93 · Bulgular

## A · Ölçüm anı

İlk denemede Ayarlar sonrası net çekirdek ölçüleri 7.761.136 ve
7.695.504 bayttı. Fark 65.632 bayt. Bir 64 KiB bölge bloğu (65.584)
ve bölge başlığının (48) toplamına eşit. Kullanıcı sürecinin olay
beklemesi, kabuğun `sistem durum` komutundan çıkmasını garanti etmiyor.
`omur86.olc` artık tek QMP durağında hem kullanıcı beklemesini hem
çekirdekte HLT'yi arıyor. Sonuca göre tekrar yok. Altı uygulamanın
1 ve 4 numaralı kapanışlarında net değer 7.695.504 oldu. Serbest
liste ve küresel bölge eşitliği denetimleri korunuyor.

`kd_dayanim_yokla` kullanıcıya ayrılan sabit sanal aralığı yazıyor.
QEMU'da `masa_dayanim.canli` masaüstü ELF'inin kem_bump ve kem_bos
değerlerinden canlı baytları ölçüyor. Geçici `kabuk_tur_bolge`
bloklarının toplamı `tur_blok`. Aynı duraktaki canlı `cekirdek_qmp`
değerinden bu alanı çıkarınca `cekirdek_net` kalıyor. Ayrı anda alınan
ham seri `cekirdek_heap` da kayıtta ve kararda korunuyor.

## Kararı yineleme

`python3 -B tools/yuk/egilim93.py DOSYA --dakika 480` her dakikanın
sürekliliğini doğrular. İlk 60 örnek yalnız ısınma. Kalan örneklerde
geçen gerçek dakikaya karşı doğrusal eğim ve Dalga 87'nin Newey–West
standart hatasının dört katıyla yaklaşık güven aralığı kullanılır.
Çerçevede azalma, diğerlerinde artış yönünde aralık sıfırı dışlarsa
KIRMIZI (1). Üst sınır dakikada 64 bayt, 64 dakikada bir sayfa veya
saatte bir tanıtıcı artışını dışlamıyorsa ÖLÇÜM YETERSİZ (2).
Kullanıcı ölçümü yoksa da bu karar verilir. Diğer sonuç BÜYÜME
GÖRÜLMEDİ (0). Eksik veya kesintili kayıt reddedilir.

## Seri konsolda iki günlük komut

Hazırlık ve konuk komutları için [Dalga 87](codex87_kabul.md).
1024×768 masaüstü açıkken operatör tek seri konsolu sırasıyla iki kez
24 saat kullanabilir. Aynı dizini yalnız aynı deneye ayırın.

```sh
python3 -B tools/kosucu/seri93.py --seri "${SERI:?}" \
  --ssh "${SSH_KOMUTU:?}" --indir "${HTTPS_KOMUTU:?}" \
  --dizin build/seri93 --dakika 1440
```

İlk aşamada her dakika on adımlı seri masaüstü turu, ikincide ayrıca
SSH, HTTPS ve RAM dosyası sınanır. Seri tanıklar `H6`, `MASA KAYIT ACIK`,
`MASA KUYRUK`, `MASA ISLENDI`, adım başına dört `EKRAN OZET`,
`MASA KAYIT KAPALI`, `DAYANIM t=`, `SAYFA` ve `KAYNAK`. Hizmette
`DALGA41 SSH OK`, `indir tamam 17` ve iki sıfır çıkış aranır.
Kesilirse başlangıç ekranını geri getirip aynı komutu verin. Tamamlanan
aşama yeniden doğrulanır. Kısmi dosya saklanır, kesintisiz süre için
yarım aşama baştan alınır. Seri kipte QMP ve canlı kullanıcı sayacı
yoktur. Bu nedenle tam H4 kanıtı vermez. Fiziksel deneme yapılmadı.

## A · Gerçek kayıtlar

İlk saatten sonraki 420 nokta. Her hücre dakikadaki eğimi ve yaklaşık
güven aralığını gösterir. Kayıtlar [hizmet](codex93_hizmet.jsonl) ve
[ilk masaüstü](codex93_masa_ilk.jsonl).

| Kaynak | Hizmet | İlk masaüstü |
|---|---:|---:|
| Ham çekirdek, bayt | 0,372 [−143,931, 144,675] | −109,126 [−354,332, 136,080] |
| Net çekirdek, bayt | 0 [0, 0] | 0 [0, 0] |
| Kullanıcı, bayt | 0 [0, 0] | 0 [0, 0] |
| Boş çerçeve | 0 [0, 0] | 0 [0, 0] |
| FD | 0 [0, 0] | 0 [0, 0] |
| Soket | 0 [0, 0] | 0 [0, 0] |
| TCP yuvası | 0 [0, 0] | 0 [0, 0] |

Ham sayaçlar için ÖLÇÜM YETERSİZ, diğerleri için BÜYÜME GÖRÜLMEDİ.
İki dosyada da genel karar rc 2. Net çekirdek 1.697.184 ve 7.695.504,
kullanıcı 1.689.232 ve 1.820.608 bayt. Boş çerçeve 106.948 ve 90.547.
Hizmetin eski Dalga 87 kararı yeşil. İlk masaüstü denetimi sekiz saat
sonunda kabuğa döndükten sonra echo örneklerinde durdu. Net hesabı
kullanıcı süreci yokken de HLT anında yapmak bu evreyi eşitledi.
