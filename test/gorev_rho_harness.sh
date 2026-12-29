#!/usr/bin/env bash
# [D-805] GÖREV BÖLGESİ (ρ_sahip) HAPSEDİLME KANITI KAPISI.
#
# D-309 görevin bölgesini join'de YALNIZ pozitif bir hapsedilme kanıtı varsa
# serbest bırakır (`kdl_gorev_basla_kapanis`ın 4. argümanı = rho_serbest). Kanıt
# yanlışsa serbest bırakma USE-AFTER-FREE'dir ve SESSİZDİR: serbest bellek hâlâ
# eski değerleri taşıdığı için program yine doğru cevabı verir (ölçüldü: exit 42).
# `codegen_diff` yalnız çıkış koduna baktığı için bu sınıfa KÖRDÜR; bölge_operand
# yalnız dizi tahsislerinin ρ sınıfını karşılaştırır. Bu kapıdan önce iki
# derleyicinin kanıt paritesini HİÇBİR ŞEY ölçmüyordu — ve self-host kanıtı üç
# yerde sağlamsızdı (D-805: bağlama çözümü, çağrılan gövdede yanlış kapsam, `ver`
# ifadesinin içi taranmıyordu).
#
# [D-1333] Aynı argümanın 2. biti: görev ortamının sahibidir (literal kapanış) ve ortam birleştirmede bırakılır. Fikstür
# `// ORTAM_BEKLE: 0,1,..` ile bunu, `// SIZINTI_BEKLE: yok` ile hiçbir şeyin sızmadığını söyler (LeakSanitizer; Windows'ta yok).
#
# Görev başlatan depo dosyalarındaki bayrakları say. Fikstürlerde
# RHO_BEKLE başlığını doğrula ve çalıştırılabilir olanları ASan ile sına.
set -u
CODEGEN="${CODEGEN:-build/codegen${EXE=}}"
[ -x "$CODEGEN" ] || CODEGEN="build/codegen"
for x in "$CODEGEN"; do [ -x "$x" ] || { echo "🔴 ikili yok: $x"; exit 2; }; done
# ⚠ `command -v setarch` YETMEZ (D-551): gerçekten ÇALIŞTIĞINI ölç.
ASAN_RUN=""
if setarch -R true >/dev/null 2>&1; then ASAN_RUN="setarch -R"; fi
source test/calisma_dizini.sh
W=$(calisma_ac build/gorev_rho) || exit 1
calisma_izle "$W"
hata=0

bayrak() {   # $1 = .ll → "0,1,..." (spawn sırasıyla)
    grep -oE "call ptr @kdl_gorev_basla_kapanis\([^)]*\)" "$1" \
        | grep -oE "i32 [0-9]+\)$" | tr -d ')' | awk -v o="${2:-0}" '{ if (o) print int($2 / (2 * o)) % 2; else print $2 % 2 }' | paste -sd, -
}
sizar=1; case "$(uname -s)" in Linux) ;; *) sizar=0 ;; esac

# (1) PARİTE — süreç ikamesi YOK (D-563: MSYS2 araçlarıyla çalışmaz).
# Yalnız DEPO dosyaları (`git ls-files`): düz `grep -r .` git'in yok saydığı
# `.claude/worktrees/` altındaki başka oturumların kopyalarını da tarıyordu (ölçüldü:
# 46 yerine ~150 dosya). Geliştirici kabuğunda görünmüyordu: orada `grep` bir kabuk
# İŞLEVİYDİ ve o dizinleri atlıyordu (ölçüldü: 0 / 106 eşleşme); harness etkileşimsiz
# koşar ve gerçek `grep`i kullanır.
# ⚠ `-z` / `xargs -0` ŞART: düz `git ls-files` ASCII dışı yolları TIRNAKLI kaçışla basar
# (`"k\303\274t\303\274phane/..."`), `grep` o adı bulamaz ve dosya SESSİZCE atlanırdı.
git ls-files -z '*.kem' 2>/dev/null | xargs -0 grep -l "görev_başlat" 2>/dev/null | sort > "$W/liste"
n=0
while IFS= read -r f; do
    s=""
    timeout 60 "$CODEGEN" --llvm "$f" > "$W/p.s.ll" 2>/dev/null && s=$(bayrak "$W/p.s.ll")
    [ -z "$s" ] && continue
    n=$((n+1))
done < "$W/liste"
[ "$n" -gt 0 ] || { echo "🔴 BAYRAK: görev başlatan hiç dosya ölçülmedi"; hata=1; }
echo "  bayrak: $n dosya ölçüldü"

# (2)+(3) — ASan runtime BİR KEZ derlenir.
if ! clang -fsanitize=address -c runtime/kdl_runtime.c -o "$W/rt.o" 2>"$W/rt.err" ||
   ! clang -fsanitize=address -c runtime/kdl_runtime_mmio.c -o "$W/mmio.o" 2>>"$W/rt.err"; then
    echo "🔴 ASan runtime derlenemedi"; head -3 "$W/rt.err"; exit 2
fi
m=0; ort=0; don=0
for f in test/gorev_rho/r*.kem; do
    [ -f "$f" ] || continue
    b=$(basename "$f" .kem)
    bek=$(grep -m1 -oE "RHO_BEKLE: [0-9,]+" "$f" | awk '{print $2}')
    [ -n "$bek" ] || { echo "  🔴 $b: RHO_BEKLE başlığı yok"; hata=1; continue; }
    kosum=1; grep -q "^// KOSUM: yok" "$f" && kosum=0
    m=$((m+1))
    # [D-880] `// TIP_BEKLE: L002[,...]`: fikstür iyi tiplenmiş programda artık OLUŞAMAYAN bir şekli
    # (ör. kanaldan gönderdiği diziyi okumak — R-KANAL taşıması, G23) BİLEREK kurar. Önce İKİ checker'ın
    # tam o tanı kümesini verdiği ölçülür; sonra yapısal/ASan kanıtı `--tip-atla` ile sürer. Tanı kümesi
    # boş çıkarsa (kural kaldırılmış) ya da farklıysa kırmızı.
    ek=""
    tbek=$(grep -m1 -oE "TIP_BEKLE: [A-Z0-9,]+" "$f" | awk '{print $2}')
    if [ -n "$tbek" ]; then
        sk=$(timeout 60 "$CODEGEN" --checkdump "$f" 2>/dev/null | awk '$1 ~ /^[A-Z]+[0-9]+$/ {print $1}' | sort -u | paste -sd, -)
        [ "$sk" = "$tbek" ] || { echo "  🔴 $b self TİP: tanı=[$sk] beklenen=[$tbek]"; hata=1; }
        ek="--tip-atla"
    fi
    et=codegen
    cc="$CODEGEN"
    if ! timeout 60 "$cc" --llvm $ek "$f" > "$W/$et.ll" 2>/dev/null; then
        echo "  🔴 $b $et: IR üretilemedi"; hata=1; continue
    fi
    g=$(bayrak "$W/$et.ll")
    if [ "$g" != "$bek" ]; then
        echo "  🔴 $b $et BEKLENTİ: bayrak=[$g] beklenen=[$bek]"; hata=1
    fi
    obek=$(grep -m1 -oE "ORTAM_BEKLE: [0-9,]+" "$f" | awk '{print $2}')
    if [ -n "$obek" ]; then
        o=$(bayrak "$W/$et.ll" 1); ort=$((ort+1))
        [ "$o" = "$obek" ] || { echo "  🔴 $b $et ORTAM: bayrak=[$o] beklenen=[$obek]"; hata=1; }
    fi
    dbek=$(grep -m1 -oE "DONUS_BEKLE: [0-9,]+" "$f" | awk '{print $2}')   # [D-1620] bit 2: bölge birleştirmede çağıranınkine katılır
    if [ -n "$dbek" ]; then
        o=$(bayrak "$W/$et.ll" 2); don=$((don+1))
        [ "$o" = "$dbek" ] || { echo "  🔴 $b $et DÖNÜŞ: bayrak=[$o] beklenen=[$dbek]"; hata=1; }
    fi
    [ "$kosum" -eq 1 ] || continue
    python3 tools/derleme/ir_isaretle.py address "$W/$et.ll" || { echo "🔴 IR işaretlenemedi"; exit 1; }
    if ! clang -fsanitize=address -x ir "$W/$et.ll" -x none "$W/rt.o" "$W/mmio.o" -o "$W/$et.a" 2>/dev/null; then
        echo "  🔴 $b $et: ASan ikilisi linklenemedi"; hata=1; continue
    fi
    dl=0; [ "$sizar" -eq 1 ] && grep -q "^// SIZINTI_BEKLE: yok" "$f" && dl=1
    ASAN_OPTIONS=detect_leaks=$dl timeout 60 $ASAN_RUN "$W/$et.a" >/dev/null 2>"$W/$et.err"; arc=$?
    # POZİTİF KANIT (D-551): 127/124 = hiç koşmadı / asıldı → ölçüm YAPILMADI.
    if [ "$arc" -eq 127 ] || [ "$arc" -eq 124 ]; then
        echo "  🔴 $b $et SAĞLIK: ASan ikilisi KOŞMADI (rc=$arc)"; hata=1; continue
    fi
    if grep -q "ERROR: LeakSanitizer" "$W/$et.err"; then
        echo "  🔴 $b $et SIZINTI: $(grep -m1 "^SUMMARY" "$W/$et.err")"; hata=1; continue
    fi
    if grep -q "ERROR: AddressSanitizer" "$W/$et.err"; then
        echo "  🔴 $b $et SAĞLIK: $(grep -m1 -oE 'AddressSanitizer: [a-z-]+' "$W/$et.err")"; hata=1; continue
    fi
    if [ "$arc" -ne 42 ]; then echo "  🔴 $b $et DAVRANIŞ: exit=$arc (beklenen 42)"; hata=1; fi

done
[ "$m" -gt 0 ] || { echo "🔴 test/gorev_rho fikstürü yok"; hata=1; }
[ "$ort" -gt 1 ] || { echo "🔴 ORTAM_BEKLE taşıyan fikstür eksik ($ort)"; hata=1; }
[ "$don" -gt 1 ] || { echo "🔴 DONUS_BEKLE taşıyan fikstür eksik ($don)"; hata=1; }
if [ "$hata" -eq 0 ]; then
    echo "=== görev ρ_sahip kanıtı: bayrak $n dosya · beklenti+ASan $m fikstür ==="
    exit 0
fi
echo "=== görev ρ_sahip kanıtı: BAŞARISIZ ==="
exit 2
