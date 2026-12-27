#!/usr/bin/env bash
# [D-763] Yığın geri alma değişmezi. Self-host döngü geçicilerinin yığınını YALNIZ döngü gövdesinin
# sonunda geri alır. Literal / by-value dizi elemanı yardımcısının hemen ardından geri almak (D-753)
# YANLIŞTI: LLVM büyük yapı kopyasını geri almadan SONRAYA erteliyor, veri yığın işaretçisinin altında
# kalıyor ve araya giren kesme onu eziyordu (KEMGU-OS'ta aralıklı USB/ELF hataları; x86 xhci_adim
# makine kodunda ölçüldü). Kapı: her `stackrestore`dan sonraki 3 komut içinde döngü geri dalı
# (`br label`) olmalı. Davranışsal kapılar bu sınıfı GÖRMEZ (kesme zamanlamasına bağlı, aralıklı).
# [D-1160] İkinci değişmez: döngü içindeki her `alloca`, kendisinden ÖNCE alınmış kayda dönen bir geri almayla
# karşılanır (tools/derleme/yigin_dongu.py). Kayıt gövdenin başındayken koşulun yuvaları her turda birikiyordu.
# Kapsam: dört birim, bütün test/cg_korpus ve `cg_kosul_yigin.kem`in `--tahliye` hâli. Sonra o dosya 256 KB yığın ve
# 5 milyon turla koşar.
# [G211] Konakta yuvalar işlev girişinde açılır; turda yuva açılmayan döngüde geri alma YOKTUR (her belleğe yazabilir sayıldığı
# için eniyileyiciyi durdurur). İkinci değişmez bunu da denetler; `stackrestore` toplamı 0 ise ölçü boştur.
set -u
cd "$(dirname "$0")/.."
CODEGEN="${CODEGEN:-build/codegen}"
RT_O="${RT_O:-build/kdl_runtime.o}"
[ -f "$RT_O" ] || { echo "  🔴 $RT_O yok"; exit 2; }
[ -x "$CODEGEN" ] || { echo "  🔴 $CODEGEN yok"; exit 2; }
source test/calisma_dizini.sh
W=$(calisma_ac build/_yigin_geri) || exit 1
calisma_izle "$W"
kirmizi=0; toplam=0; tum=0
for f in test/cg_korpus/cg_dongu_yapi_yigin.kem test/cg_korpus/cg_dizi_yaz_genislik.kem test/ornekler/programlar/sikistir/ana.kem test/ornekler/kem_os_x86_kabuk.kem; do
  if [ "$f" = test/ornekler/kem_os_x86_kabuk.kem ]; then
    RT=$(grep -m1 '^RT="' test/bm_x86_uefi_harness.sh | sed 's/^RT="//;s/"$//')
    RT="$RT runtime/mimari/x86_64/kem_surec_hw.kem runtime/mimari/x86_64/kem_rtc_hw.kem test/ornekler/kem_os_x86_blok_ortak.kem test/ornekler/kem_os_vfs_ortak.kem test/ornekler/kem_os_x86_vfs_ortak.kem"
    cat $RT "$f" > "$W/birim.kem"; arg="--mimari x86_64-none"
  else cp "$f" "$W/birim.kem"; arg=""; fi
  kaynak="$W/birim.kem"; [ -z "$arg" ] && kaynak="$f"   # modül yolu dosyanın yerinden çözülür
  if ! "$CODEGEN" --llvm $arg "$kaynak" > "$W/b.ll" 2>"$W/err"; then echo "  🔴 $f: IR üretilemedi"; head -3 "$W/err"; kirmizi=$((kirmizi+1)); continue; fi
  cp "$W/b.ll" "$W/b_$(basename "$f" .kem).ll"
  sonuc=$(python3 - "$W/b.ll" <<'PY'
import sys
s=open(sys.argv[1],encoding='utf-8').read().split('\n')
r=[i for i,l in enumerate(s) if 'call void @llvm.stackrestore' in l]
kotu=[i for i in r if not any(x.strip().startswith('br label') for x in s[i+1:i+4])]
print(len(r), len(kotu), (s[kotu[0]+1].strip() if kotu else ''))
PY
)
  set -- $sonuc; toplam=$((toplam+1))
  if [ "$2" -ne 0 ]; then echo "  🔴 $f: $2/$1 stackrestore döngü sonunda DEĞİL (ilk: $3)"; kirmizi=$((kirmizi+1))
  else echo "  ✓ $f: $1 stackrestore, hepsi döngü geri dalından önce"; tum=$((tum+$1)); fi
done
[ "$tum" -gt 0 ] || { echo "  🔴 hiçbir birimde stackrestore yok: ölçü boş"; kirmizi=$((kirmizi+1)); }
if python3 -B tools/derleme/yigin_dongu.py "$W/b_"*.ll > "$W/dongu"; then echo "  ✓ dört birim: $(awk -F'\t' '/korumasız$/{n+=$3} END{print n+0}' "$W/dongu") döngü içi alloca, hepsi her turda geri veriliyor"
else echo "  🔴 yığını her turda büyüten alloca:"; grep -v '	0 korumasız$' "$W/dongu" | head -12; kirmizi=$((kirmizi+1)); fi
toplam=$((toplam+1))
# Korpus. Tanı alan örnekler IR vermez; sayıları yazılır, çoğalırsa kapsam erimiş demektir.
n=0; yok=0
for f in test/cg_korpus/*.kem; do
  a=$(basename "$f" .kem); n=$((n+1))
  "$CODEGEN" --llvm "$f" > "$W/k_$a.ll" 2>/dev/null || { yok=$((yok+1)); rm -f "$W/k_$a.ll"; }
done
KY=test/cg_korpus/cg_kosul_yigin.kem
"$CODEGEN" --llvm --tahliye "$KY" > "$W/k_tahliye.ll" 2>/dev/null || { echo "  🔴 $KY --tahliye: IR yok"; kirmizi=$((kirmizi+1)); }
if [ $((yok*20)) -gt "$n" ]; then echo "  🔴 korpusun $yok/$n dosyası IR vermedi"; kirmizi=$((kirmizi+1)); fi
if python3 -B tools/derleme/yigin_dongu.py "$W/k_"*.ll > "$W/dongu"; then echo "  ✓ korpus: $((n-yok)) birim (IR'sız $yok), $(awk -F'\t' '/korumasız$/{n+=$3} END{print n+0}' "$W/dongu") döngü içi alloca, hepsi geri veriliyor"
else echo "  🔴 korpusta yığını her turda büyüten alloca:"; grep -v '	0 korumasız$' "$W/dongu" | head -12; kirmizi=$((kirmizi+1)); fi
toplam=$((toplam+1))
python3 - "$KY" "$W/uzun.kem" <<'PY' || kirmizi=$((kirmizi+1))
import sys
s=open(sys.argv[1],encoding='utf-8').read()
assert s.count('= 1_000_000;')==1, 'TUR sabiti bulunamadı'
open(sys.argv[2],'w',encoding='utf-8').write(s.replace('= 1_000_000;','= 5_000_000;'))
PY
for t in "" --tahliye; do for O in -O0 -O2; do
  toplam=$((toplam+1))
  "$CODEGEN" --llvm $t "$W/uzun.kem" > "$W/uzun.ll" && clang -w $O -x ir "$W/uzun.ll" -x none "$RT_O" -lm -lpthread -o "$W/uzun" || { echo "  🔴 uzun koşu kurulamadı ($t $O)"; kirmizi=$((kirmizi+1)); continue; }
  ( ulimit -s 256; exec "$W/uzun" ) > /dev/null 2>&1; rc=$?
  if [ $rc -eq 42 ]; then echo "  ✓ 5 milyon tur, 256 KB yığın $O $t"; else echo "  🔴 5 milyon tur, 256 KB yığın $O $t: çıkış $rc (42 beklenir)"; kirmizi=$((kirmizi+1)); fi
done; done
echo "=== yığın geri alma değişmezi: $((toplam-kirmizi))/$toplam ==="
[ $kirmizi -eq 0 ]
