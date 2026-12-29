#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
# [D-768] Ölçüm `/usr/bin/time -v` ister; yoksa (Windows CI) BİLDİREREK atla
# (D-566 perf_bellek emsali — sessiz atlama DEĞİL).
# Yetenek, aracı ÇALIŞTIRACAK süreçten ölçülür: Windows CI'da bash (MSYS) /usr/bin/time'ı
# görür ama ölçümü yapan yerel Windows Python'u o yolu açamaz (FileNotFoundError, ölçüldü).
if ! python3 -c 'import os,subprocess,sys; sys.exit(0 if os.access("/usr/bin/time", os.X_OK) and subprocess.run(["/usr/bin/time","-v","true"],capture_output=True).returncode==0 else 1)' 2>/dev/null; then
    echo "ATLANDI (/usr/bin/time ölçüm sürecinden çalıştırılamıyor — derleme ölçümü yapılmadı)"; exit 0
fi
# [D-1068] Derleyicinin kendi IR'ında alan okumak için bütün `Ayr` yüklenmemeli: 112 böyle okuma clang'ı 11,2 GB'a çıkarıyor
# ve 16 GB'lık CI makinesini düşürüyordu.
n=$(grep -c 'extractvalue %Ayr ' build/codegen.ll || true)
[ "$n" -eq 0 ] || { echo "🔴 build/codegen.ll: $n alan okuması bütün Ayr'ı yüklüyor"; exit 1; }
w=$(mktemp -d build/derleme-olcum.XXXXXX)
source test/calisma_dizini.sh
calisma_izle "$w"
python3 test/olcum/ic_ice.py "$w/ic_ice"   # [D-1296]
UEFI_CALISMA_DIZINI="$w/uefi" UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
python3 test/olcum/derleme.py "$w/uefi/comb.kem" "$w" "$@"
# JSON kullanıcıya sunulan kalıcı ölçüm ürünüdür. IR ve geçici ikililer temizlenir.
mv -f -- "$w/olcum.json" build/derleme_olcum.json
echo "DERLEME OK build/derleme_olcum.json"
