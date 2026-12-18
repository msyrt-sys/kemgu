# Konukta IR'dan x86_64 ELF'e

Bir KEMGU konuğu, kayıtlı kaynak dosyasından yeni bir kullanıcı
programı üretebilir. Düzenleyicide F5 bu üç adımı yürütür. Aynı
adımlar kabukta ayrı ayrı izlenebilir.

1. `kemgu.elf --llvm` ile kaynak dosyasını oku ve IR'ı kaydet.
2. `ir.elf girdi.ll yeni.elf` ile yeni bir dosya oluştur.
3. Oluşan ELF'i `calistir` ile başlat. Çıkış kodunu ve çıktıyı kontrol et.

[Kurulum ve örnek](../../belgeler/KEMGU_OS_Kullanici_Kilavuzu.md) ·
[Ölçümler](dalga55_olcum.md) · [ARM64 değerlendirmesi](dalga55_arm64.md)

## Girdi sözleşmesi

[Üreteç](../../test/kullanici/parcalar/ir_elf.kem), self-host
derleyicisinin `--llvm --mimari x86_64-none` ile yazdığı satır
düzenini okur. Hedef üçlüsü `x86_64-unknown-none-elf`. Genel LLVM
sözdizimi, keyfî beyaz boşluklar ve LLVM iyileştirme geçişleriyle
yeniden biçimlendirilmiş girdi kapsam dışında. Kaynağı bilinen
derleyici çıktısı kullanın. Araç, tüm SSA hâkimiyet kurallarını
ve phi öncül kümelerini doğrulamaz.

| Alan | Destek |
| --- | --- |
| İşlevler | Tek `i32 @main()`, yardımcıların gizli `ptr %rho` ilk argümanı, ardından sıralı `%a0`…`%a7`. İleri çağrı, özyineleme, `ret` ve `ret void`. |
| Sayılar | `i1`, `i32`, `i64`, `sext`, `zext`, `trunc`. 32 ve 64 bitte `add`, `sub`, `mul`, `sdiv`, `srem`. Sıfır böleni stderr'e panik yazar ve 134 döner. |
| Dallar | `icmp eq/ne/slt/sle/sgt/sge`, koşullu ve koşulsuz `br`, `entry` ve `bbN`. Blok başındaki phi grubu önce eski değerleri okur, sonra sonuçları birlikte yazar. |
| Yereller | Sayısal `alloca`, doğrudan aynı türde `load` ve `store`. Bölge ve yığın işaretleri yalnız bu alt kümenin sabit yerellerinde izlenir. |
| Çıktı | `yazdir_tam`, `yaz_tam`, 64 bit karşılıkları, `yazdir_satir`, sabit UTF-8 için `yazdir_metin` ve `yazdir_hata`. Metin adresi için yalnız sabit dizinin ilk baytına giden `getelementptr`. |

## Yerleşim ve sınırlar

Her çağrının RBP tabanlı çerçevesi öncül blok numarasını ve her SSA
değeri için sekiz baytı tutar. Parametreler soldan sağa itilir, dönüş
RAX'tadır. İç çağrılar ad ve tür imzasıyla, dallar işlev içi etiketle
çözülür. Çıkış ve yazma doğrudan kullanıcı ABI'sine bağlıdır. ELF
başlığı ilk sayfada, tek RX yükleme bölümü 4096 bayt ofsettedir.

- Girdi en çok 65.536 bayt, yükleme bölümü en çok 262.144 bayt.
- 128 yardımcı işlev kaydı, toplam 2.048 iç çağrı kaydı.
- İşlev başına 4.096 numaralı SSA yuvası, 1.024 numaralı blok
  ve giriş, 2.048 dal hedefi.
- 256 metin sabiti, son sıfır dahil her biri en çok 4.096 bayt.
- Dinamik bellek, genel işaretçi aritmetiği, kayan nokta ve
  çözümlenmemiş dış çağrılar desteklenmez. Ayrıştırma veya bağlama
  başarısızsa araç konumu ve ilgili satırın başlangıcını gösterir.
  Çıktıyı ancak tüm çağrıları bağladıktan sonra açar.

## Yerel iyileştirmeler

İki sabit işlenen işaretli 32 bite sığarsa toplama, çıkarma ve çarpma
64 bitte hesaplanır. i32 için alt 32 bit alınır. İkinci bir kullanım
görülmeyen sayısal SSA tanımlarından yalnız bu üç işlem ve karşılaştırma
elenir. Geri kenarlar dahil tüm işlev taranır. Araç önce ifadeyi
doğrular, dolayısıyla kullanılmayan hatalı bir tür de reddedilir.
Bölme, kalan, çağrı ve bellek erişimleri korunur.

## Doğrulama ve sonraki adım

`make -f tests/drivers/Makefile.drivers dalga55-ir dalga55-korpus dalga55-f5`
ile iki araç derlemesini denetleyin. Korpus testi konak Clang sonucunu
konuk diski üzerindeki çıktı ve çıkış koduyla karşılaştırır. Ham IR
testi birbirinin değerlerini değiş tokuş eden phi'leri, panik yolunu,
yanlış imzayı, bilinmeyen hedefi ve tür uyuşmazlığını da sınar.

Derleyicinin kendisini bu yolla yeniden üretmek henüz mümkün değil.
Sonraki küçük adım sabit boyutlu yerel diziler ve sınır denetimli
indis erişimi olabilir. Önce boş, son geçerli ve sınır dışı indisler
için konak çıktısı ve panik davranışı kaydedilmeli.
