# Dalga 205 · Kullanıcı ELF'lerinde SIMD

## Derleme envanteri

| Yol | Önce | Bu dalga |
|---|---|---|
| tests/qemu/surec_elf.py, eski adresli PC, toplu ve tekil ELF, kemgu lexer ve denetimi, iki C yardımcısı | Genel yazmaç, O2 | Ortak kullanıcı hedefi, O2 |
| ir_calisma.py, IR paketinin içine gömülen çalışma zamanı | Genel yazmaç, sayısal C parçalarında FP | Ortak hedef, PC sayısal parçada kırmızı alan kapalı |
| ARM Model B, Dalga 52, 53 ve 56 | Token varsayılan, LLVM ve IR genel yazmaç | Ortak hedef, LLVM'de Oz ve ortak kod çıkarma korunuyor |
| dalga57_olcum.py | Genel yazmaçla O0 nesne ölçümü | Kullanıcı hedefiyle O0, bu nesne tek başına bir ELF değil |
| uygulama132.py | Varsayılan FP | Ortak IR komutu |
| Dalga 192, 200, disk uygulamaları | surec_elf.derle | Aynı giriş, ayrıca bayrak verilmez |

`kullanici_bayraklari(arm)` hem derleme hem önbellek anahtarı içindir. ARMv8-A SIMD ve x86-64 SSE2 tabanları konak CPU'sundan bağımsız. Çekirdek ile aynı derleme birimine gömülü eski .user örnekleri ayrı ELF sayılmadı. BM_A64_EL0 genel yazmaçta kalır. Sabit havuzlarını EL0'ın erişemediği çekirdek bölümüne koyma riski vardır. BM_X86 ve PC çekirdek önbelleği genel yazmaçta kalır. BM_A64 çekirdeği ve küçük kem_user.elf tabanda zaten varsayılan ARM SIMD ile derleniyor (D-235). Bu tarifler değişmedi. RPi erken açılış kuyruğu ve görev belleği kâhininin çekirdekleri de kapsam dışı.

ARM Model B sınırları korundu. Token 23.944 bayt, LLVM aracı 1.561.992 bayt, giriş alanı eklenmiş araç 1.566.144 bayt. Dalga 56 üreticisi ve paket bağlama da geçti. Yerleşim denetimi dosya boyuyla yetinmez, her PT_LOAD sonunu öbek tabanıyla karşılaştırır.

## Yazmaçlar

ARM dosya sürecinde ael_yeni tüm tahsisi, gömülü süreçte kap_hazirla 816 baytı temizler. İlk 800 bayt kullanıcı çerçevesi, son iki sözcük EL1 dönüşü ve kayıt adresi. KAP_KAYDET hem SVC hem IRQ için q0…q31 ve FPCR/FPSR'yi kaydeder. Artık kap_istisna çağrısından önce iki denetim yazmacı da temizlenir. kap_es_yukle geri yükler. EL1'e dilim sonu dönüşünde d8…d15 ve çağıranın FP durumu ayrı yığından gelir.

PC'de kxs_fp_kur 512 baytı sıfırlar. XMM0…15 ve istisna durum bitleri sıfırdır. **MXCSR ve x87 FCW tümüyle sıfır değildir.** Mevcut ABI başlangıçları 0x1f80 ve 0x037f korunur. Sıfır maske kayan nokta istisnalarını açardı. kxs_fp_gir ve kxs_fp_cik hem tek işlemcide hem SMP işçisinde aynı yuvayı kullanır. FXSAVE64 alanı 16'ya hizalı, adım 1040 bayt. ARM girişinde SP, PC'de SysV işlev girişinde RSP+8, çağrıdan hemen önce RSP 16'ya hizalı.

Başlangıç kitaplığına girmeyen iki çocuk her yazmacın iki yarısını ayrı desenle doldurur. Denetim kipleri de farklıdır. Her turda kimlik çağrısı, her çocukta en az sekiz zamanlayıcı tiki ve beş çiftte on başarılı çıkış gerekir. PC'de 93 ve 92 çağrılarıyla her çocuk en az dört kez sırayla CPU 1 ve 0 üzerinde çalıştığını doğrular. ARM zamanlayıcısı dosya sürecini PID'ye göre dağıtır. İki işlemci ve tek işlemci ayrı sınanır. Aynı ARM PID'sinin işlemciler arası göçü bu ilkeyle ölçülemez.

## Derleyici ve araç bulguları

C205-001 · Clang 18 AArch64 genel yazmaç kipinde `stdlib.regex.rx_sabit_tara` (bul, grep, sunucu) ve JSON'da `stdlib.json.ja_dizin` için seçimde durdu. Tanı “Do not know how to split the result of this operator!”. SIMD açılınca aynı kaynaklar derlendi. PC'de eski genel yazmaç kipinde JSON'un ondalık yolu __floatdidf ve __divdf3 istedi. Çözümsüz simgeyle ölçüm yapılmadı. Derleyici kaynakları değiştirilmedi.

Dalga 132 JSON'da kullanılan kdl_metin_tam_gecerli, kullanıcı birimine zaten eklenen runtime/kem_dizi_genis.kem içinde tanımlıydı. ELF denetimine bu ad eklendi. Dalga 197 önbelleği Dalga 192'de dört ölçümü sıcak hale getiriyordu. Her yola ayrı dosya verildi. Dizin okumasında 13, iki ayrı soğuk yürüyüşte 26 istek ölçüldü. Tavan 389'dan 20'ye indi. Eksik iz ve tekrar reddi etkin.

İki C sınırında da LLVM imzası `double`. Eski genel yazmaç kipinde bitleri `uint64_t` olarak taşıyan yardımcılardan biri yeni kipte T043, diğeri konuk IR'ında 0.10000000149011612 yerine 0.1 üretti. kdl_metin_kesirli ve kdl_kesirli_metin artık ABI'de double kullanır. Sayıların bitlerle ayrıştırılması ve yazdırılması değişmedi. Kısa kapı her iki hedefin üretilen C imzalarını da denetler.

C205-001 için küçük girdi, `build/d205/kisa.kem` dosyasında sınandı.

```kem
kullan stdlib::regex::{ Regex, derle, eslesir };
işlev kullanici_main(argc: tam64, argv: tam64) -> tam64 {
    eşleş derle("xyz123") {
        hata(e) => { ver 2; }
        tamam(r) => {
            değişken rx: Regex = r;
            eğer eslesir(&değişken rx, sis_argv(argv,0)) { ver 0; }
            ver 1;
        }
    }
}
```

Alttaki PYTHONPATH ile `python3 -B build/d205/kisa.py eski` komutu rx_sabit_tara içinde yukarıdaki hatayı verdi. `yeni` ile 62.440 bayt ve üç PT_LOAD elde edildi. kisa.py içeriği şöyledir.

```python
from pathlib import Path
from ikili import eski
from surec_elf import derle, CODEGEN
from contextlib import nullcontext
import sys
p=Path('build/d205/kisa.kem')
with eski() if sys.argv[1]=='eski' else nullcontext():
    derle(CODEGEN,p,p.with_suffix('.elf'),arm=True)
```

PC'de lfence sayılarını eski ve yeni ELF'lerin ayrıştırılmış makine kodunda karşılaştırdım. Her ikisinde ssh_kex 467, tls_probe 595, ssh 482, ssh-anahtar 127, tls 594, indir 597 ve paket 602. Sunucuda iki tarafta da bağlı çit yoktu. AVX ve pshufb bulunmadı. Kısa kapıda iki LFENCE, vektör toplama ve iki yasak komut örneği var.

Konukta IR'dan ELF üreten çeviricinin dış çağrı tablosu binary64 verisini tamsayı olarak geçiriyor. Bu yüzden 6663 imzası doğrudan kem_ondalik_bit_metin işlevine bağlandı. Aksi halde cg_kesirli_metin örneği 42 yerine 7 döndürüyor. C çağrısının geçici vektör yazmaçları da satır içi bağın bozulan listesine girdi.

## Uygulama ölçümleri

Yalnız **ARM matris çarpımı** iki kat süre hedefine ulaştı (2,35×, TCG'de komut sayısında %66,4 düşüş). PC matrisinde komut sayısı %28 azaldı. Düzenleyicinin ARM arama ve masaüstü bileştirme ELF'lerinde Q veya V yazmacı görülmedi. Bu işlerde ve el sıkışmalarında komut sayısı çok az değişti. Ağda yaklaşık 40 ms'lik aktarım süresinin içinde karşı tarafı bekleme de var. Küçük farklar paylaşımlı konakta kesin hızlanma kanıtı sayılmamalı.

Tablolarda genel yazmaç → SIMD ve üç ayrı sanal makinenin ortancası veriliyor. İki kolda da aynı çekirdek ve kaynak kullanıldı. Eski kol yalnız kullanıcı bayrağını ve x86 çit kodlamasını geri alıyor. Çizgi, C205-001 kapsamındaki derleme veya bağlama hatasını gösterir. O çalışmada başlangıç süresi ve boyu yoktur. Boy sütunu ölçüm kodu içeren ELF'in dosya boyudur. Başlatma ve ELF yükleme pencerenin dışında.

ARM konak 1 GHz CNTVCT, KVM, bir vCPU, CPU 12'ye bağlı. Bu konakta x86-64 KVM yok. Dalga 200 eklentisi TCG'de kullanıcı saat okumaları arasında yürütülen konuk komutlarını çekirdek dahil sayıyor. Disk bekleme ve kesmeler komut sayısını da etkileyebilir. KVM süreleri ile TCG komutları ayrı ayrı karşılaştırılmalı.

- ara, Dalga 192'deki bul -i yolunu 8 KiB dosyada çalıştırır. Düzenli ifade iki 4095 baytlık satırda xyz123 arar. İki aramada da eşleşme olmamalı. Düzenleyicide du_bul ve 20×80 görünümde du_ciz ayrı ölçülür.
- JSON 8192 baytlık dizgeyi ayrıştırır ve eşitliğini sınar. 64×64 matrislerin çarpımında her hücre 64 × 3 × 7 = 1344 olmalı. Masaüstünde Dalga 200'ün 64 tur 128×64 doldurma ve 112×56 kopyalama işi kullanıldı. Son piksel özeti konakta bağımsız hesaplanır.
- PNG 128×128 iki renkli RGB, JPEG 128×128 gri ve 256 blok. Girdi hazırlama hariç, çözme, boyut ve son piksel kontrolü dahil.
- TLS 1.3 el sıkışması TCP sonrasında başlar. Aktarım bir bayt istek ve 4096 bayt yanıt. SSH açılışı TCP dahil, aktarım 4096 baytlık SSH_MSG_IGNORE ve hizmet isteği ile kabulünü içerir. Alıcı her baytı doğrular. Sunucular 127.0.0.1 üzerinde, QEMU yönlendirmesi kısıtlı. Sertifika ve anahtarlar deneye özgü. ARM EL0 entropi hizmeti kullanılamadığı için yalnız ölçüm kopyaları her bağlantıya ayrı 1088 bayt konak rastgeleliği alır. İki hedefte de aynı yol kullanıldı. Üretim rastgelelik hizmeti sınanmadı.

### ARM64

| İş | KVM ns (hız) | TCG komut | ELF bayt (fark) |
|---|---:|---:|---:|
| ara | — → 1.133.456 | — → 2.080.698 | — → 71.520 |
| Düzenli ifade | — → 603.536 | — → 776.115 | — → 71.520 |
| Düzenleyici arama | 87.200 → 86.880 (1,00×) | 1.313.214 → 1.314.014 | 23.104 → 23.104 (+0) |
| Renklendirme | 350.592 → 338.048 (1,04×) | 767.394 → 768.709 | 28.096 → 28.096 (+0) |
| JSON | — → 29.296 | — → 155.179 | — → 37.048 |
| Matris | 175.088 → 74.400 (2,35×) | 1.249.650 → 420.334 | 35.400 → 31.304 (-4096) |
| Masaüstü | 122.944 → 122.800 (1,00×) | 1.680.965 → 1.681.782 | 18.632 → 18.632 (+0) |
| TLS el sıkışması | 19.375.728 → 20.272.592 (0,96×) | 271.538.953 → 271.544.335 | 290.600 → 290.632 (+32) |
| TLS aktarım | 41.315.216 → 42.055.488 (0,98×) | 1.966.613 → 1.966.482 | Aynı ELF |
| SSH el sıkışması | 72.055.344 → 74.363.984 (0,97×) | 158.281.611 → 158.264.864 | 179.600 → 179.600 (+0) |
| SSH aktarım | 42.339.056 → 43.670.128 (0,97×) | 8.008.172 → 7.309.762 | Aynı ELF |
| PNG | 823.536 → 821.712 (1,00×) | 6.776.241 → 6.776.979 | 66.632 → 66.656 (+24) |
| JPEG | 343.456 → 350.560 (0,98×) | 2.782.301 → 2.781.805 | 61.936 → 61.968 (+32) |

### x86-64

| İş | TCG komut | ELF bayt (fark) |
|---|---:|---:|
| ara | 2.803.020 → 2.664.575 | 77.408 → 69.216 (-8192) |
| Düzenli ifade | 1.138.186 → 1.090.636 | 77.408 → 69.216 (-8192) |
| Düzenleyici arama | 1.505.622 → 1.499.936 | 22.208 → 22.208 (+0) |
| Renklendirme | 7.769.777 → 7.769.777 | 26.864 → 26.864 (+0) |
| JSON | — → 166.854 | — → 35.512 |
| Matris | 1.429.053 → 1.023.123 | 34.456 → 34.456 (+0) |
| Masaüstü | 1.618.113 → 1.612.427 | 17.864 → 17.864 (+0) |
| TLS el sıkışması | 279.154.945 → 279.147.154 | 294.256 → 294.272 (+16) |
| TLS aktarım | 2.006.447 → 1.955.172 | Aynı ELF |
| SSH el sıkışması | 162.049.555 → 162.069.580 | 173.952 → 173.952 (+0) |
| SSH aktarım | 9.559.218 → 9.559.222 | Aynı ELF |
| PNG | 7.313.740 → 7.313.704 | 60.680 → 60.680 (+0) |
| JPEG | 2.983.027 → 2.983.054 | 60.224 → 60.224 (+0) |

## Boru ve vektör durumunun maliyeti

Dalga 200'ün tek vCPU'da 64 gidiş dönüşü. ARM KVM'de yedi çift açılışta süre ortancası özgün çekirdekte 916.896 ns, sayaçlı kopyada 982.208 ns. Kopyada iki PID çağrısı arasındaki 385 kayıt ve yüklemede CNTVCT okundu. Her örnekte eşlik eden boş ISB ve saat okuma maliyeti düşüldü. İşaretlerin eklediği bir çift için toplam 384/385 ile çarpıldı. Her turun paydası kendi özgün açılışı. Net ortanca 5.426 ns, tur başına yaklaşık 85 ns, oranların ortancası **%0,59** (%0,54–0,63). Bu, sayaçların etkisine açık bir tahmin.

TCG eklentisi dördüncü pencerede çalışan çekirdek komutlarını adresleriyle saydı. ARM çift yükleme ve saklamalar, FPCR/FPSR ve ilgili iki yığın alanı 16.128 / 647.310 (%2,49). PC'de FXSAVE64, FXRSTOR64, FNINIT ve LDMXCSR 1.664 / 968.397 (%0,17). Tek bir FXSAVE64 çok sayıda bayt işler. PC sayısı süre payı vermez. Bu veriler tembel saklamayı gerekçelendirmiyor. Üretimde her geçişte saklama sürüyor.

## Bozma kanıtı

Geçici çekirdeklerin tamamı açıldı. Her iki mimaride önceden kirletilmiş, tam temizlenen yuva 0 döndürdü. İlk kullanımdan önce temizlemeyi kısaltınca 31 döndü. ARM'de q18/q19 saklaması atlanınca ve PC'de kayıttaki XMM14/XMM15 alt yarıları silinince 32 döndü. FPCR geri yüklemesi kaldırıldığında ve PC'de MXCSR varsayılana döndürüldüğünde 33 döndü. Bozma betikleri üretim dosyalarını değiştirmiyor.

## Tekrarlama

Depo kökünde, ARM KVM ve x86-64 TCG bulunan bu konakta çalıştırıldı. ARM KVM vCPU'su Dalga 200'deki gibi CPU 12'ye bağlandı. Ağ ölçümü yerel nc, OpenSSL, cryptography ve Paramiko kullanır. Komutlar sırayla çalışır. Uzun ölçümler ve çekirdeği yeniden derleyen bozmalar kısa kapıdan ayrıdır.

```sh
make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_vektor205 onbellek197_pc
export PYTHONPATH=tests/qemu:tests/drivers/uart:tests/drivers/disk:tests/drivers/ag:tools:tools/codex:tests/hizos186:tests/onbellek197:tests/cekirdek200:tests/onbellek193:tests/vektor205
export KEMGU_ELF_ONBELLEK=1 SUREC_TUR_ISCISI=1
ulimit -c 0
python3 -B tests/vektor205/ikili.py --citler
python3 -B tests/vektor205/olc205.py arm
python3 -B tests/vektor205/olc205.py pc
python3 -B tests/vektor205/ag205.py
python3 -B tests/vektor205/ag205.py --pc
python3 -B tests/vektor205/boru205.py
python3 -B tests/vektor205/boz205.py
python3 -B tests/vektor205/boz205.py --pc
```
