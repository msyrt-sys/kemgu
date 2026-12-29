# Dalga 157 · G6 ölçüm sınırları ve prova

Taban `84f463e8`. [Ölçüt tablosu](codex157_olcut.md) ve
[kullanım](codex120_g6_kosu.md). Bu dalgada fiziksel kabul yapılmadı.
1.0 tablosuna ve derleyiciye yazılmadı. Derleyici kusuru gözlenmedi.

## Tek açılışın sınırları

- **C157-001** · `bd_ic_yazma` ve `bd_usb_yazma` konuk blok katmanında
  vardır. Önceki M120 imajında ilk değer ancak bir turun sonunda görünür.
  Yeni imaj PCI seri yolu açılınca disk taramasından önce iki değeri de
  okur. Her fiziksel yazma isteği sayılır ve DMA öncesinde reddedilir.
  Her TUR, SON ve son ağ gözleminden sonraki SONRA değeri denetlenir.
  UEFI öncesi donanım sayacı yoktur. Firmware yazması hakkında hüküm
  verilemez. QMP ve imaj karması yalnız sanal diskler için bağımsız denetimdir.
- **C157-002** · Ürün günlüğü tek başına imaj sürümünü bildirmiyor.
  Kabul kopyası derlendiği tam commit'i bildirir. Damga yoksa veya birden
  fazlaysa imaj bilinmiyor. Beklenen commit ile uyuşmazlık kırmızıdır.
  Konağın HEAD değeri ölçülen konuk yerine kullanılmaz. İmaj damgası
  tek başına günlüğün kaynağını doğrulamaz.
- **C157-003** · Bir PXE açılışı aynı zamanda USB açılışı olamaz.
  USB takılı olması kaynağı kanıtlamaz. H5.2 için ayrı yerel açılışta
  aynı sürüm damgası ve insan gözlemi gerekir. Araç iki açılışı birleştirip
  H5.3'ü kapatmaz. Ağdan gelen /ev salt okunur. H5.4 için ayrılmış bölüm
  ve yazma onayı eksik kalır.
- **C157-004** · I219 seçimi konuğun etkin PCI aygıtından gelir.
  QEMU'daki e1000e DHCP kiralasa da H5.7 kapanmaz. TCP yankısı
  H5.8'in yalnız ilk parçasıdır. SSH oturumu ve Spark Gizli Hat için
  harici yetkili ölçüm gerekir. Betik bu bağlantıları kurmaz.
- **C157-005** · OVMF, DEVIR satırını konsol ve seri yoldan iki kez
  iletti. Tekillik GIRIS, SONRASI, imaj ve kabuk satırlarına uygulanır.
  Masaüstü kâhini `tools/kosucu/masa120.py` her turdaki 21 bölgeyi
  yeniden çizer. Betikli giriş fiziksel klavye ve fare yerine geçmez.

## Deney komutları

Depo kökünde `make -j1 -f Makefile -f tests/drivers/mk/157-g6.mk calistir_g6_157`
yalnız kayıt ve yerel sahte sunucu kullanır. Aynı komutta hedef
`calistir_g6_157_uzun` olduğunda iki adet beş dakikalık oturum sırayla çalışır.
İmaj ve QMP soketi koşuma özgü geçici dizindedir. Kullanıcı ağı dışa
kapalıdır. TCP için yerel portu QEMU seçer.

## Olumsuz örnekler

Eksik kabuk, eski commit, ağın yanıt vermeden kapanması, ilk veya son sayaçta
yazma, ara turda USB yazması, geçerli sağlamayla donuk kare, yarım satır,
sahte geçti metni, yeniden açılış, panik, yinelenen hazır satırı, atlanan
sıra, yanlış sağlama, gerileyen saat, sıfır heap, boş sayfa kaybı ve süresi
kısa oturum sınanır. Yazma deneyleri günlükte sayaç değiştirir.
Sanal diske hata üretmek için yazma gönderilmez.

GOP karşılaştırmasına ek olarak 480 dakikada iki örnek arası en çok
180 saniye kabul edilir. Bu eşik seri okuyucunun sessizlik süresidir.
`tools/yuk/kabul_egilim.py` ile canlı heap artışı ve boş sayfa azalışı
dört standart hata sınırında incelenir. 480 turluk yapay günlük uzun
oturum kararını sınar. Sekiz saatlik donanım ölçümü değildir.

## OVMF sonucu

29 Aralık 2026, ARM64 konakta x86_64 TCG, 2 vCPU, 1024×768, imaj
`a71ac7bc4af00c41da68b413a87ef0a927ce9298`. 07.57.38–08.10.05 TSİ.

| Aygıtlar | Süre (ms) | Tur | GOP eşleşmesi | Canlı heap (bayt) | QMP okuma / yazma |
|---|---:|---:|---:|---:|---|
| USB | 307359 | 26 | 546 | 17427392–17886480 | USB 19 / 0 |
| USB ve NVMe | 305368 | 26 | 546 | 17558848–18017936 | USB 19 / 0, NVMe 5 / 0 |

Her iki günlükte de boş sayfa 90298, konuk iç ve USB sayaçları sıfır,
DHCP bağlı, TCP yankısı doğru. QMP hata ve silme sayıları sıfır.
İmaj karmaları sabit kaldı. H5.1, H5.6, H6.1 ve H6.2 prova koşullarını
karşıladı. Diğer yedi madde ölçülemedi. Tekrar oynatma bu yüzden 2 döner.
Uzun kapı iki provanın beklenen sonuçlarını doğruladığı için 0 döndü.

## Tabanla ortak üç kırmızı

**C157-006 · H2.2 kayıt uyuşmazlığı.** `calistir_kabul155` içinde
`test_kayit` dışındaki 20 test geçti. `python3 -B tools/kabul/durum.py
--kayitli --md` üretimi ile hedef belgesindeki bölüm arasında yalnız
H2.2 farklı. Kayıt 766ed45494'e ait. Tabanın 908b13175 birleşmesinde
`belgeler/KEMGU_Grammar_EBNF.md` başına tarihî belge uyarısı gelmiş.
`test/kapi_haritasi.d/02-belge.tsv` bu yolu anahtar sözcük kapısına
bağlıyor. Üretici bu nedenle “açık · ölçüm 46, eşik = 41” yerine “bayat”
diyor. Hedef belgesi ve kabul aracı kapsam dışında. Denetim değiştirilmedi.

**C157-007 · belge15 pencere beklentisi.** İki ayrı UEFI koşusunda da
kabuk ve ilk iki program başarılı. `tests/qemu/belge15_kahin.py` içindeki
`pencere` beklemesi doldu. İki PPM'nin sol üst 320×200 alanında da
1.478 piksel farklı, x=33…286 ve y=27…51. `dalga33_pencere_kahin.kare`
24 piksel başlık, 16×16 düz kapatma düğmesi ve ba4c58 rengi bekliyor.
`drivers/ekran/pencere.kem` başlığı 28, düğmeyi 22×22 çiziyor.
Kırmızı b91c1c ve ortada beyaz çarpı var. Yalnız tanı için ayrı hesapta
başlığı 28, düğme başlangıcını (262,27) aldım. Yerel x 6…15 arasında
x=y veya x+y=21 olan pikselleri beyaz sayınca iki görüntüde de fark sıfır.
Kâhin, sürücü ve test eşiği değiştirilmedi.

**C157-008 · S13 beklentisi.** `dilkural134_ornekleri` eski C134-001
kaydı için T001:3:12 istiyor. `otomasyon/chatgpt/dalga134_sorular.md`
içindeki aynı beş satırla tekrarlandı.

```kemgu
işlev main() -> tam32 {
değişken x = -2147483648;
yazdir_tam(x);
 ver 0;
}
```

`build/codegen --check ana.kem` ve `--checkdump` OK, ikisinin de çıkışı 0.
`build/codegen --llvm ana.kem > ana.ll` çıkışı 0.
`clang -O0 ana.ll build/kdl_runtime.o -lm -pthread -o ana` ardından
`./ana` çıktısı -2147483648 ve çıkış 0. O2 aynı. Gözlem eski ret
beklentisiyle uyuşmuyor. Derleyici veya dil kuralı hakkında yeni karar
verilmedi. Kaynak ve test beklentisi korunuyor.
