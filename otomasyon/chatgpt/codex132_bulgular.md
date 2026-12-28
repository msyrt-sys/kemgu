Dalga 131 tabanındaki 277 eksik hücrenin 19'u kapandı.
Sayısal karşılaştırmada 0 fark, ek yetki deneyinde 1 davranış farkı bulundu.
258 hücre ve yetki devrindeki 1 fark açık kaldı.

## H1, H5 ve H6

[Ölçülen matris](../../docs/drivers/codex132_matris.md) ile
[önceki matris](../../docs/drivers/codex131_matris.md) aynı 157 simgeyi izliyor.

| Ölçüm | Konak | ARM64 | BIOS | UEFI | ELF x86_64 | ELF ARM64 | Toplam |
|---|---:|---:|---:|---:|---:|---:|---:|
| Taban | 0 | 49 | 45 | 49 | 67 | 67 | 277 |
| Son | 0 | 43 | 40 | 43 | 66 | 66 | 258 |
| Kapanan | 0 | 6 | 5 | 6 | 1 | 1 | 19 |

Önceki BIOS tarifinin yaymadığı _r girişi artık var. Bu değişim B → V
olmadığından 19'a girmedi. JSON ve rastgelelik modüllerinin üç çekirdek
sütununda da eksik simge kalmadı. 43 ayrı simgede en az bir çekirdek eksiği var.
İşlevlerin ayrıntıları [sözleşmede](../../docs/drivers/codex132/SOZLESME.md).

## C132-001 · Başvuru ve ABI

yerlesik.md 65 basamak seçimini, 85 hata ve eksi sıfır sonucunu, 86 kabul
gramerini, 102 önek okumasını ve alt çizgi silmeyi belirtmiyor. 103 konak
kaynağını anlatıyor. 141–150 arasında C yardımcısı yazdir_kesirli yok.
Geçerlilik için C int32_t (0/1), LLVM i1 bildiriyor. Çıplak gövde i1 kullanıyor.

## C132-002 · Donanım ve çıplak çağrı sınırı

ARM mevcut gizli_rndr_var ve gizli_rndr ile çalışıyor. x86 sürücüsündeki
rastgele_x86_donanim_baytlari, Dizi döndüren normal işlev. Çıplak çağrı
E013, normal sarmalayıcı ise --tahliye ile i64(ptr) üretiyor. Gereken
i64(). Özel rx_sayi dışa açık değil. Bu yüzden mevcut rastgele_x86_kaynak
CPUID seçimi kullanıldı. Aynı donanımdan tek sözcüğü alan iki komut ve
CF denetimi çıplak girişte de var. Ayrı bir üreteç, saat veya sabit yedek yok.

## C132-003 · Olağan kullanıcı ELF'i

Olağan surec_elf.py, bağımsız ELF'lere dört kesirli girişin tanımlarını
eklemiyor. Özel kemgu.elf bunları kendi C nesnelerinden alıyor. Dört adı
ortak .kem dosyasına koşulsuz koymak aynı programda çift tanım üretir.
Bu nedenle deney tarifi test/kesirli132/abi.kem dosyasını ekliyor ve
yalnız kendi kullanıcı nesnelerinde donanım FP komutlarına izin veriyor.
Çekirdeğin genel yazmaç kısıtı ve ELF simge denetimi değişmedi.
JSON'un metin_tam çağrısı var olan kem_metin_sayi ile bağlanıyor.
Çıplak metin döndüren çağrı _b üzerinden gidiyor. _r olağan IR'da mevcut
olsa da ELF izin listesinde yok. Yeni deneyler tahliyesiz.

Olağan ELF başına dört kesirli çağrı ve os_rastgele açık. Dolayısıyla
QEMU'da geçen iki program genel kullanıcı tarifi için ek hücre kapatmıyor.
Dalga 131'in kayıtlı ARM uart_echo istisnası C131-002 sürüyor.

## Ölçüm sınırları

SSE ölçümü QEMU TCG'de iki görevle XMM0 ve XMM15'i kapsıyor. Donanım
rastgeleliği deneyleri komut seçimi ve hata davranışını sınar. Kaynağın
entropisi ve fiziksel makine davranışı hakkında sonuç çıkarılamaz.
C karşılaştırmaları varsayılan yerel ayarda yapıldı. Yazım kâhini
seri yardımcısının kullandığı %g ve LF'yi bellekte üretir.

## C132-004 · Dalga 131 ek kanıtında yetki devri

`make -f Makefile -f tests/drivers/Makefile.drivers hedef131-kanit`
tabanda C çağrıları iki argümanlı kaldığı için derlenemiyordu. 87616fc2
ile C131-001'de belirtilen sonuç yuvası ABI'si konakta düzelmiş. Deneyin
iki çağrısına sonuç yuvası verildi. Karşılaştırma ve girdi kümesi değişmedi.

ASan deneyi bu kez `(!c.id) == (!alt.id)` koşulunda durdu.
[DT-BEL-003](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md#dt-bel-003-yetki-ve-bölge-tahsisi)
dinamik isteğin fazla bitlerinin atılmasını söylüyor. Örneğin üst izin 3,
istek 5 için konak yeni kimlik ve izin 1 üretiyor. Çekirdekteki mevcut
kdl_yetki_delege kimliği ve izni sıfırlayıp iptal bayrağını kuruyor.
ARM64 ve BIOS tariflerinden ayrı çıkarılan iki gövde de bu sonucu verdi.
Mevcut gövdeyi değiştirmek Dalga 132'nin yalnız eksik işlev ekleme
sınırının dışında. Bu fark sayısal dönüşüm testlerinden bağımsız.
Zorunlu calistir_hedef131 imzaları denetliyor ve geçti. Ek davranış
kapısı kırmızı. Entegrasyonda konak şemsiyesini de etkiler.

## 1.0 sonrası

Bu görevde ölçüt dışı ek çalışma yok.
