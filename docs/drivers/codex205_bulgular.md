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

ARM Model B sınırları korundu. Token 23.944 bayt, LLVM aracı 1.561.912 bayt. Dalga 56 üreticisi ve paket bağlama da geçti. Yerleşim denetimi dosya boyuyla yetinmez, her PT_LOAD sonunu öbek tabanıyla karşılaştırır.

## Yazmaçlar

ARM dosya sürecinde ael_yeni tüm tahsisi, gömülü süreçte kap_hazirla 816 baytı temizler. İlk 800 bayt kullanıcı çerçevesi, son iki sözcük EL1 dönüşü ve kayıt adresi. KAP_KAYDET hem SVC hem IRQ için q0…q31 ve FPCR/FPSR'yi kaydeder. Artık kap_istisna çağrısından önce iki denetim yazmacı da temizlenir. kap_es_yukle geri yükler. EL1'e dilim sonu dönüşünde d8…d15 ve çağıranın FP durumu ayrı yığından gelir.

PC'de kxs_fp_kur 512 baytı sıfırlar. XMM0…15 ve istisna durum bitleri sıfırdır. **MXCSR ve x87 FCW tümüyle sıfır değildir.** Mevcut ABI başlangıçları 0x1f80 ve 0x037f korunur. Sıfır maske kayan nokta istisnalarını açardı. kxs_fp_gir ve kxs_fp_cik hem tek işlemcide hem SMP işçisinde aynı yuvayı kullanır. FXSAVE64 alanı 16'ya hizalı, adım 1040 bayt. ARM girişinde SP, PC'de SysV işlev girişinde RSP+8, çağrıdan hemen önce RSP 16'ya hizalı.

Başlangıç kitaplığına girmeyen iki çocuk her yazmacın iki yarısını ayrı desenle doldurur. Denetim kipleri de farklıdır. Her turda kimlik çağrısı, her çocukta en az sekiz zamanlayıcı tiki ve beş çiftte on başarılı çıkış gerekir. PC'de 93 ve 92 çağrılarıyla CPU değişikliği istenir ve doğrulanır. ARM zamanlayıcısı dosya sürecini PID'ye göre dağıtır. İki işlemci ve tek işlemci ayrı sınanır. Aynı ARM PID'sinin işlemciler arası göçü bu ilkeyle ölçülemez.

## Derleyici ve araç bulguları

C205-001 · Clang 18 AArch64 genel yazmaç kipinde `stdlib.regex.rx_sabit_tara` (bul, grep, sunucu) ve JSON'da `stdlib.json.ja_dizin` için seçimde durdu. Tanı “Do not know how to split the result of this operator!”. SIMD açılınca aynı kaynaklar derlendi. PC'de eski genel yazmaç kipinde JSON'un ondalık yolu __floatdidf ve __divdf3 istedi. Çözümsüz simgeyle ölçüm yapılmadı. Derleyici kaynakları değiştirilmedi.

Dalga 132 JSON'da kullanılan kdl_metin_tam_gecerli, kullanıcı birimine zaten eklenen runtime/kem_dizi_genis.kem içinde tanımlıydı. ELF denetimine bu ad eklendi. Dalga 197 önbelleği Dalga 192'de dört ölçümü sıcak hale getiriyordu. Her yola ayrı dosya verildi. Dizin okumasında 13, iki ayrı soğuk yürüyüşte 26 istek ölçüldü. Tavan 389'dan 20'ye indi. Eksik iz ve tekrar reddi etkin.
