#!/usr/bin/env bash
# [D-763] Yığın geri alma değişmezi. Self-host döngü geçicilerinin yığınını YALNIZ döngü gövdesinin
# sonunda geri alır. Literal / by-value dizi elemanı yardımcısının hemen ardından geri almak (D-753)
# YANLIŞTI: LLVM büyük yapı kopyasını geri almadan SONRAYA erteliyor, veri yığın işaretçisinin altında
# kalıyor ve araya giren kesme onu eziyordu (KEMGU-OS'ta aralıklı USB/ELF hataları; x86 xhci_adim
# makine kodunda ölçüldü). Kapı: her `stackrestore`dan sonraki 3 komut içinde döngü geri dalı
# (`br label`) olmalı. Davranışsal kapılar bu sınıfı GÖRMEZ (kesme zamanlamasına bağlı, aralıklı).
# [G211] Konakta yuvalar işlev girişinde açılır; turda yuva açılmayan döngüde geri alma YOKTUR (her belleğe yazabilir sayıldığı
# için eniyileyiciyi durdurur). Değişmez bu yüzden iki yönlü: turda `alloca` varsa o döngünün sonunda `stackrestore` da vardır.
set -u
cd "$(dirname "$0")/.."
CODEGEN="${CODEGEN:-build/codegen}"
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
  sonuc=$(python3 - "$W/b.ll" <<'PY'
import re
import sys
s=open(sys.argv[1],encoding='utf-8').read().split('\n')
r=[i for i,l in enumerate(s) if 'call void @llvm.stackrestore' in l]
kotu=[i for i in r if not any(x.strip().startswith('br label') for x in s[i+1:i+4])]
# Geri dal: hedef etiketi daha yukarıda. İçten dışa: turda açılan ve iç döngünün geri almadığı yuva, bu döngüde geri alınmalı.
acik=yuva=0
bas=0
for son in [i for i,l in enumerate(s) if l=='}']:
    bas=next((i for i in range(bas,son) if s[i].startswith('define ')),son)
    etiket={}
    dongu=[]
    alloca=[]
    for i in range(bas,son):
        m=re.match(r'([\w.]+):',s[i])
        if m:
            etiket[m[1]]=i
        elif ' = alloca ' in s[i] and len(etiket)>1:   # ilk etiket giriş bloğu
            alloca.append(i)
        for h in re.findall(r'label %([\w.]+)',s[i]) if s[i].startswith('  br ') else []:
            if h in etiket:
                dongu.append((i-etiket[h],etiket[h],i))
    for _,h,b in sorted(dongu):
        ic=[a for a in alloca if h<a<b]
        if ic:
            yuva+=len(ic)
            if not any('@llvm.stackrestore' in x for x in s[b-3:b]):
                acik+=len(ic)
            alloca=[a for a in alloca if a not in ic]
    bas=son
print(len(r), len(kotu), yuva, acik, (s[kotu[0]+1].strip() if kotu else ''))
PY
)
  set -- $sonuc; toplam=$((toplam+1))
  if [ "$2" -ne 0 ]; then echo "  🔴 $f: $2/$1 stackrestore döngü sonunda DEĞİL (ilk: $5)"; kirmizi=$((kirmizi+1))
  elif [ "$4" -ne 0 ]; then echo "  🔴 $f: turda açılan $4/$3 yuva döngü sonunda geri alınmıyor"; kirmizi=$((kirmizi+1))
  else echo "  ✓ $f: $1 stackrestore, hepsi döngü geri dalından önce; turda açılan $3 yuva geri alınıyor"; tum=$((tum+$1)); fi
done
[ "$tum" -gt 0 ] || { echo "  🔴 hiçbir birimde stackrestore yok: ölçü boş"; kirmizi=$((kirmizi+1)); }
echo "=== yığın geri alma değişmezi: $((toplam-kirmizi))/$toplam birim ==="
[ $kirmizi -eq 0 ]
