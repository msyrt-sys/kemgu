#!/usr/bin/env bash
# ============================================================================
# yapi_diff_harness.sh — HOST korpusunda YAPISAL IR paritesi (D-422).
# ----------------------------------------------------------------------------
# NEDEN AYRI BİR KAPI — ÖLÇÜLDÜ, VARSAYILMADI:
# Tek bir oturumda AYNI sınıftan ÜÇ sapma çıktı ve DAVRANIŞSAL kapıların HİÇBİRİ
# görmedi:
#   1. açık `-> boş` dönüşü  → C `define void @f`,  self `define i32 @f`
#   2. `sonuç<bos,X>` payload → C `{i8, i8, i8}`,    self `{i8, i32, i8}`
#   3. `mantıksal` dönüş      → C `define i1 @main`, self `define i32 @main`
# Üçü de GEÇERLİ IR üretir, program AYNI sonucu verir, exit ve stdout DEĞİŞMEZ —
# çünkü LLVM `define`/`call` uyuşmazlığını sessizce kabul eder (D-295) ve x86-64
# ABI'sinde değer register'da hayatta kalır. `codegen_diff` exit koduna,
# `codegen_genis` exit+stdout'a bakar; ikisi de bu sınıfa KÖRDÜR.
#
# `baremetal_diff` (D-418) tam da bunu ölçer AMA yalnız `runtime/` yüzeyinde.
# Bu kapı aynı ölçümü HOST korpusuna taşır: `define` kümesi = ad + DÖNÜŞ TİPİ.
#
# ⚠ DÖNÜŞ TİPİNİ KESME: `sed 's/(.*//'` imzayı atar ama `define void @f` ile
# `define i32 @f` ayrımını KORUR — kusurun ta kendisi oradadır.
#
# MUAFİYET LİSTESİ = BİLİNEN YAPISAL SAPMA ENVANTERİDİR, hedefi KÜÇÜLMEKTİR.
# Yeni bir dosya eklemek için GEREKÇE DECISIONS_LOG'a yazılmalıdır.
#
# Kullanım: bash test/yapi_diff_harness.sh (veya make calistir_yapi_diff)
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
TMP=$(calisma_ac build/yapidiff) || exit 1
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

# ---- BİLİNEN SAPMA ENVANTERİ (D-422'de ölçüldü; 26 dosya, 4 kök) ------------
# (K1) `mantıksal` dönüş → C `i1`, self `i32`. Self aritmetik bağlamda bilerek
#      i32 kullanır; `islev_donus_tip`te i1'e çevirmek gövdedeki `ret` ile
#      tutarsızlık riski taşır → AYRI adım.
# (K1) ✓ KAPANDI — D-526. `-> mantıksal` dönüşü artık self-host'ta da `i1`
#      (eşleme `islev_donus_tip`te; `ll_tip` DEĞİŞMEDİ — aritmetik bağlamda
#      `mantıksal` hâlâ i32 taşınır, D-430'da ölçülen çekirdek skaler yol
#      korundu). Liste KÜÇÜLMEK içindir; bu satır boşaldı.
MUAF_K1=""
# (K2) ✓ KAPANDI — D-426. `sonuç<bos,X>`/`seçimlik<bos>` payload yuvası artık
#      `i8` (C ile birebir). Liste KÜÇÜLMEK içindir; bu satır boşaldı.
#      ⚠ YAPI ALANI kapsam DIŞI: `yapı K { a: boş; }` için C `%K = type
#      { void, i32 }` yayar — GEÇERSİZ IR, C'nin KENDİ kusuru (`05_yapi`
#      sınıfı). Kusuru taklit etmedik.
MUAF_K2=""
# (K3) lifted lambda dönüşü → self DAİMA i64 (runtime KdlGorevBare ABI, D-300),
#      C gövdeden çıkarsar. Bilinçli tasarım farkı.
#      ⚠ [D-624] BU MUAFİYET BİR KUSURU MASKELİYORDU: BLOK-form görev lambda'sında
#      C "gövdeden çıkarsamıyor", i32'ye DÜŞÜYORDU → `görev<tam64>` sonucu SESSİZCE
#      kırpılıyordu (host -O2 + ARM64'te ölçüldü). i32↔i64 farkı "bilinçli K3" sayıldığı
#      için kapı onu hiç göremedi. Onarımla `cg_gorev_lambda_blok` EŞLEŞTİ ve listeden
#      çıkarıldı; kalan girdiler İFADE-form (C doğal tip, trunc birleştir'de — D-294).
#      [D-875] `cg_gorev_ver_ic_ice` AYNI sınıf: lambda_0 C `ptr` (üst düzey `ver` çıkarsanır), self `i64`.
MUAF_K3="cg_gorev_baslat cg_gorev_capture cg_gorev_desen_ic_tip
cg_gorev_i64_daralt cg_gorev_kanal cg_gorev_ver_ic_ice
cg_rho_sahip_confined cg_rho_sahip_kacis cg_kanal_omru"
# (K4) generic BASE gövdesi → self yayar, C atlar (D-401: self çıkarsaması
#      kısmî olduğu için base gövde gerekli; atlamayı denemek 11/18→8/18
#      regresyonu verdi, geri alındı).
#      [D-449] `cg_metin_esitlik_generic` AYNI sınıf, yeni giren. `metin ==`
#      fikstürünün GENERIC yolu bilerek ayrı dosyaya alındı: ana fikstür
#      (`cg_metin_esitlik`) böylece yapısal kapının TAM denetimi altında kalır
#      ve muafiyet yalnız generic dosyaya düşer. Davranışsal eşdeğerlik
#      (`codegen_diff`) İKİSİNDE de ölçülür — muaf olan yalnız `define` kümesi.
#      [D-454] `cg_birim_deger` AYNI sınıf. D-449'da fikstürü bölerek muafiyeti
#      dar tutabilmiştim (generic yol ayrı dosyaya alınmıştı); BURADA bölmek
#      çare DEĞİL — `bir()`/`sıfır()` zaten yalnız generic gövdede anlamlıdır,
#      yani her yol bir generic işlev gerektirir. Davranışsal eşdeğerlik
#      (`codegen_diff`) ölçülmeye devam ediyor; muaf olan yalnız `define` kümesi.
#      [D-711 turbofish] `cg_turbofish` AYNI sınıf: turbofish yalnız generic
#      işlevde anlamlıdır. Elle ölçüldü: `$`-li SPECIALIZATION kümesi C ↔ self
#      BİREBİR (`kare$i64`, `cift$i32$i64`, `m.kim$i64`, `sar$i64`, `esit$ptr`,
#      `kimlik$i32/$i64`); fark yalnız self'in taban gövdeleri.
MUAF_K4="cg_generic_mono cg_generic_sonuc_ptr cg_modul_alias cg_modul_capraz
cg_modul_generic cg_modul_transitif cgmodul_mat cgmodul_zincir
cg_metin_esitlik_generic cg_birim_deger cg_generic_dizi_cikarsama cg_generic_yapi_deger cg_ic_ice_generic_yapi cg_turbofish
cg_dizi_literal_cikarsama
cg_generic_bound_metot
cg_alan_metin_esitlik cg_metot_ozgen"   # [D-717] taban `ilk`/`ikinci`; specialization (`ilk$i64`) BİREBİR · [D-902] taban `esit_fn`; `esit_fn$ptr` + `Kutu.esit$ptr` BİREBİR · [D-904] taban `K.esle`/`K.topla`; özelleştirmeler BİREBİR

MUAF="$MUAF_K1 $MUAF_K2 $MUAF_K3 $MUAF_K4"
muaf_mi() { case " $(echo $MUAF) " in *" $1 "*) return 0;; esac; return 1; }
# [D-729] K4 "self taban govdeyi yayar, C atlar" demektir -> C'nin define kumesi
# self'inkinin ALT KUMESI olmali. Oncesinde K4 dosyalari HIC karsilastirilmiyordu
# ve ozellestirme ADI farki (`topla$_Kare` / `topla$Kare`) bu muafiyet altinda
# gorunmuyordu. Artik C'de olup self'te olmayan her define KIRMIZI.
k4_mi() { case " $(echo $MUAF_K4) " in *" $1 "*) return 0;; esac; return 1; }

pass=0; fail=0; atla=0; muaf=0
# [D-663] PER-DOSYA ZAMAN ASIMI + BELLEK TAVANI (G15). Bu kapi self-host
# ikilisini ($CODEGEN) KORPUS UZERINDE kosturur -> D-660'in asilma/OOM sinifina
# ACIK. `timeout` yetenegi OLCULUR (D-661), yoksa sinirsiz + uyari.
KAP_SN=${KAP_SN:-60}
KAP_KB=${KAP_KB:-4000000}
if command -v timeout >/dev/null 2>&1 && timeout 5 true >/dev/null 2>&1; then
    GTO="timeout $KAP_SN"
else
    GTO=""
    echo "  ⚠ 'timeout' YOK -> per-dosya zaman asimi UYGULANMIYOR (kapi yine olcer). Bkz. D-663."
fi
ir_uret() { o="$1"; shift; ( ulimit -v "$KAP_KB" 2>/dev/null; $GTO "$@" > "$o" 2>/dev/null ); }

for f in test/cg_korpus/*.kem; do
    [ -f "$f" ] || continue
    b=$(basename "$f" .kem)

    # Oracle IR üretemiyorsa karşılaştırma anlamsız → atla (başarısızlık DEĞİL).
    "$KEMGU" --llvm --tip-atla "$f" > "$TMP/c.ll" 2>/dev/null || { atla=$((atla+1)); continue; }
    grep -q "^define" "$TMP/c.ll" 2>/dev/null || { atla=$((atla+1)); continue; }

    # D-424: oracle'a `--tip-atla` geçiliyor; self-host `--llvm` de artık tip
    # hatasında durduğu için SİMETRİ şart (aksi hâlde kasıtlı tip-geçersiz
    # korpus dosyaları yalnız self tarafında reddedilir → sahte kırmızı).
    ir_uret "$TMP/s.ll" "$CODEGEN" --llvm --tip-atla "$f"; sir=$?
    if [ "$sir" -eq 124 ] || [ "$sir" -eq 137 ]; then
        echo "  🔴 $b — KEMGU IR URETIMI ASILDI/OLDURULDU (rc=$sir, sinir ${KAP_SN}s/${KAP_KB}KB)"
        fail=$((fail+1)); continue
    fi
    [ -s "$TMP/s.ll" ] || { echo "  🔴 $b — KEMGU codegen IR üretemedi"; fail=$((fail+1)); continue; }

    # [D-863] E4r: C çeşidi ADLANDIRIR (`define %X @f`), self satır içi yazar (`define {i8, i8, i32} @f`).
    # Düz `sed` karşılaştırması çeşit döndüren HER işlevi farklı sayıyordu → bu dosyalar korpusa
    # konamıyordu. ir_donus_karsilastir.py adlı tipi YALNIZ karşı taraf satır içi yazmışsa gövdesine
    # açar (baremetal_diff (1)/(6) ile aynı araç); iki taraf da adlıysa ad karşılaştırılır.
    python3 tests/qemu/ir_donus_karsilastir.py "$TMP/c.ll" "$TMP/s.ll" 2> "$TMP/kars.err" \
        || { echo "  🔴 $b — IR okunamadı:"; sed 's/^/      /' "$TMP/kars.err" | tail -2; fail=$((fail+1)); continue; }
    # comm aşağıda yerel `sort` sırası ister (Python sıralaması farklı).
    sort -o "$TMP/c.d" "$TMP/c.d"; sort -o "$TMP/s.d" "$TMP/s.d"

    # [D-927] C23-001: volatile bellek erişimi sayısı (MUAF DEĞİL — define kümesinden bağımsız).
    # Self eskiden güvenli `&T`'den `*v` okumasını da volatile basıyordu; davranış aynı kaldığı için
    # codegen_diff görmüyordu, define kümesi de görmüyordu.
    cvo=$(grep -cE "load volatile|store volatile" "$TMP/c.ll"); svo=$(grep -cE "load volatile|store volatile" "$TMP/s.ll")
    if [ "$cvo" != "$svo" ]; then
        echo "  🔴 $b — volatile erişim sayısı farklı (C=$cvo KEMGU=$svo)"
        fail=$((fail+1)); continue
    fi

    if diff -q "$TMP/c.d" "$TMP/s.d" >/dev/null 2>&1; then
        # Muaf listesindeki bir dosya ARTIK EŞLEŞİYORSA listeden çıkarılmalıdır.
        if muaf_mi "$b"; then
            echo "  ⚠ $b — MUAF ama artık EŞLEŞİYOR: muafiyet listesinden ÇIKAR."
        fi
        pass=$((pass+1))
    elif k4_mi "$b" && [ -n "$(comm -23 "$TMP/c.d" "$TMP/s.d")" ]; then
        echo "  🔴 $b — K4 muaf ama C'nin define'i self'te YOK (yalniz taban govde farki olmali):"
        comm -23 "$TMP/c.d" "$TMP/s.d" | head -4 | sed 's/^/      /'
        fail=$((fail+1))
    elif muaf_mi "$b"; then
        muaf=$((muaf+1))
    else
        echo "  🔴 $b — define kümesi farklı (ad + DÖNÜŞ TİPİ):"
        diff "$TMP/c.d" "$TMP/s.d" 2>/dev/null | head -4 | sed 's/^/      /'
        fail=$((fail+1))
    fi
done
echo "=== yapısal IR paritesi: $pass/$((pass+fail)) dosya ($muaf muaf, $atla atlandı) ==="
[ "$fail" -eq 0 ]
