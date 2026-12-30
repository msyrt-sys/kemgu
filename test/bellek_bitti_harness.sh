#!/usr/bin/env bash
# [D-1071] BELLEK BİTİNCE PANİK. Bölge ayırma boş işaretçi dönünce dizi ve metin işlemleri sessizce boş değerle sürüyordu.
# İlk bölümde her program adres alanı sınırıyla koşar: çıkış 134 + `PANIK:` beklenir; 3 = yanlış değerle sürdü, 0 = bellek yetti.
set -u
KEMGU="${KEMGU:-build/kemgu${EXE=}}"
RT="${RT:-build/kdl_runtime.o}"
for x in "$KEMGU" "$RT"; do [ -e "$x" ] || { echo "🔴 yok: $x"; exit 2; }; done
if [ "$(uname -s)" != Linux ]; then echo "ATLANDI (adres alanı sınırı yalnız Linux'ta): bellek bitti"; exit 0; fi
KOK=$(pwd)
source test/calisma_dizini.sh
source test/panik182.sh
bellek_sinirla() {
    if (( ${#panik_komutu[@]} == 0 )); then ulimit -c 0; fi
    ulimit -v "$1" || exit 2
}
W=$(calisma_ac "$KOK/build/bellek_bitti") || exit 1
calisma_izle "$W"
hata=0; n=0
for p in metin dizi sayi; do
    for kip in --tahliye-yok --tahliye; do
        "$KEMGU" --llvm $kip test/bellek_bitti/$p.kem > "$W/$p.ll" && clang -O1 -w "$W/$p.ll" "$RT" -lm -lpthread -o "$W/$p" || { echo "🔴 kurulamadı: $p"; exit 2; }
        for sinir in 60000 90000 150000; do
            { (bellek_sinirla "$sinir"; exec "${panik_komutu[@]}" "$W/$p") > "$W/cikti" 2> "$W/hata"; rc=$?; } 2>/dev/null
            n=$((n+1))
            if [ $rc -ne 134 ] || ! command grep -q "^PANIK: " "$W/hata"; then
                echo "  🔴 $p $kip sınır=$sinir: çıkış $rc (134 beklenir) · $(head -c 160 "$W/hata")"; hata=1
            fi
            # [D-1365] panikten önce yazılan satır dosyada durur
            [ "$(cat "$W/cikti")" = 41 ] || { echo "  🔴 $p $kip sınır=$sinir: panikten önceki çıktı kayıp"; hata=1; }
        done
    done
done
# [D-1080…D-1088] Sessiz yanlış uçları (yalnız Linux'ta kurulabilenler): kur <ad> · dene <ad> <beklenen çıkış> <ileti> [arg]
kur() { "$KEMGU" --llvm test/bellek_bitti/$1.kem > "$W/$1.ll" && clang -O1 -w "$W/$1.ll" "$RT" -lm -lpthread -o "$W/$1" || { echo "🔴 kurulamadı: $1"; exit 2; }; }
# [D-1118] cekirdek_kur <bölüm> <ad>: aynı programı çekirdek çalışma zamanının bölümüyle bağlar → $W/cekirdek_<bölüm>
cekirdek_kur() {
    local c="$W/cekirdek_$1" b=test/bellek_bitti/cekirdek_bolum.py
    python3 -B $b kaynak "$1" "$c.kem" "test/bellek_bitti/$2.kem" || exit 2
    if [[ $1 == metin ]]; then
        # C233-001: bölüm çıkarıcı henüz kem_strlen bağımlılığını almıyorsa tamamla.
        python3 - "$c.kem" <<'PY_NUL' || exit 2
from pathlib import Path
import sys
yol = Path(sys.argv[1])
imza = "çıplak işlev kem_nul_ara("
if imza not in yol.read_text(encoding="utf-8"):
    s = Path("runtime/kem_heap.kem").read_text(encoding="utf-8")
    bas = s.index(imza)
    with yol.open("a", encoding="utf-8", newline="") as f:
        f.write("\n" + s[bas:s.index("\n}\n", bas)+3])
PY_NUL
    fi
    "$KEMGU" --llvm "$c.kem" > "$c.ll" && python3 -B $b ir "$c.ll" &&
        clang -O1 -w "$c.ll" test/bellek_bitti/uart.c "$RT" -Wl,--allow-multiple-definition -lm -lpthread -o "$c" || { echo "🔴 kurulamadı: çekirdek $1"; exit 2; }
}
dene() {
    { (bellek_sinirla 7000000; exec "${panik_komutu[@]}" env ${ONCE:+LD_PRELOAD="$ONCE"} "$W/$1" ${4:-}) > "$W/cikti" 2> "$W/hata"; rc=$?; } 2>/dev/null
    n=$((n+1))
    if [ $rc -ne $2 ] || { [ -n "$3" ] && ! command grep -q "$3" "$W/hata"; }; then
        echo "  🔴 $1 ${4:-}: çıkış $rc ($2 beklenir) · $(head -c 600 "$W/cikti" | tr '\0' '0') $(head -c 160 "$W/hata")"; hata=1
    fi
}
# [D-1115] stdlib'de dönüş tipine sığmayan sonuç: her durumun iletisi kaynaktaki yorumunda. İleti İLK satır olmalı.
kur tasma; "$W/tasma" > "$W/say"; durum=0
while IFS= read -r satir; do
    ileti=${satir##*// }
    dene tasma 134 "" $durum
    [ "$(head -1 "$W/hata")" = "$ileti" ] || { echo "  🔴 tasma $durum: beklenen '$ileti', gelen '$(head -1 "$W/hata")'"; hata=1; }
    durum=$((durum+1))
done < <(command grep "^    eğer i == " test/bellek_bitti/tasma.kem)
[ "$durum" = "$(cat "$W/say")" ] && [ "$durum" -gt 30 ] || { echo "  🔴 tasma: $durum durum okundu, program $(cat "$W/say") diyor"; hata=1; }
kur uzun; dene uzun 134 "^PANIK: metin cok uzun"
cekirdek_kur metin uzun; dene cekirdek_metin 134 "^PANIK: metin cok uzun"   # [D-1142]
mkdir -p "$W/uc"; kur uclar
if [ "$(id -u)" = 0 ]; then echo "ATLANDI (root izin 000'ı görmez): izinsiz dosya uçları"; dene uclar 0 "" "$W/uc"
else : > "$W/uc/izinsiz"; chmod 000 "$W/uc/izinsiz"; dene uclar 0 "" "$W/uc izinli"; fi
# [D-1118] Kanal kapasitesi iki çalışma zamanında aynı: kapasite kadar ileti sığar, bir fazlası bekler (124 = süre doldu).
kur kanal
cekirdek_kur kanal kanal
for k in kanal cekirdek_kanal; do
    for olcu in "0 16 0" "0 17 124" "-5 16 0" "-5 17 124" "1 1 0" "1 2 124" "40 40 0" "40 41 124"; do
        read -r istenen adet bek <<< "$olcu"
        timeout 3 "$W/$k" "$istenen" "$adet"; rc=$?; n=$((n+1))
        [ $rc = "$bek" ] || { echo "  🔴 $k kapasite=$istenen ileti=$adet: çıkış $rc ($bek beklenir)"; hata=1; }
    done
done
kur karakter; dene karakter 0 ""
[ "$(od -An -tx1 "$W/cikti" | tr -d ' \n')" = 000a410a ] || { echo "  🔴 karakter: $(od -An -tx1 "$W/cikti")"; hata=1; }
kur soket
coproc DINLEYICI { exec python3 -c 'import socket
s = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(1); s.settimeout(60)
print(s.getsockname()[1], flush=True)
s.accept()[0].close()'; }
dinleyici=$DINLEYICI_PID
if ! read -r -t 10 kapi <&"${DINLEYICI[0]}"; then
    echo "🔴 Dinleyici kapı numarasını yazmadı"
    kill "$dinleyici" 2>/dev/null
    wait "$dinleyici"
    exit 1
fi
dene soket 0 "" "$kapi"; wait "$dinleyici" || hata=1
clang -shared -fPIC -o "$W/ariza.so" test/bellek_bitti/ariza.c || { echo "🔴 kurulamadı: ariza.c"; exit 2; }
kur kurulum
ONCE="$W/ariza.so"
for ne in kilit semafor bariyer kanal; do dene kurulum 134 "^PANIK: $ne kurulamadi" $ne; done
dene kurulum 0 "" dizin
[ $hata = 0 ] && echo "BELLEK BİTTİ OK: $n koşu"
exit $hata
