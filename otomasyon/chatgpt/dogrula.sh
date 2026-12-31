#!/usr/bin/env bash
# ChatGPT çıktısı doğrulayıcı — bir .kem test dosyasını denetler, bağlar ve çalıştırır.
#   otomasyon/chatgpt/dogrula.sh <test.kem> [...]     (repo kökünden)
#   otomasyon/chatgpt/dogrula.sh --kart               (dil kartındaki örneği ölç)
# Her dosya için: --check · --llvm|clang|çalıştır (exit 0).
# Hepsi geçerse dosya başına "CHATGPT_DOGRULA OK <yol>" basar; ilk hatada exit 1.
set -u
# Çalıştırma zaman aşımı (sn). 30 sn CI'da YETMEDİ (D-737): FAT32 yazma testleri
# self-host ile Spark'ta 14-16 sn, x86 CI koşucusunda 30 sn'yi aştı (exit 124).
# Asılmayı yakalamak için sınır KALIR; yalnız gerçek iş yüküne göre ayarlandı.
ZA="${CHATGPT_ZAMAN_ASIMI:-180}"
EXE=""; case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) EXE=".exe";; esac
KEMGU="build/kemgu${EXE}"; RT="build/kdl_runtime.o"
for x in "$KEMGU" "$RT"; do
  [ -f "$x" ] || { echo "HATA: $x yok — önce: make"; exit 1; }
done
# host-mock MMIO ilkelleri (sürücü testleri mock transport üzerinden koşar)
[ -f build/kdl_runtime_mmio.o ] || make -s build/kdl_runtime_mmio.o >/dev/null
RT="$RT build/kdl_runtime_mmio.o"
W="build/_chatgpt_dogrula_$$"; mkdir -p "$W"; trap 'rm -rf "$W"' EXIT

dosyalar=("$@")
if [ "${1:-}" = "--kart" ]; then
  python3 - "$W/kart_ornek.kem" <<'PY'
import sys, re
s = open("otomasyon/chatgpt/KEMGU_dil_karti.md", encoding="utf-8").read()
m = re.search(r"<!-- ORNEK -->\s*```kemgu\n(.*?)\n```", s, re.S)
if not m: sys.exit("HATA: kartta <!-- ORNEK --> bloğu yok")
open(sys.argv[1], "w", encoding="utf-8").write(m.group(1) + "\n")
PY
  [ $? -eq 0 ] || exit 1
  # Kartın yanında kitapta kullanılan günlük programların modüllerini de çöz.
  # ASan ve çıktı karşılaştırması ayrı calistir_gunluk122 hedefinde kalır.
  python3 -B -X utf8 tests/orta145/kapi.py --denetle || exit 1
  python3 -B -X utf8 tests/ornek234/denetle.py "$KEMGU" || exit 1
  python3 -B -X utf8 tests/tutar266/denetle.py "$KEMGU" || exit 1
  python3 -B -X utf8 tests/kilavuz252/denetle.py "$KEMGU" || exit 1
  python3 -B -X utf8 tests/tur291/denetle.py "$KEMGU" || exit 1
  gunluk=(test/ornekler/gunluk122/*/ana.kem)
  [ "${#gunluk[@]}" -eq 30 ] || { echo "HATA: 30 günlük örnek bekleniyor"; exit 1; }
  for kaynak in "${gunluk[@]}"; do
    "$KEMGU" --check "$kaynak" > "$W/gunluk.chk" 2>&1 || { cat "$W/gunluk.chk"; exit 1; }
  done
  echo "Günlük örneklerin tip denetimi geçti (${#gunluk[@]})"
  python3 -B -X utf8 tools/derleme/tani123.py "$KEMGU" --ornekler --oneri 1 2 3 3b 4 5 || exit 1
  dosyalar=("$W/kart_ornek.kem")
fi
[ ${#dosyalar[@]} -gt 0 ] || { echo "kullanım: $0 <test.kem> ... | --kart"; exit 1; }

for f in "${dosyalar[@]}"; do
  b="$W/$(basename "$f" .kem)"
  "$KEMGU" --check "$f" > "$b.chk" 2>&1 || { echo "HATA[--check] $f"; cat "$b.chk"; exit 1; }
  "$KEMGU" --llvm "$f" > "$b.ll" 2> "$b.err" || { echo "HATA[--llvm] $f"; cat "$b.err"; exit 1; }
  clang -x ir "$b.ll" -x none $RT -o "$b.ikili" 2> "$b.cerr" || { echo "HATA[link] $f"; head -20 "$b.cerr"; exit 1; }
  timeout "$ZA" "$b.ikili" > "$b.out" 2>&1; rc=$?
  [ $rc -eq 0 ] || { echo "HATA[çalıştır] $f exit=$rc"; head -40 "$b.out"; exit 1; }
  echo "CHATGPT_DOGRULA OK $f"
done
