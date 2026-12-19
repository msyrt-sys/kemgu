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
