#!/usr/bin/env bash
# ============================================================================
# check_genis_harness.sh — KAPISIZ KALAN yüzeylerde `--check` paritesi (D-428).
# ----------------------------------------------------------------------------
# NEDEN VAR: bu oturumda parite hataları defalarca ÖLÇÜLMEMİŞ yüzeyde bulundu.
# En sert örnek D-427: `drivers/virtio` hiçbir kapının altında değildi ve
# D-424'ün tip kapısı orada derlemeyi KIRDI — hiçbir kapı görmedi.
# Dizin sayımı yapılınca `test/snapshots` (82 dosya!) başta olmak üzere
# ALTI yüzeyin daha kapısız olduğu görüldü:
#   test/snapshots · test/ornekler/eski · test/stdlib · test/asan_matris ·
#   test/crossfile · stdlib/ (kök)
# Elle taranan her ölçüm er ya da geç eskir; kapı eskimez.
#
# Kapsam: `--check` paritesi (C `--checkdump` vs self `--check`) — tanı
# KODU + SATIR + SÜTUN birebir. Codegen/IR bu kapının işi DEĞİL (o yüzeyler
# `codegen_diff`/`codegen_genis`/`yapi_diff`e ait).
#
# Kullanım: bash test/check_genis_harness.sh (veya make calistir_check_genis)
# ============================================================================
set -u
# [D-469] EXE uzantisi: Makefile `export EXE` ile gelir. Dogrudan cagrimda
# (make'siz) TANIMSIZ olurdu ve `set -u` altinda harness COKERDI -> ikilinin
# varligindan TESPIT et. Windows: .exe, Linux/macOS: bos.
: "${EXE=$(test -x build/kemgu.exe && echo .exe)}"
KEMGU=${KEMGU:-build/kemgu${EXE}}
CODEGEN=${CODEGEN:-build/codegen${EXE}}
# [D-562] GECICI DIZIN DEPO-GORELI. `/tmp` KULLANILAMAZ: Windows'ta
# recipe kabugu (Git-for-Windows sh) ile MSYS2 araclari (diff, cmp)
# AYRI `/tmp` baglamalari cozer -> ayni dizgi iki farkli gercek dizine
# isaret eder ve dosya 'yok' gorunur. D-561'de olculdu: `[ -f ]` VAR
# derken `diff` 'No such file' diyordu ve bu 'STDOUT farkli' diye
# YANLIS ATFEDILIYORDU. build/ zaten .gitignore'da.
source test/calisma_dizini.sh
TMP=$(calisma_ac build/chkgenis) || exit 1
calisma_izle "$TMP"

if [ ! -x "$CODEGEN" ]; then
# [D-486] EKSIK IKILI = HATA, ATLAMA DEGIL. Bu kapinin make hedefi
# `$(BUILD)/codegen$(EXE)`e BAGIMLIDIR -> make uzerinden ikili GARANTI.
# Yani bu dal make yolunda OLU KOD; tek islevi bir YOL HATASINI SESSIZCE
# YUTMAKTI. Olculdu: Makefile `CODEGEN=build/codegen.exe` diye SABIT
# geciyordu -> Linux'ta ikilinin adi `build/codegen` -> SEKIZ parite
# kapisi birden atlandi ve `make` yine 0 dondu (tam takim YESIL gorundu).
# D-446'nin sinifi: var olan ama kosmayan kapi, olmayandan tehlikelidir.
    echo "🔴 HATA: codegen ikilisi YOK ($CODEGEN) — kapı KOŞMADI"
    exit 1
fi

# ---- BİLİNEN SAPMA ENVANTERİ (ölçüldü, tahmin edilmedi) — hedefi KÜÇÜLMEKTİR
# (E1) C'nin KENDİ sınırlamaları — self daha müsamahakâr. Taklit etmek düşük
#      değerli ve yanlış-pozitif riski taşır:
#        (21_modul_kullan D-923'te CIKARILDI: G45 — satir ici modul yapisinin alani artik cozuluyor)
#        (23_generic_constraint D-727'de CIKARILDI: C artik bound'lu generic
#         alicida metot cagrisini cozuyor, self-host ile birebir)
#        49_generic_method    C=T001×2  `uygula Cift` (tip paramsız) + literal
# (E2) PARSER sapması: `tip Ad = HedefTip;` KEMGU'da YOK. C parser'ı P001 ile
#      reddeder, self parse edip T002/T011 verir → farklı KATMAN, ayrı iş.
#        tip_alias
# (E3) `eşleş` desen bağlamında kaçırma (self daha müsamahakâr): C `değer(v)` /
#      `hata(m)` kolunda T002/T011 veriyor, self vermiyor.
#        test_metin · test_sonuc · heap_dizi_metin · test_json · test_dosya
#      ⚠ `test_json` (D-436): bu dosyalar MODÜLLE BİRLEŞTİRİLEREK derlenmek
#      üzere yazılmıştır (bkz. `calistir_stdlib_check`); TEK BAŞINA ölçülünce
#      doğal olarak T002 dolu olurlar. Gerçek fark yalnız 4 satırdır ve hepsi
#      `hata(m) =>` bağlamasındaki `m` içindir — E3'ün ta kendisi (C 57, self
#      53 tanı). Modülle BİRLEŞTİRİLMİŞ hâli `stdlib_check`te TEMİZ geçer.
#      ⚠ `test_dosya` (D-443): AYNI sınıf, YENİ giren. O dosyaya gerçek I/O
#      gidiş-dönüşü eklenince `eşleş oku_metin(...)` kolları oluştu; skrutini
#      (modülsüz derlemede) tanımsız olduğu için C desen bağlamalarını HİÇ
#      kurmuyor ve `v`/`e` kullanımları T002 alıyor, self bağlayıp susuyor
#      (C 46, self 36 tanı — fark yalnız bu 10 kaskad satırı). Kusur DEĞİL,
#      hata-kaskadı derinliği farkı; birleştirilmiş hâli `stdlib_check`te
#      TEMİZ geçer.
#      D-461: test_regex — AYNI E3 sinifi. Tek basina `derle` tanimsizdir; C,
#      `hata(m) =>` kolundaki `m` icin IKI T002 basar (skrutini cozulemeyince
#      desen baglamalarini HIC kurmuyor), self-host baglayip susuyor -> fark
#      tam 2 kaskad satiri (C 14 / self 12), ikisi de satir 15 sutun 47.
#      Birlestirilmis hali calistir_stdlib_check'te TEMIZ gecer (C ve self: 0).
#      D-456: test_semafor / test_bariyer — test_kilit ile BIREBIR ayni sekil.
#      Tek basina (modulsuz) semaforda/bekle tanimsizdir; C, gorev_baslat(|| ..)
#      ATAMASINA ayrica T001 basar (kapanisin donus tipi cozulemiyor), self-host
#      basmaz -> fark tam 2 kaskad satiri (semafor C 10 / self 8; bariyer C 13 /
#      self 11). Fark satirlarinin HANGI satirlar oldugu OLCULDU: ikisinde de
#      "degisken gN: sonuc<gorev<tam32>, metin> =". Birlestirilmis halleri
#      calistir_stdlib_check'te TEMIZ gecer (C ve self: exit 0).
#
#      D-695: PR #109 stdlib modul testleri — test_arama / test_eslem /
#      test_istatistik / test_kuyruk / test_obek / test_tablo / test_yigin. AYNI E3
#      sinifi, SATIR SATIR OLCULDU: fark yalniz C'nin FAZLA tanilari ve her biri bir
#      `deger(x)/hata(x)/tamam(x) =>` kolundaki baglamaya duser (modulsuz derlemede
#      skrutini tanimsiz → C baglamayi kurmaz); self-host'un C'de OLMAYAN tanisi 0.
#      (C/self: arama 32/23, eslem 36/33, istatistik 37/23, kuyruk 17/11, obek 25/18,
#      tablo 81/75, yigin 18/12.) Birlestirilmis halleri calistir_stdlib_check'te TEMIZ.
#
# ⚠⚠ MUAF DIZGISININ ICINE ACIKLAMA YAZMA (D-456'da isirdi). Bu bir cift
# tirnakli dizgidir: icine yazilan her CIPLAK KELIME bir muafiyet adi olur
# (aciklamama "bariyer" yazmistim -> stdlib/bariyer.kem sessizce muaf oldu) ve
# her BACKTICK komut ikamesi tetikler ("stdlib_check: command not found").
# Aciklamalar YALNIZ bu yorum blogunda; dizginin icinde SADECE dosya adlari.
#      D-455: test_kilit — AYNI sinif. Tek basina (modulsuz) kilitle/Kilit
#      tanimsizdir; C, gorev_baslat(|| kilitle(k, ..)) atamasina AYRICA T001
#      basar (kapanisin donus tipi cozulemiyor), self-host basmaz -> fark tam
#      2 kaskad satiri (C 10, self 8 tani). Birlestirilmis hali
#      calistir_stdlib_check'te TEMIZ gecer (C ve self: exit 0).
# [D-651] `tip_alias` MUAFIYETTEN CIKARILDI — harness'in kendi uyarisi uzerine:
# "MUAF ama artik ESLESIYOR". Sebep olculdu: dosya `tip Yas = tam32;` (desteklenmeyen
# tip takma adi) kullaniyor ve C iki `P001` basiyor; self-host `panik_senkron`
# (C parser.c:175 aynasi) + P001 eslemesi geldikten sonra BIREBIR ayni ciktiyi
# veriyor. Muafiyet artik bayat: D-419'un "muafiyet listesi bir KOR NOKTA
# ENVANTERIDIR" kurali geregi silindi.
MUAF="49_generic_method
test_metin test_sonuc heap_dizi_metin test_json test_dosya test_kilit
test_semafor test_bariyer test_regex
test_arama test_eslem test_istatistik test_kuyruk test_obek test_tablo test_yigin"
muaf_mi() {
    for m in $MUAF; do [ "$m" = "$1" ] && return 0; done
    return 1
}

pass=0; fail=0; muaf=0
for f in test/snapshots/*.kem test/ornekler/eski/*.kem test/stdlib/*.kem \
         test/asan_matris/*.kem test/crossfile/*.kem stdlib/*.kem; do
    [ -f "$f" ] || continue
    b=$(basename "$f" .kem)

    "$KEMGU" --checkdump "$f" > "$TMP/c.chk" 2>/dev/null
    "$CODEGEN" --checkdump "$f" > "$TMP/s.chk" 2>/dev/null

    if diff -q "$TMP/c.chk" "$TMP/s.chk" >/dev/null 2>&1; then
        # Muaf dosya ARTIK EŞLEŞİYORSA listeden çıkarılmalıdır.
        if muaf_mi "$b"; then
            echo "  ⚠ $b — MUAF ama artık EŞLEŞİYOR: muafiyet listesinden ÇIKAR."
        fi
        pass=$((pass+1))
    elif muaf_mi "$b"; then
        muaf=$((muaf+1))
    else
        echo "  🔴 $b — --check farkı (C --checkdump vs KEMGU --check):"
        diff "$TMP/c.chk" "$TMP/s.chk" 2>/dev/null | head -6 | sed 's/^/      /'
        fail=$((fail+1))
    fi
done
echo "=== geniş --check paritesi: $pass/$((pass+fail)) dosya ($muaf muaf) ==="
[ "$fail" -eq 0 ]
