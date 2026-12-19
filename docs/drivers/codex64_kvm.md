# Tek işlemcili x86 bellek doğrulaması

Spark’ta x86 yalnız TCG ile çalıştı. C kabuğunun QMP kaydında UEFI haritası 55.702 kullanılabilir sayfa verdi. 8.267 açılış sayfası (16 ayna, 8 panik, 8.207 DMA, 32 VirtIO, 4 tablo), 2.363 kabuk sayfası (8 /ram, 7 L3, 3 DHCP, 77 parçalama, 2.060 TCP, 208 soket) ve NIC için 43 sayfa düşünce 45.029 boş kalır. Eski 53.137 sayısı 45.029 + 8.053 ELF + 43 NIC + 12 EFI idi. Firmware düzenine bağlıdır.

Yeni kâhin QMP ile okunan UEFI descriptor listesinden 1 MiB–4 GiB kullanılabilir bölgeyi ve çekirdek, yükleyici, ekran, bilgi ve harita rezervlerini hesaplar. ELF ve EFI aralıklarını dosyalarla, tablo tahsislerini etkin CR3 ile, ağ alanlarını semboller ve NIC halkalarıyla doğrular. Beklenen sayfalarla ayırıcı bitleri tek tek eşleşmeli. Her süreçten sonra boş sayfa ve kabuk heap kontrolleri korunur. Bir sayfa eksiği ve sayıyı koruyan bit değişimi de hatadır.

## Claude için x86_64 koşusu

Aynı commit ve aynı OVMF ile, KVM erişimli Linux x86_64 konağında depo kökünden çalıştırın. `auto` KVM seçmezse ikinci koşu KVM kanıtı sayılmaz.

```bash
set -euo pipefail
mkdir -p build/d64-kvm
for kip in tcg auto; do
    export KEMGU_HIZLANDIRICI="$kip"
    python3 tests/qemu/hizlandirici.py --sec x86_64
    make calistir_bm_x86_smp_bellek calistir_bm_x86_kabuk_tahliye 2>&1 | tee "build/d64-kvm/$kip.log"
    grep -E 'QEMU x86_64 |SMP tek vCPU|QMP sayfa dengesi' "build/d64-kvm/$kip.log"
done
```

Her kipte iki derleyici ve iki kapı için dört denge satırını karşılaştırın. Aynı firmware ve ELF için bir sayfanın kaynağını UEFI kullanılabilir toplamı ve açılış tablo sayısıyla ayırın. Önceki koşucunun 53.138 değeri bu makinede yeniden üretilemedi. Farkın kesin nedeni x86 KVM kaydına kadar açık.

## 12. Diğer sayısal kâhinler

`tests/qemu/*.py` içinde Python AST ile assert altındaki karşılaştırmaları taradım. Doğrudan pozitif tamsayı kullanan ve sayfa, çerçeve, bayt, zaman, sayaç, tik, heap veya toplam adlarıyla eşleşen 28 dosyada 41 aday var. Bayt dönüştürmelerini de bulduğu için bu sayı duyarlı eşik sayısı değildir. Parametreyle gelen açılış ve TSC sınırlarını ayrıca okudum.

| Kâhin | Değer | Hızlandırıcı etkisi |
|---|---|---|
| `acilis_suresi`, `arm_acilis_suresi` | x86 iki medyan <650 ms, ARM isteğe bağlı azami ms | Yük ve hızlandırıcı etkiler. TSC tek başına bağımsız saat sayılmaz. |
| `arm_zaman_kahin`, `arm_gic_kahin` | ≥50 tik, 75–125 Hz ve ≥3 kesme | Zaman dilimi ve QMP gecikmesi etkileyebilir. Konak ve konuk birlikte ölçülür. |
| `ag_http_kahin`, `dalga26_uygulama` | ≥950 ve ≥200 konuk tiki | TCG/KVM duvar süresi değişebilir. Protokol alt sınırı korunur. |
| `arm_kilit_kahin`, `smp_kahin` | Sunulanla fark 0–1, sayaç ≤10.000, 0 < sayfa <65.536, TSC hızı pozitif | Serpiştirme değişebilir. Sayfa ve iş sınırları deneyin parçasıdır. |
| `arm_nvme_kahin`, `arm_tlb_yayin`, `dalga43_surec` | 1.024 okuma baytı, 1.000 tur ve 200.402, tek kullanıcı sayfası | İş miktarına veya düzene bağlı, hızdan bağımsız. |
| `dalga52_kemgu_kahin`, `dalga53_llvm` | 0 < heap ≤8.388.608 | Bellek tavanı korunur. |
| TCP pencereleri, ekran renkleri, seri belirteçler, MAC/IP ve aygıt kimlikleri | Protokol veya fikstür değeri | Zaman eşiği değiller. |

Bu taramada ikinci bir sabit UEFI toplamı bulmadım. Bir değişkenden türetilen tüm eşitlikleri otomatik sınıflandırmıyor. Süre tahmin tablosu karar eşiği değildir. Dalga 61–63 ARM ağ süreleri 418,294 / 417,319 / 414,522 sn olduğundan geçmiş yokken kullanılacak tahmini medyana çektim. Bütçe değişmedi.
