# Dalga 57 · Konukta kaynaktan ELF'e

**Kullanıcı programları konukta derlenip çalışabiliyor. Üretici henüz
kendisini derleyemiyor.** Son deneyde her iki araçta ilk ret
`@kem_bump = internal global i64 0`. İlk kuşak ELF oluşmadığı için
ikinci ve üçüncü kuşaklar arasında eşitlik ölçülmedi.

## Çalışan zincir

x86-64'te Düzenle'de **F5** ile kayıtlı kaynak, konuktaki
`kemgu.elf --llvm` ön ucuna gider. `ir.elf` bu IR'ı çalıştırılabilir
dosyaya çevirir. Ayrı süreçte çalışan programın çıktısı ve dönüş kodu
ekrandadır. Örneğin [kesir](dalga56_ekranlar/11_kesir.png) iki ölçümün
ortalamasını 3.75, [lambda](dalga56_ekranlar/11_lambda.png) dışarıdan
aldığı 7 ile 35'in toplamını 42 yazar. Her ikisi de 0 döner.
[Kurulum ve kullanım](../../belgeler/KEMGU_OS_Kullanici_Kilavuzu.md).

ARM64 deneyinde ön uç ve üretici ayrı virt açılışlarında çalışır.
Kâhin ara veriyi alır ve sonraki konuğa aktarır. ELF baytlarını QMP ile
okuyup ayrı konuğa yükler. Bu deney tek bir konuk oturumunda kesintisiz
derleme göstermiyor. Her iki mimaride önceden kurulan araçlar ve çalışma
zamanı paketi hâlâ konak derlemesine bağlıdır.

| Doğrulama | Sonuç |
|---|---|
| [x86-64 kabul](dalga57_kapsam.md) | 192 → 253 / 384, %65,89. 32 ön uç reddi, 99 üretici reddi. |
| Konuk kaynak → IR → ELF → çalıştırma | 12 + 41 + 23 olumlu program, 3 ret ve 44 panik. ARM64'te toplam 121 vaka. |
| Doğrudan x86-64 IR | 19 çalıştırma, 43 ret. Başarısız çevirilerde FAT'ta kısmi çıktı yok. |
| [Süre](dalga57_yazmac.md) | Son toplama döngüsü ölçümünde kısa sabitler aynı pakette RAX sürümüne göre süreyi %56,41 ve %57,50 azalttı. |

Kabul sayısı çalıştırılan program sayısından ayrıdır. Tarama konakta
üretilmiş IR ile başlar. 14 ret görev başlatma çağrısında, 11 ret
`main` bulunmayan birimlerde. Kapsam oranı genel LLVM uyumluluğu veya
güvenilmeyen girdiler için doğrulama garantisi vermez.

## Öz derlemenin durduğu yer

[Kaynak parçası](../../test/kullanici/parcalar/ir_elf.kem) tek başına
bağımsız program değildir. Yardımcı tanımlar olmadan T002 verir.
Öz derleme girdisi, kullanıcı aracında gerçekten kullanılan hedefe
özgü tam birimin `build/codegen --llvm` çıktısıdır. Aşağıdaki
boyutlar hata ayıklama desteği eklendikten sonra ölçüldü. C ve self sütunları, çalışma
zamanı paketini kuran aracı gösterir.

| Hedef | C IR bayt | self IR bayt | İlk ret ofseti | İşlev | Küresel | asm | inttoptr / ptrtoint |
|---|---:|---:|---:|---:|---:|---:|---:|
| x86-64 | 624367 | 624366 | 21601 | 280 | 6 | 7 | 134 / 93 |
| ARM64 | 550083 | 550082 | 20933 | 203 | 11 | 6 | 129 / 90 |

x86-64 girişinde 16 KiB parçalar tek arabelleğe okunur. Dosya üst
sınırı 2 MiB, ELF üst sınırı 266.240 bayttır. 131.073 baytlık geçerli
girdi kısa sürümle aynı ELF'i verdi. ARM64 öz deneyinde 704 KiB giriş
alanı kullanıldı. İki hedefte de 65.536. ofsetteki bozuk satır
reddedildi. IrOkur artık 64 alanlık kayda sığıyor.
[Ölçümler](dalga57_olcum.md) ret anına kadardır.

## Sonraki doğrulama adımları

1. **Ön uç belleği.** Küçük `ir_hizala` örneği konukta 42 döndürdü.
   Tam kaynak denemesi kullanıcı yığınının altında sayfa hatası verdi.
   Konakta aynı IR'ı veren sadeleştirilmiş ortak kaynakta iki konuk
   tahsis paniği verdi. [C56-003](codex56_bulgular.md) giderildiğinde
   ilk ölçüt, konuk ön ucunun tam birim için konakla aynı IR'ı üretmesi.
2. **Yazılabilir veri ve giriş.** Bugünkü çıktı tek RX bölümüdür.
   Küreseller için yürütülemeyen yazılabilir veri, başlangıç değerleri
   ve adres çözümü ayrı sınanmalı. Araçlar `_start` kullanır, ikisinde
   de `main` sayısı sıfırdır. 128 simge sınırı da iki birime yetmez.
3. **Çalışma zamanı.** Ham adres dönüşümü ve satıriçi asm için kaynak
   düzeyinde yetkilendirme düz IR'dan çıkarılamıyor. Genel ham işaretçi
   kabulü eklenmedi. Sistem çağrıları ve hedefe özel yordamlar için
   paket sınırını koruyarak her adımda ret ve panik kâhinlerini çalıştırın.
4. **Sabit nokta.** Aynı değişmez IR'ı önce mevcut araçla, sonra üretilen
   ELF₁ ve ELF₂ ile çevirin. Her kuşakta önce yüklenebilirliği, ardından
   doğrulama korpusunun çıktı, tanı ve durumunu sınayın. Son olarak ELF₂
   ve ELF₃ baytlarını karşılaştırın. Farklı paketler karşılaştırılmaz.

Tekrar için `make -f tests/drivers/Makefile.drivers dalga56-oz dalga57-arm-oz`.
Bu iki hedef beklenen engeli ve kontrol programlarını doğrular.

## Ek havuzdan sonra

x86-64 kabuğunda `kemgu derle x.kem` aynı dizine `x.elf` üretir.
Ön ucu ve üreticiyi ayrı süreçlerde çağırır. Konak zincirin arasına
girmez. Dalga 57 tek komut kâhininde iki araçla da üretilen program
3.75 yazdı ve 42 döndürdü. Kaynak, mevcut ara dosya ve hedef
korundu. Bu kolaylık üreticinin kendi IR'ındaki engeli gidermez.

`kemgu derle --ayikla x.kem` ve `ir --ayikla x.ll x.elf` x86-64
çıktısına ELF simge tablosu ekler. İşlevlerin giriş adresleri
`llvm-nm` ile okunabilir. Panik tanısının ardından etkin işlevin
adı yazılır. Bu kip satır numarası veya çağrı yığını üretmez.
Seçenek verilmezse panik tanısı konakla aynı kalır.
