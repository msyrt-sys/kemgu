# Dalga 253 · x86_64 çekirdek ilkelleri
1 MiB hizalı kopyada konuk komutları %69,2, hizasız kopyada %91,7 azaldı.
Geriye örtüşen taşımada %89,2, dolguda %55,6, eşit metinde %88,5 azalma ölçüldü.
Yeni adres alanı 9895 → 3403 komut. AP dilim geçişi 54 → 50 komut.
200000 rastgele tur, 4096 hiza çifti, sayfa sınırları ve kesme çerçevesi QEMU'da doğrulandı.

## Ölçümün kapsamı

Taban `c2a5206bd`, ürün kodu `30915f34a`. ARM64 konak, Clang 18.1.3
`-O2`, QEMU 8.2.2 TCG, bir vCPU, 128 MiB. Test, üretim işlevlerini
[KEMGU kaynaklarından](../../tests/x86ilkel253/olc.py) alır ve ayrı bir
nesneye derler. x86_64 hedefinde genel yazmaçlar ve `noredzone` kullanılır.
C konuğu çağrıları ve beklenen sonuçları sağlar. ELF simgeleriyle sınırlanan
[sayaç](../../tests/x86ilkel253/say.c) yalnız ilkel nesnesinde yürütülen
çeviri bloklarının komut sayılarını toplar. Her pencere ayrı bir işaretle başlar.
Önyükleme, veri hazırlama, C çağıran ve doğrulama döngüleri hariçtir.
TCG, REP döngüsünü tekrarlarıyla sayar. Sayılar fiziksel işlemci çevrimi,
kopya bant genişliği veya uçtan uca kabuk gecikmesi vermez.

[Taban](codex253_taban.tsv) ve [sonuç](codex253_son.tsv) dosyalarında her hedefte
1 bayttan 1 MiB'a kadar ikinin kuvvetleri için yedişer ölçüm vardır.
Hizasız kopyada hedef +3, kaynak +1, taşımalarda fark bir bayt, dolguda
hedef +1. Metin boyuna sonlandırıcı dahil değildir. Karşılaştırma işlemi
çekirdekteki NUL sonlandırmalı eşitliktir. Önceki ortak kopya, taşıma ve
dolgu gövdeleri ile ARM64 kaynakları değişmedi. Taban x86_64, büyük
kopyalarda zaten ARM64'ten daha az komut kullanıyordu.

| 1 MiB başına işlem | ARM64 | x86_64 önce | x86_64 sonra | x86_64 azalma |
|---|---:|---:|---:|---:|
| Hizalı kopya | 491542 | 426009 | 131091 | %69,2 |
| Hizasız kopya | 1966127 | 1572931 | 131091 | %91,7 |
| İleri taşıma | 4194318 | 2883609 | 131091 | %95,5 |
| Geri taşıma | 7340044 | 2883608 | 311311 | %89,2 |
| Dolgu | 327733 | 294982 | 131087 | %55,6 |
| Eşit metin | 11534354 | 12582930 | 1445174 | %88,5 |
| Son baytta fark | 11534339 | 12582915 | 1445150 | %88,5 |

## Üretim yolları

- `kxm_tasi` metin kesitini ve MMU tablo kopyalarını taşır. Ayrık aralık
  ve alçak hedef için `cld`, `rep movsq`, sonra 0–7 bayt kullanır. Üst hedef
  kaynağın içindeyse azalan adresle sekiz sözcük, bir sözcük ve kalan
  baytlar işlenir. Bir sözcük bütünüyle okunduktan sonra yazıldığı için
  bir baytlık örtüşmede de kaynak bozulmaz. Hiçbir yol DF'yi kurmaz.
- `kxm_doldur` alt baytı çoğaltır. PD, PT, PML4, süreç FP alanı ve boşalan
  süreç kaydı bu yolu kullanır. MMIO ve DMA sırası değişmedi.
  Derleyicinin ürettiği genel `memcpy`, `memmove`, `memset` çağrıları
  ortak öbek dosyasını kullanmaya devam eder.
- `kdl_metin_esit` önce aynı adres ve boş işaretçi kurallarını uygular.
  Kısa önekte her baytı sırayla sınar. Uzun yolda iki sayfa ofsetinin
  büyüğüne göre son geçerli sekizli başlangıcını bulur. İlk NUL'un
  üst bitini ve ilk farklı biti küçük uçlu sırada karşılaştırır.
  BSF yalnız sıfır olmayan girdiye uygulanır. NUL'dan sonra aynı RAM
  sayfasında en çok yedi bayt okunabilir. Sonuç bu baytlardan bağımsızdır.
  Sayfa sınırında tek bayt yoluna geçilir.
- `kxs_tablo_kopya` gözetmen bit maskesini 512 girdinin her birine uygular.
  Genel sayfa kopyası bu maskenin yerine geçemez. PVH deneyi PD ve PT'yi
  önce kirletir, gerçek CR3 kökünden yeni adres alanını kurar ve dört
  tablonun her girdisini bağımsız hesapla karşılaştırır.

| x86_64 ölçüm penceresi | Önce | Sonra |
|---|---:|---:|
| UEFI 4 KiB sıfırlama | 523 | 523 |
| Gözetmen tablosu kopyalama | 1923 | 1731 |
| İki tabloyu temizleme, eşleme ve CR3 yenileme | 1811 | 1061 |
| Yeni adres alanı, dört tablo | 9895 | 3403 |
| BSP dilim sarmalı | 13 | 11 |
| AP dilim girişi ve dönüşü | 54 | 50 |
| Süreç FP alanı kurulumu | 192 | 81 |
| Sonuç alma ve süreç kaydını temizleme | 131 | 67 |

ARM64 `kap_sifir` ile 4 KiB sıfırlama iki ölçümde de 903 komuttu.
Her iki mimarideki sayfa deneyinde sıfırlanan alanın sonrasındaki ilk
bayt da sınandı. Tablolardaki tek çağrı ölçümleri aracın standart hata
akışında, boy dizileri ise standart çıktıda yer alır.

## İkinci ve üçüncü tur

İlk turda 1 MiB için en çok komut tüketen üç pencere seçildi.
İkinci turda her sözcükte iki sınır denetimi yerine sayfa başına tek
hesap, farkta bit sırası ve geriye doğru dört sözcük uygulandı.
Üçüncü turda son geçerli sözcüğe göre tek indis, kısa önek ve geriye
doğru sekiz sözcük kullanıldı.

| 1 MiB | İlk tur | İkinci tur | Üçüncü tur |
|---|---:|---:|---:|
| Eşit | 2621475 | 1968679 | 1445174 |
| Son baytta fark | 2621535 | 1968653 | 1445150 |
| Geri taşıma | 786445 | 360463 | 311311 |

Her boy aynı yönde değişmedi. 32 bayt geri taşıma ikinci turda 26,
üçüncü turda 39 komut aldı. Taban 112 idi. Tek baytta fark ilk denemede
12'den 31'e çıktı, son sürümde 12'ye döndü. Bu hücrede ve zaten
`rep stosq` kullanan UEFI sıfırlamasında kazanç yok. %3 altı farklar
kazanç sayılmadı.

## Yazmaçlar ve kesme

Giriş adresi doğrudan RDI'ye bağlanır ve aynı yazmaç çıktı olarak
tüketilir. Önceki AP kodunda LLVM'nin eklediği RBX itme, iki taşıma
ve RBX çekme kalktı. BSP'de iki taşıma kalktı. Yığın payı, IF saklama,
SWAPGS, TSS.RSP0 ve dönüş sırası korundu. Çağıranın RBX, RBP, R12–R15
değerleri AP yığınında tam bir kez saklanır. Kesilen görevin 15 genel
yazmacı ayrı çerçevededir. Kullanıcı x87 ve SSE durumu ile kesme FP
saklama çiftlerine dokunulmadı. RAM yordamlarının değiştirdiği geçici
yazmaçlar ve bellek etkileri satıriçi asm kısıtlarında yer alır.

[Kesme deneyi](../../tests/x86ilkel253/abi.S) CPL0 içinde `int $48` ile
üretimin LAPIC koçanına girer. Handler girişindeki DF sıfır olmalıdır.
İşleyici RAM işlemlerini çağırır, x87 ve XMM0'ı değiştirir. IRETQ
sonrasında 15 genel yazmaç, RFLAGS ve 512 baytlık FXSAVE görüntüsü
karşılaştırılır. BSP deneyi `int $128` ile sistem çağrısı koçanına
girer. Bekleyen dilimin kaydı, dönüş adresi, 15 yazmaç ve dönüş kodu
sınanır. AP yolu yapay çerçeveyi IRETQ ile açar ve GS'de
saklanan gerçek adresten döner. Bunlar tek vCPU'da belirlenmiş
kesme noktalarıdır. Çok çekirdekli fiziksel zamanlama ölçülmedi.

## Eşlik ve bozmalar

[Bağımsız bekçi](../../tests/x86ilkel253/eslik.h) her hedef baytının
beklenen değerini başlangıç konumundan hesaplar. Tohum 253, xorshift32.
Çiftler 3183 aynı adres, 17176 ayrık, 89723 geriye ve 89918 ileriye
örtüşen aralık içerir. Boylar çoğunlukla 0–255, her 64. çekimde 0–8191,
her 8192. çekimde 0–1048576 aralığındadır. Ayrıca 32 ve 64 MiB
sınırlarında sonraki iki büyük sayfa eşlemeden çıkarılır. Kaynağın,
hedefin veya ikisinin son baytında duran metinler ve boş aralıklar sınanır.

İlk kopya işaretinin kaldırılması 147 yerine 126 pencere üretti.
İki kaynak sınırının her biri ayrı ayrı kaldırıldığında QEMU 0 ile
kapandı ama çıktı boştu. Başarı satırı zorunlu olduğu için iki deney
de kırmızıydı. Son PML4 girdisini, UEFI sözcük sayısını, bekçi
baytlarını, x87'yi, R11'i ve DF'yi bozmak da yakalandı.
[Kapı](../../tests/x86ilkel253/kapi.py) 15 komut tavanını tek tek aşar,
DF ve SIMD yasağını ayrı ayrı bozar. Ayrıca 12 farklı bozuk KEMGU
gövdesini geçici dizinlerde derler ve QEMU'da çalıştırır. Bunlar için
yalnız beklenen hata iletisi ve konuk çıkış kodu kabul edilir. Derleme
hatası veya zaman aşımı bozmanın yakalandığını göstermez.
[Kayıt](../../otomasyon/chatgpt/codex253_ilerleme.md) bölüm sonuçlarını içerir.

## Yineleme

Depo kökünde, yerel taban nesnesi ve QEMU eklenti ABI 1 ile çalıştırılır.
Kapı Git geçmişine ihtiyaç duymaz. Testler disk ve ağ aygıtı kullanmaz.

```sh
make -j1 build/kemgu
/home/msyrt/sinirli.sh python3 -B tests/x86ilkel253/olc.py --taban c2a5206bd
/home/msyrt/sinirli.sh python3 -B tests/x86ilkel253/olc.py
make -j1 -f Makefile -f tests/drivers/mk/253-x86ilkel.mk calistir_x86ilkel253
```

Yeni C253 derleyici kusuru saptanmadı. Tüm x86_64 çekirdeğinin
kazancı bu işlev ölçümlerinden çıkarılamaz. QEMU dışında doğrulama
ve ortak öbekteki otomatik çağrıları değiştirmek bu koşumun dışında kaldı.
