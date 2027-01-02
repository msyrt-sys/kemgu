#!/usr/bin/env bash
# ============================================================================
# dizi_sinir_harness.sh — Dizi sınır-güvenliği KALICI invaryant testi (D-069).
# ----------------------------------------------------------------------------
# Her OOB (sınır-dışı) dizi erişimi PANIC vermeli (temiz durma): rc≠0 + stderr
# "PANIK" içerir. ASLA segfault (rc=139) ve ASLA sessiz-başarı (rc=0+yanlış).
# Geçerli erişim BOZULMAMALI (rc=doğru). Bkz. DECISIONS_LOG D-069.
#
# Kapsam (şimdilik): Kategori 1 (heap dizi_al/yaz OOB) + D-065 koruması.
# Kategori 2 (stack [N×T]) + 3 (güvensiz opt-out) eklendikçe vaka 5/6/8/9 açılır.
#
# Kullanım: bash test/dizi_sinir_harness.sh  (veya make calistir_dizi_sinir_test)
# ============================================================================
set -u
# [D-469] EXE uzantisi: Makefile `export EXE` ile gelir. Dogrudan cagrimda
# (make'siz) TANIMSIZ olurdu ve `set -u` altinda harness COKERDI -> ikilinin
# varligindan TESPIT et. Windows: .exe, Linux/macOS: bos.
: "${EXE=$(test -x build/kemgu.exe && echo .exe)}"
KEMGU=${KEMGU:-build/kemgu${EXE}}
RT=${RT:-build/kdl_runtime.o}
# [D-562] GECICI DIZIN DEPO-GORELI. `/tmp` KULLANILAMAZ: Windows'ta
# recipe kabugu (Git-for-Windows sh) ile MSYS2 araclari (diff, cmp)
# AYRI `/tmp` baglamalari cozer -> ayni dizgi iki farkli gercek dizine
# isaret eder ve dosya 'yok' gorunur. D-561'de olculdu: `[ -f ]` VAR
# derken `diff` 'No such file' diyordu ve bu 'STDOUT farkli' diye
# YANLIS ATFEDILIYORDU. build/ zaten .gitignore'da.
source test/calisma_dizini.sh
source test/panik182.sh
TMP=$(calisma_ac build/dizisinir) || exit 1
calisma_izle "$TMP"
pass=0; fail=0

# panic_bekle <ad> <kaynak>: OOB → PANIC (rc≠0, rc≠139, stderr PANIK) doğrula.
panic_bekle() {
    local ad="$1" src="$2"
    printf '%s\n' "$src" > "$TMP/$ad.kem"
    if ! "$KEMGU" --llvm "$TMP/$ad.kem" > "$TMP/$ad.ll" 2>/dev/null; then
        echo "  🔴 $ad: --llvm üretemedi"; fail=$((fail+1)); return; fi
    if ! clang -x ir "$TMP/$ad.ll" -x none "$RT" -o "$TMP/$ad.exe" 2>/dev/null; then
        echo "  🔴 $ad: link edilemedi"; fail=$((fail+1)); return; fi
    "${panik_komutu[@]}" "$TMP/$ad.exe" > "$TMP/$ad.out" 2>"$TMP/$ad.err"; local rc=$?
    if [ "$rc" -eq 139 ]; then echo "  🔴 $ad: SEGFAULT (rc=139) — güvensiz!"; fail=$((fail+1)); return; fi
    if [ "$rc" -eq 0 ]; then echo "  🔴 $ad: sessiz-başarı (rc=0) — OOB yakalanmadı!"; fail=$((fail+1)); return; fi
    if grep -q PANIK "$TMP/$ad.err"; then echo "  ✅ $ad: PANIC (rc=$rc)"; pass=$((pass+1));
    else echo "  🔴 $ad: rc=$rc ama stderr'de PANIK yok"; fail=$((fail+1)); fi
}
# deger_bekle <ad> <beklenen_rc> <kaynak>: geçerli erişim doğru sonuç + rc.
deger_bekle() {
    local ad="$1" brc="$2" src="$3"
    printf '%s\n' "$src" > "$TMP/$ad.kem"
    # D-337: --llvm ARTIK tip kontrolünü bağlar; çıkışı yutma (sessiz atlama
    # yerine gürültülü hata — eskiden başarısız üretim fark edilmiyordu).
    if ! "$KEMGU" --llvm "$TMP/$ad.kem" > "$TMP/$ad.ll" 2>/dev/null; then
        echo "  🔴 $ad: --llvm üretemedi (tip hatası?)"; fail=$((fail+1)); return; fi
    clang -x ir "$TMP/$ad.ll" -x none "$RT" -o "$TMP/$ad.exe" 2>/dev/null
    "$TMP/$ad.exe" > "$TMP/$ad.out" 2>"$TMP/$ad.err"; local rc=$?
    if [ "$rc" -eq "$brc" ]; then echo "  ✅ $ad: rc=$rc (doğru)"; pass=$((pass+1));
    else echo "  🔴 $ad: rc=$rc (beklenen $brc) — geçerli erişim bozuldu!"; fail=$((fail+1)); fi
}
# segfault_yok <ad> <dosya>: D-065 koruması — bozuk girdi ayrıştırma hatası verir (çıkış 1 ve P kodu); çökme, panik, asılma DEĞİL.
segfault_yok() {
    local ad="$1" dosya="$2"
    "$KEMGU" --check "$dosya" > "$TMP/$ad.out" 2>"$TMP/$ad.err"; local rc=$?
    if [ "$rc" -eq 1 ] && cat "$TMP/$ad.out" "$TMP/$ad.err" | grep -q 'hata\[P[0-9]'; then
        echo "  ✅ $ad: ayrıştırma hatası (rc=1)"; pass=$((pass+1));
    else echo "  🔴 $ad: rc=$rc (1 ve P tanısı bekleniyor; 139 = SEGFAULT)"; fail=$((fail+1)); fi
}

echo "=== Dizi sınır-güvenliği (D-069) ==="
panic_bekle vaka1_heap_oob_oku 'işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [1, 2, 3];
    ver dizi_al(d, 5);
}'
panic_bekle vaka2_heap_negatif 'işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [1, 2, 3];
    ver dizi_al(d, 0 - 1);
}'
panic_bekle vaka3_heap_oob_yaz 'işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [1, 2, 3];
    dizi_yaz(d, 5, 9);
    ver 0;
}'
panic_bekle vaka4_heap_ptr_oob 'işlev main() -> tam32 {
    değişken d: Dizi<metin> = ["a", "b", "c"];
    değişken s: metin = dizi_al(d, 5);
    ver 0;
}'
panic_bekle vaka5_stack_oob_oku 'işlev main() -> tam32 {
    değişken arr = [1, 2, 3];
    ver arr[5];
}'
panic_bekle vaka6_stack_negatif 'işlev main() -> tam32 {
    değişken arr = [1, 2, 3];
    ver arr[0 - 1];
}'
# D-069 Kat.2: stack [N×T] YAZMA OOB — okuma yolu (vaka5/6) korumalıydı ama yazma
# yolu kontrolsüzdü → `arr[5]=9` SESSİZ buffer-overflow (rc=0). Artık PANIC.
# (Düzeltme main'de D-069/a6d690d; PR #63'te `stack_uz` olarak özdeş — merge notu.)
panic_bekle vaka5w_stack_oob_yaz 'işlev main() -> tam32 {
    değişken arr = [1, 2, 3];
    arr[5] = 9;
    ver 0;
}'
panic_bekle vaka6w_stack_negatif_yaz 'işlev main() -> tam32 {
    değişken arr = [1, 2, 3];
    arr[0 - 1] = 9;
    ver 0;
}'
deger_bekle vaka7w_stack_yaz_gecerli 9 'işlev main() -> tam32 {
    değişken arr = [1, 2, 3];
    arr[1] = 9;
    ver arr[1];
}'
deger_bekle vaka7_heap_gecerli 60 'işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [10, 20, 30];
    ver dizi_al(d, 0) + dizi_al(d, 1) + dizi_al(d, 2);
}'
deger_bekle vaka7b_stack_gecerli 60 'işlev main() -> tam32 {
    değişken arr = [10, 20, 30];
    ver arr[0] + arr[1] + arr[2];
}'
# D-088: TÜRETİLMİŞ heap dizi tabanı `[]` (yapı-alanı / çağrı-dönüşü) — eskiden
# KdlDizi* descriptor'ını düz veri sanıp GEP yapıyordu (sessiz-yanlış / segfault).
deger_bekle vaka11_erisim_oku 42 'yapı Kap { xs: Dizi<tam32>; }
işlev main() -> tam32 {
    değişken k: Kap = Kap { xs: [10, 20, 12] };
    ver k.xs[0] + k.xs[1] + k.xs[2];
}'
deger_bekle vaka12_erisim_yaz 27 'yapı Kap { xs: Dizi<tam32>; }
işlev main() -> tam32 {
    değişken k: Kap = Kap { xs: [10, 20, 12] };
    k.xs[1] = 5;
    ver k.xs[0] + k.xs[1] + k.xs[2];
}'
deger_bekle vaka13_cagri_oku 42 'işlev yap() -> Dizi<tam32> { ver [10, 20, 12]; }
işlev main() -> tam32 {
    değişken xs: Dizi<tam32> = yap();
    ver xs[0] + xs[1] + xs[2];
}'
deger_bekle vaka14_direct_heap_yaz 99 'işlev main() -> tam32 {
    değişken xs: Dizi<tam32> = [1, 2, 3];
    xs[1] = 99;
    ver xs[1];
}'
# Türetilmiş heap dizi OOB de runtime sınır-kontrollü (kdl_dizi_al/yaz PANIC).
panic_bekle vaka15_erisim_oob 'yapı Kap { xs: Dizi<tam32>; }
işlev main() -> tam32 {
    değişken k: Kap = Kap { xs: [1, 2, 3] };
    ver k.xs[9];
}'
# D-089: &Dizi<T> referans param — girişte deref → normal heap dizi. dizi_al/
# dizi_boyut/[] tutarlı (eskiden çift-pointer çöp/PANIK; dizi_boyut(&Dizi) T001).
deger_bekle vaka16_ref_dizi_al 7 'işlev oku(xs: &Dizi<tam32>) -> tam32 { ver dizi_al(xs, 0); }
işlev main() -> tam32 {
    değişken a: Dizi<tam32> = [7, 8, 9];
    ver oku(&a);
}'
deger_bekle vaka17_ref_dizi_boyut 3 'işlev say(xs: &Dizi<tam32>) -> tam32 { ver dizi_boyut(xs); }
işlev main() -> tam32 {
    değişken a: Dizi<tam32> = [7, 8, 9];
    ver say(&a);
}'
deger_bekle vaka18_ref_indeks 8 'işlev oku(xs: &Dizi<tam32>) -> tam32 { ver xs[1]; }
işlev main() -> tam32 {
    değişken a: Dizi<tam32> = [7, 8, 9];
    ver oku(&a);
}'
# &Dizi mutasyonu çağırana yansır (paylaşılan descriptor).
deger_bekle vaka19_ref_mutasyon 99 'işlev yaz(xs: &değişken Dizi<tam32>) -> tam32 { dizi_yaz(xs, 0, 99); ver 0; }
işlev main() -> tam32 {
    değişken a: Dizi<tam32> = [7, 8, 9];
    değişken r: tam32 = yaz(&değişken a);
    ver dizi_al(a, 0);
}'
# D-090: by-value YAPI elemanlı dizi (Dizi<Yapı>). Eskiden skaler i32 getter +
# eleman_byte=4 (truncation/link-fail); artık kdl_dizi_*_yapi memcpy + sizeof.
deger_bekle vaka20_struct_indeks_oku 42 'yapı Nokta { x: tam32; y: tam32; }
işlev main() -> tam32 {
    değişken ps: Dizi<Nokta> = [Nokta { x: 40, y: 2 }];
    ver ps[0].x + ps[0].y;
}'
deger_bekle vaka21_struct_dizi_al 42 'yapı Nokta { x: tam32; y: tam32; }
işlev main() -> tam32 {
    değişken ps: Dizi<Nokta> = [Nokta { x: 40, y: 2 }];
    değişken p: Nokta = dizi_al(ps, 0);
    ver p.x + p.y;
}'
deger_bekle vaka22_struct_yaz 50 'yapı Nokta { x: tam32; y: tam32; }
işlev main() -> tam32 {
    değişken ps: Dizi<Nokta> = [Nokta { x: 1, y: 2 }];
    ps[0] = Nokta { x: 20, y: 30 };
    değişken p: Nokta = dizi_al(ps, 0);
    ver p.x + p.y;
}'
# Padding doğruluğu: {tam8, tam64} struct → sizeof const-expr LLVM layout'uyla birebir.
deger_bekle vaka23_struct_padding 42 'yapı M { a: tam8; b: tam64; }
işlev main() -> tam32 {
    değişken xs: Dizi<M> = [M { a: 2, b: 40 }];
    değişken m: M = dizi_al(xs, 0);
    ver (m.b olarak tam32) + (m.a olarak tam32);
}'
# D-337: eski hâli `m.b + m.a` idi (tam64 + tam8) — T001. Tanı DOĞRU: KEMGU'da
# örtük sayısal dönüşüm YOK (ASLA listesi). `--llvm` tip kontrolünü bağlayınca
# bu test kaynağı düzeltildi; `--tip-atla` ile ÖRTÜLMEDİ.
# Struct dizi OOB de runtime sınır-kontrollü.
panic_bekle vaka24_struct_oob 'yapı Nokta { x: tam32; y: tam32; }
işlev main() -> tam32 {
    değişken ps: Dizi<Nokta> = [Nokta { x: 1, y: 2 }];
    değişken p: Nokta = dizi_al(ps, 9);
    ver p.x;
}'
# D-091: İÇ-İÇE Dizi<Dizi<T>> — iç diziyi değişkene çıkarınca uzunluk metadata.
# Eskiden iç literal `[1,2]` stack [N×T] (KdlDizi* değil) → dış heap dizi stack
# ptr tutuyordu: `inner = m[0]; dizi_boyut(inner)` 1 (gerçek 2), `dizi_al` PANİK.
# Artık iç literal heap (DEGISKEN heap path beklenen_tip'i iç tipe ayarlıyor) +
# `m[i][j]` nested INDEKS heap-route (heap_dizi_eleman_ast). Bkz. D-088/D-090.
# Önce: m[i][j] KORUNUR (regresyon yapma) —
deger_bekle vaka25_icice_indeks 4 'işlev main() -> tam32 {
    değişken m: Dizi<Dizi<tam32>> = [[1, 2], [3, 4]];
    ver m[1][1];
}'
# Asıl düzeltme: iç diziyi değişkene çıkar → uzunluk DOĞRU (eskiden 1).
deger_bekle vaka26_icice_inner_boyut 2 'işlev main() -> tam32 {
    değişken m: Dizi<Dizi<tam32>> = [[1, 2], [3, 4]];
    değişken inner: Dizi<tam32> = m[0];
    ver dizi_boyut(inner);
}'
deger_bekle vaka27_icice_inner_al 2 'işlev main() -> tam32 {
    değişken m: Dizi<Dizi<tam32>> = [[1, 2], [3, 4]];
    değişken inner: Dizi<tam32> = m[0];
    ver dizi_al(inner, 1);
}'
# Nested YAZMA `m[i][j] = v` da heap-route (iç KdlDizi* descriptor'ı bozmadan).
deger_bekle vaka28_icice_yaz 99 'işlev main() -> tam32 {
    değişken m: Dizi<Dizi<tam32>> = [[1, 2], [3, 4]];
    m[0][1] = 99;
    ver m[0][1];
}'
# İç-içe heap dış-indeks OOB de runtime sınır-kontrollü (PANIC, segfault değil).
panic_bekle vaka29_icice_dis_oob 'işlev main() -> tam32 {
    değişken m: Dizi<Dizi<tam32>> = [[1, 2], [3, 4]];
    değişken inner: Dizi<tam32> = m[9];
    ver dizi_al(inner, 0);
}'
# D-092: Dizi<T> ATAMA dizi-literal heap-promote — `xs = [..]` / `k.xs = [..]`.
# Eskiden ATAMA stack [N×T] pointer'ını Dizi<T> (KdlDizi*) slot'una store
# ediyordu → sonraki dizi_ekle/dizi_boyut KdlDizi* beklerken stack-array görüp
# SEGFAULT (accept-but-crash: --check KABUL, üretilen kod çöküyordu). Artık init
# ile AYNI heap-promote (beklenen_tip → DUGUM_DIZI_OLUSTUR heap KdlDizi*).
# Bkz. DECISIONS_LOG D-092 (ve D-075 🔴 KEŞİF notu). Önce: SEGFAULT'tu (rc=139).
deger_bekle vaka30_atama_tanimlayici 2 'işlev main() -> tam32 {
    değişken xs: Dizi<tam32> = [];
    xs = [1];
    dizi_ekle(xs, 7);
    ver dizi_boyut(xs);
}'
deger_bekle vaka31_atama_erisim 2 'yapı K { xs: Dizi<tam32>; }
işlev main() -> tam32 {
    değişken k: K = K { xs: [] };
    k.xs = [1];
    dizi_ekle(k.xs, 7);
    ver dizi_boyut(k.xs);
}'
# ATAMA sonrası eleman değerleri de doğru (heap dizi [] indeksleme).
deger_bekle vaka32_atama_deger 42 'işlev main() -> tam32 {
    değişken xs: Dizi<tam32> = [];
    xs = [10, 20, 12];
    ver xs[0] + xs[1] + xs[2];
}'
# vaka8: güvensiz opt-out — stack indeks güvensiz blokta sınır-kontrolsüz (panic IR yok).
opt_out_kontrol() {
    local ad="vaka8_guvensiz_optout"
    printf '%s\n' 'işlev main() -> tam32 {
    değişken arr = [10, 20, 30];
    değişken r: tam32 = 0;
    güvensiz { r = arr[1]; }
    ver r;
}' > "$TMP/$ad.kem"
    # D-337: --llvm ARTIK tip kontrolünü bağlar; çıkışı yutma (sessiz atlama
    # yerine gürültülü hata — eskiden başarısız üretim fark edilmiyordu).
    if ! "$KEMGU" --llvm "$TMP/$ad.kem" > "$TMP/$ad.ll" 2>/dev/null; then
        echo "  🔴 $ad: --llvm üretemedi (tip hatası?)"; fail=$((fail+1)); return; fi
    local pc; pc=$(grep -c 'call void @kdl_panik' "$TMP/$ad.ll")
    clang -x ir "$TMP/$ad.ll" -x none "$RT" -o "$TMP/$ad.exe" 2>/dev/null
    "$TMP/$ad.exe" >/dev/null 2>&1; local rc=$?
    if [ "$pc" -eq 0 ] && [ "$rc" -eq 20 ]; then
        echo "  ✅ $ad: sınır-kontrol IR yok + rc=20 (opt-out + geçerli)"; pass=$((pass+1));
    else echo "  🔴 $ad: panik-IR=$pc rc=$rc (0 + 20 bekle)"; fail=$((fail+1)); fi
}
opt_out_kontrol
# vaka8b: güvensiz YAZMA opt-out — stack indeks-yazma güvensiz blokta sınır-kontrolsüz.
opt_out_yazma_kontrol() {
    local ad="vaka8b_guvensiz_yaz_optout"
    printf '%s\n' 'işlev main() -> tam32 {
    değişken arr = [10, 20, 30];
    güvensiz { arr[1] = 5; }
    ver 0;
}' > "$TMP/$ad.kem"
    # D-337: --llvm ARTIK tip kontrolünü bağlar; çıkışı yutma (sessiz atlama
    # yerine gürültülü hata — eskiden başarısız üretim fark edilmiyordu).
    if ! "$KEMGU" --llvm "$TMP/$ad.kem" > "$TMP/$ad.ll" 2>/dev/null; then
        echo "  🔴 $ad: --llvm üretemedi (tip hatası?)"; fail=$((fail+1)); return; fi
    local pc; pc=$(grep -c 'call void @kdl_panik' "$TMP/$ad.ll")
    clang -x ir "$TMP/$ad.ll" -x none "$RT" -o "$TMP/$ad.exe" 2>/dev/null
    "$TMP/$ad.exe" >/dev/null 2>&1; local rc=$?
    if [ "$pc" -eq 0 ] && [ "$rc" -eq 0 ]; then
        echo "  ✅ $ad: sınır-kontrol IR yok + rc=0 (yazma opt-out + geçerli)"; pass=$((pass+1));
    else echo "  🔴 $ad: panik-IR=$pc rc=$rc (0 + 0 bekle)"; fail=$((fail+1)); fi
}
opt_out_yazma_kontrol
# vaka9: stack-array DEĞİŞKENİ Dizi<T> param'a → checker G003 reddi (çökmeden ÖNCE).
g003_reddi() {
    local ad="vaka9_g003_reddi"
    printf '%s\n' 'işlev topla(xs: Dizi<tam32>, n: tam32) -> tam32 { ver dizi_al(xs, 0); }
işlev main() -> tam32 {
    değişken xs = [10, 20, 12];
    ver topla(xs, 3);
}' > "$TMP/$ad.kem"
    "$KEMGU" --checkdump "$TMP/$ad.kem" 2>/dev/null > "$TMP/$ad.out"
    if grep -q '^G003' "$TMP/$ad.out"; then
        echo "  ✅ $ad: G003 reddi (compile-time, çökme yok)"; pass=$((pass+1));
    else echo "  🔴 $ad: G003 bekleniyordu, çıktı: $(head -1 "$TMP/$ad.out")"; fail=$((fail+1)); fi
}
g003_reddi
segfault_yok vaka10_d065_koruma test/lex_korpus/m3_04_ayrac_hata.kem

# ---------------------------------------------------------------------------
# [D-579] KAPASITE TASMASI + TAHSIS BASARISIZLIGI — RUNTIME duzeyinde.
# KEMGU'dan ulasmak ~1 GB veri gerektirir; KdlDizi'yi DOGRUDAN kurup
# `kdl_dizi_ekle_tam` cagirmak ayni yolu ANINDA ve DETERMINISTIK ates ler.
# Korumasiz halde OLCULDU: SEGV (rc=139). Ayni invaryant: panik, asla segfault.
# ---------------------------------------------------------------------------
kapasite_tasmasi() {
    local ad="vaka11_kapasite_tasmasi"
    cat > "$TMP/$ad.c" <<'CEOF'
#include <stdio.h>
#include <stdint.h>
typedef struct { void *veri; int32_t boyut; int32_t kapasite; int32_t eleman_byte; } D;
extern void kdl_dizi_ekle_tam(void *rho, void *d, int32_t deger);
int main(void) {
    static int32_t kucuk[4];
    D d; d.veri = kucuk; d.boyut = 0x40000000; d.kapasite = 0x40000000;
    d.eleman_byte = 4;
    /* boyut == kapasite -> buyume kapasite*2 = 2^31 -> int32 TASMA -> negatif */
    kdl_dizi_ekle_tam(NULL, &d, 7);
    puts("ULASILMAMALI");
    return 0;
}
CEOF
    if ! clang "$TMP/$ad.c" runtime/kdl_runtime.c -I runtime -o "$TMP/$ad.exe" 2>/dev/null; then
        echo "  🔴 $ad: probe derlenemedi"; fail=$((fail+1)); return
    fi
    "${panik_komutu[@]}" "$TMP/$ad.exe" >"$TMP/$ad.out" 2>"$TMP/$ad.err"; local rc=$?
    if [ "$rc" -eq 139 ]; then
        echo "  🔴 $ad: SEGFAULT (rc=139) — koruma dustu"; fail=$((fail+1)); return
    fi
    if [ "$rc" -eq 0 ]; then
        echo "  🔴 $ad: sessiz basari (rc=0) — koruma dustu"; fail=$((fail+1)); return
    fi
    if grep -q "PANIK" "$TMP/$ad.err"; then
        echo "  ✅ $ad: temiz panik (rc=$rc)"; pass=$((pass+1))
    else
        echo "  🔴 $ad: rc=$rc ama stderr'de PANIK yok"; fail=$((fail+1))
    fi
}
kapasite_tasmasi

# POZITIF: NORMAL buyume bozulmamali (0->4->8->... daima ARTAR, panik YOK).
# ⚠ SART: yalniz negatif vaka olsaydi "her buyumede panikle" sabotaji
#   kapidan GECERDI (D-425).
normal_buyume() {
    local ad="vaka12_normal_buyume"
    printf '%s
' 'işlev main() -> tam32 {
    değişken d: Dizi<tam32> = dizi_olustur(0);
    değişken i: tam32 = 0;
    iken i < 1000 { dizi_ekle(d, 1); i = i + 1; }
    eğer dizi_boyut(d) != 1000 { ver 1; }
    ver 42;
}' > "$TMP/$ad.kem"
    if ! "$KEMGU" --llvm "$TMP/$ad.kem" > "$TMP/$ad.ll" 2>/dev/null; then
        echo "  🔴 $ad: IR uretilemedi"; fail=$((fail+1)); return
    fi
    clang -x ir "$TMP/$ad.ll" -x none "$RT" -o "$TMP/$ad.exe" 2>/dev/null
    "$TMP/$ad.exe" >/dev/null 2>&1; local rc=$?
    if [ "$rc" -eq 42 ]; then
        echo "  ✅ $ad: 1000 ekleme, panik yok (rc=42)"; pass=$((pass+1))
    else echo "  🔴 $ad: rc=$rc (42 bekle)"; fail=$((fail+1)); fi
}
normal_buyume

# [D-1033] 32 bite sığmayan indeks kırpılıp başka elemana düşmez
panic_bekle genis_oku 'işlev main() -> tam32 { değişken d: Dizi<tam32> = [5, 6]; değişken i: tam64 = 4294967296; ver d[i] - 5; }'
panic_bekle genis_oku_literal 'işlev main() -> tam32 { değişken d: Dizi<tam32> = [5, 6]; ver d[4294967296] - 5; }'
panic_bekle genis_yaz 'işlev main() -> tam32 { değişken d: Dizi<tam32> = [5, 6]; değişken i: tam64 = 4294967296; d[i] = 0; ver d[0]; }'
panic_bekle genis_yaz_literal 'işlev main() -> tam32 { değişken d: Dizi<tam32> = [5, 6]; d[4294967296] = 0; ver d[0]; }'
panic_bekle genis_dizi_al 'işlev main() -> tam32 { değişken d: Dizi<tam32> = [5, 6]; değişken i: tam64 = 4294967296; ver dizi_al(d, i) - 5; }'
panic_bekle genis_dizi_yaz 'işlev main() -> tam32 { değişken d: Dizi<tam32> = [5, 6]; değişken i: tam64 = 4294967296; dizi_yaz(d, i, 0); ver d[0]; }'
panic_bekle genis_alan_yaz 'yapı S { a: tam32; }
işlev main() -> tam32 { değişken d: Dizi<S> = [S { a: 5 }]; değişken i: tam64 = 4294967296; d[i].a = 0; ver d[0].a; }'
panic_bekle genis_alan_yaz_disi 'yapı S { a: tam32; }
işlev main() -> tam32 { değişken d: Dizi<S> = [S { a: 5 }]; d[3].a = 0; ver 0; }'
panic_bekle genis_eksi 'işlev main() -> tam32 { değişken d: Dizi<tam32> = [5, 6]; değişken i: tam64 = -1; ver d[i] - 5; }'
panic_bekle genis_dtam64 'yapı S { a: tam32; }
işlev main() -> tam32 { değişken d: Dizi<S> = [S { a: 5 }]; değişken i: dtam64 = 18446744073709551615; ver d[i].a - 5; }'
deger_bekle genis_gecerli 42 'işlev main() -> tam32 { değişken d: Dizi<tam32> = [5, 6]; değişken i: tam64 = 1; d[i] = 42; ver dizi_al(d, i); }'

# [D-1090] Sütun aşımı düz dizinin içinde kalıyor, komşu satırın elemanı dönüyor/eziliyordu.
MAT='kullan stdlib::matris::{ mat_al, mat_yaz };'
panic_bekle matris_sutun_oku "$MAT
işlev main() -> tam32 { değişken m: Dizi<tam32> = [1, 2, 3, 4]; ver mat_al(m, 2, 0, 2) - 3; }"
panic_bekle matris_sutun_yaz "$MAT
işlev main() -> tam32 { değişken m: Dizi<tam32> = [1, 2, 3, 4]; mat_yaz(m, 2, 0, 3, 9); ver 0; }"
panic_bekle matris_sutun_eksi "$MAT
işlev main() -> tam32 { değişken m: Dizi<tam32> = [1, 2, 3, 4]; ver mat_al(m, 2, 1, 0 - 1) - 2; }"
panic_bekle matris_satir_sarma "$MAT
işlev main() -> tam32 { değişken m: Dizi<tam32> = [1, 2, 3, 4]; ver mat_al(m, 65536, 65536, 0) - 1; }"
deger_bekle matris_gecerli 4 "$MAT
işlev main() -> tam32 { değişken m: Dizi<tam32> = [1, 2, 3, 4]; ver mat_al(m, 2, 1, 1); }"

# [G211] Konakta öğe erişimi satır içidir; denetim eniyileyiciden de geçer. Her öğe biçimi × oku/yaz × üst/alt sınır, -O0 ve
# -O2: ileti ve çıkış kodu çalışma zamanındakiyle aynı olmalı, erişimden sonraki satır koşmamalı; sınır içi erişim çalışmalı.
{
    echo 'yapı S { a: tam32; b: metin; }'
    secim=""; k=0
    while IFS='|' read -r tip deger; do
        printf 'işlev al%s(i: tam32) -> tam32 { değişken d: Dizi<%s> = [%s, %s, %s]; değişken x: %s = d[i]; ver dizi_boyut(d); }\n' "$k" "$tip" "$deger" "$deger" "$deger" "$tip"
        printf 'işlev yaz%s(i: tam32) -> tam32 { değişken d: Dizi<%s> = [%s, %s, %s]; dizi_yaz(d, i, %s); ver dizi_boyut(d); }\n' "$k" "$tip" "$deger" "$deger" "$deger" "$deger"
        for y in al yaz; do secim="$secim eğer arg_al(1) == \"$y$k\" { r = $y$k(i); }"; done
        k=$((k+1))
    done <<'T'
tam8|5
dtam16|9
tam32|7
tam64|8589934592
kesirli64|1.5
mantıksal|doğru
metin|"ab"
S|S { a: 1, b: "s" }
T
    printf 'işlev main() -> tam32 { değişken i: tam32 = 2; eğer arg_al(2) == "ust" { i = 3; } eğer arg_al(2) == "alt" { i = -1; }\n'
    printf 'değişken r: tam32 = 0;%s yazdir("sonra"); ver r; }\n' "$secim"
} > "$TMP/ici.kem"
n_ici=0; h_ici=$fail
"$KEMGU" --llvm "$TMP/ici.kem" > "$TMP/ici.ll" 2> "$TMP/ici.err" || { echo "  🔴 satır içi: üretilemedi"; cat "$TMP/ici.err"; fail=$((fail+1)); }
for o in O0 O2; do
    clang -w "-$o" -x ir "$TMP/ici.ll" -x none "$RT" -lm -lpthread -o "$TMP/ici_$o" || { echo "  🔴 satır içi -$o: bağlanamadı"; fail=$((fail+1)); continue; }
    for k in 0 1 2 3 4 5 6 7; do for y in al yaz; do for s in ic ust alt; do
        cikti=$("${panik_komutu[@]}" "$TMP/ici_$o" "$y$k" "$s" 2>&1); rc=$?
        cikti=${cikti//$'\r'/}
        case $s in
            ic)  [ "$rc" = 3 ] && [ "$cikti" = sonra ];;
            ust) [ "$rc" != 0 ] && [ "$rc" != 139 ] && [[ "$cikti" == *"dizi sınır ihlali (i=3, boyut=3)"* && "$cikti" != *sonra* ]];;
            alt) [ "$rc" != 0 ] && [ "$rc" != 139 ] && [[ "$cikti" == *"dizi sınır ihlali (i=-1, boyut=3)"* && "$cikti" != *sonra* ]];;
        esac || { echo "  🔴 satır içi -$o $y$k $s: rc=$rc $cikti"; fail=$((fail+1)); }
        n_ici=$((n_ici+1))
    done; done; done
done
[ "$n_ici" = 96 ] || { echo "  🔴 satır içi: $n_ici koşum, 96 beklenir"; fail=$((fail+1)); }
[ "$fail" = "$h_ici" ] && { echo "  ✅ satır içi erişim: $n_ici koşum (8 öğe biçimi, -O0/-O2)"; pass=$((pass+1)); }

# [D-1137] Aynı biçimler ÇIPLAK hedefte, çekirdeğin çalışma zamanıyla tek birim: satır içi yardımcılar orada da açıktır. Nesne
# yerlidir; yalnız panik işlevi (gerçekte dönmez) iletiyi yazıp çıkan C karşılığına bağlanır. Tek başına derlenen kaynak çağrı kalır.
case "$(uname -s)-$(uname -m)" in
    Linux-aarch64) cm=arm64; cu=aarch64-unknown-none;;
    Linux-x86_64)  cm=x86_64-none; cu=x86_64-unknown-none;;
    *) cm=;;
esac
if [ -z "$cm" ]; then echo "ATLANDI (ELF konağı değil): dizi_sinir çıplak satır içi"
else
    h_cip=$fail; n_cip=0
    cat > "$TMP/cip.c" <<'CEOF'
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
void kem_heap_kur(int64_t, int64_t);
void *kdl_bolge_olustur(void);
int32_t sec(void *, int32_t, int32_t);
void kdl_mimari_dizi_oob(int32_t i, int32_t n) { printf("dizi sinir ihlali (i=%d, boyut=%d)\n", i, n); exit(134); }
static _Alignas(4096) char h[1 << 20];
int main(int c, char **v) {
    if (c != 3) return 99;
    kem_heap_kur((intptr_t)h, (intptr_t)h + (int64_t)sizeof h);
    int32_t r = sec(kdl_bolge_olustur(), atoi(v[1]), atoi(v[2]));
    puts("sonra");
    return r;
}
CEOF
    {
        cat runtime/kem_heap.kem runtime/kem_dizi_genis.kem
        printf 'çıplak işlev kem_uart_bayt(c: tam32) { }\nçıplak işlev kdl_panik(m: metin) { iken doğru { } }\n'
        printf 'çıplak işlev kdl_mimari_dizi_oob(i: tam32, boyut: tam32) { iken doğru { } }\n'
        grep -av '^işlev main\|^değişken r: tam32 = 0;' "$TMP/ici.kem"
        printf 'yapı G { a: tam64; b: Dizi<tam32>; c: tam64; d: tam64; e: tam64; f: tam64; g: tam64; h: tam64; j: tam64; k: tam64; l: tam64; m: tam64; n: tam64; o: tam64; p: tam64; r: tam64; s: tam64; t: tam64; u: tam64; }\n'
        printf 'işlev genis(x: tam64) -> G { ver G { a: x, b: [], c: x, d: x, e: x, f: x, g: x, h: x, j: x, k: x, l: x, m: x, n: x, o: x, p: x, r: x, s: x, t: x, u: x + 1 }; }\n'
        printf 'işlev al8(i: tam32) -> tam32 { değişken d: Dizi<G> = [genis(1), genis(3), genis(5)]; değişken x: G = d[i]; eğer x.a != 5 veya x.u != 6 { ver 90; } ver dizi_boyut(d); }\n'
        printf 'işlev yaz8(i: tam32) -> tam32 { değişken d: Dizi<G> = [genis(1), genis(3), genis(5)]; dizi_yaz(d, i, d[0]); eğer d[2].u != 2 veya d[1].u != 4 { ver 91; } ver dizi_boyut(d); }\n'
        printf 'işlev sec(n: tam32, i: tam32) -> tam32 {\n'
        for k in 0 1 2 3 4 5 6 7 8; do printf 'eğer n == %d { ver al%d(i); } eğer n == %d { ver yaz%d(i); }\n' $((2*k)) $k $((2*k+1)) $k; done
        printf 'ver 98; }\n'
    } > "$TMP/cip.kem"
    "$KEMGU" --llvm --mimari $cm "$TMP/cip.kem" > "$TMP/cip.ham" 2> "$TMP/cip.err" || { echo "  🔴 çıplak: üretilemedi"; head -5 "$TMP/cip.err"; fail=$((fail+1)); }
    # Panik gövdesi birimde kalırsa LLVM onu gömer: bildirime çevir, C karşılığı bağlansın.
    awk -f test/strip_defined_declares.awk "$TMP/cip.ham" | awk '/^define void @kdl_mimari_dizi_oob\(/ {print "declare void @kdl_mimari_dizi_oob(i32, i32)"; atla=1; n++} !atla {print} /^}/ {atla=0} END {exit n != 1}' > "$TMP/cip.ll" ||
        { echo "  🔴 çıplak: panik işlevi ayrılamadı"; fail=$((fail+1)); }
    grep -q '^define internal .*@kdl\.al\.y' "$TMP/cip.ll" || { echo "  🔴 çıplak: satır içi yardımcı yok"; fail=$((fail+1)); }
    "$KEMGU" --llvm --mimari $cm "$TMP/vaka7_heap_gecerli.kem" > "$TMP/cip_tek.ll" 2>/dev/null
    { grep -q 'call i32 @kdl_dizi_al_tam(' "$TMP/cip_tek.ll" && ! grep -q '@kdl\.' "$TMP/cip_tek.ll"; } || { echo "  🔴 çıplak: çalışma zamanı olmayan birim çağrı biçiminde değil"; fail=$((fail+1)); }
    for o in O0 O2; do
        clang -w -target $cu -ffreestanding -fno-pic -ffunction-sections "-$o" -x ir "$TMP/cip.ll" -c -o "$TMP/cip_ham.o" &&
            llvm-objcopy --weaken "$TMP/cip_ham.o" "$TMP/cip_$o.o" &&
            clang -w -O1 -fno-pic -no-pie "$TMP/cip.c" "$TMP/cip_$o.o" -o "$TMP/cip_$o" || { echo "  🔴 çıplak -$o: bağlanamadı"; fail=$((fail+1)); continue; }
        for n in 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17; do for i in 2 3 -1; do
            cikti=$(timeout 10 "$TMP/cip_$o" $n $i 2>&1); rc=$?
            if [ $i = 2 ]; then [ "$rc" = 3 ] && [ "$cikti" = sonra ]; else [ "$rc" = 134 ] && [ "$cikti" = "dizi sinir ihlali (i=$i, boyut=3)" ]; fi ||
                { echo "  🔴 çıplak -$o biçim $n i=$i: rc=$rc $cikti"; fail=$((fail+1)); }
            n_cip=$((n_cip+1))
        done; done
    done
    [ "$n_cip" = 108 ] || { echo "  🔴 çıplak: $n_cip koşum, 108 beklenir"; fail=$((fail+1)); }
    [ "$fail" = "$h_cip" ] && { echo "  ✅ çıplak hedef satır içi erişim: $n_cip koşum (9 öğe biçimi, -O0/-O2)"; pass=$((pass+1)); }
fi

# [D-1272] Göze boyu döngüden önce sorulan döngü: hızlı kopyada sınır denetimi ve panik iletisi aynen durur.
sinir_ileti() { grep -qF "$2" "$TMP/$1.err" || { echo "  🔴 $1: ileti '$2' değil: $(cat "$TMP/$1.err")"; fail=$((fail+1)); }; }
for t in tam8 dtam16 tam32; do
panic_bekle "hizli_oku_$t" "işlev f(d: Dizi<$t>, n: tam32) -> tam64 { değişken s: tam64 = 0; değişken i: tam32 = 0; iken i < n { s = s + (d[i] olarak tam64); i = i + 1; } ver s; }
işlev main() -> tam32 { değişken d: Dizi<$t> = [1, 2, 3]; ver f(d, 4) olarak tam32; }"
sinir_ileti "hizli_oku_$t" "(i=3, boyut=3)"
panic_bekle "hizli_yaz_$t" "işlev f(d: Dizi<$t>, i0: tam32) -> tam32 { değişken i: tam32 = i0; iken i >= 0 - 1 { d[i] = d[0]; i = i - 1; } ver 0; }
işlev main() -> tam32 { değişken d: Dizi<$t> = [1, 2, 3]; ver f(d, 2); }"
sinir_ileti "hizli_yaz_$t" "(i=-1, boyut=3)"
done
panic_bekle hizli_bos "işlev f(d: Dizi<tam32>) -> tam32 { değişken s: tam32 = 0; değişken i: tam32 = 0; iken i < 1 { s = s + d[i]; i = i + 1; } ver s; }
işlev main() -> tam32 { değişken d: Dizi<tam32> = []; ver f(d); }"
panic_bekle hizli_icin "işlev f(d: Dizi<tam32>, e: Dizi<tam8>) -> tam32 { değişken s: tam32 = 0; için x: d { s = s + x + (e[x] olarak tam32); } ver s; }
işlev main() -> tam32 { ver f([0, 1, 2], [5, 6]); }"
sinir_ileti hizli_icin "(i=2, boyut=2)"
# Yapı: döngü bir kez hızlı, bir kez eski kopyayla üretilir (yoksa kazanç sessizce kaybolur). Vektörleşme aşağıda, `kdl.veri` kapısında.
cat > "$TMP/hizli.kem" <<'KEM'
işlev topla(d: Dizi<tam32>) -> tam64 { değişken s: tam64 = 0; değişken i: tam32 = 0; iken i < dizi_boyut(d) { s = s + (d[i % 2] olarak tam64); i = i + 1; } ver s; }
işlev main() -> tam32 { ver topla([40, 2]) olarak tam32; }
KEM
"$KEMGU" --llvm "$TMP/hizli.kem" > "$TMP/hizli.ll"
clang -O2 -Wno-override-module -S -emit-llvm -x ir "$TMP/hizli.ll" -o "$TMP/hizli_o.ll"
say() { grep -c -- "$1" "$2" || true; }
if [ "$(say 'call i1 @kdl.gen(' "$TMP/hizli.ll")/$(say 'call i32 @kdl.alk.i32(' "$TMP/hizli.ll")/$(say 'call i32 @kdl.al.i32(' "$TMP/hizli.ll")" = 1/1/1 ]; then
    echo "  ✅ hizli_kopya: kapı, iki kopya"; pass=$((pass+1))
else echo "  🔴 hizli_kopya: kapı/hızlı/eski eksik"; fail=$((fail+1)); fi

# [D-1581] Sınır denetimi döngü önünde. Aralık taşıyorsa eski kopya koşar: panik aynı turda, aynı iletiyle ve ondan önceki
# yazmalar yapılmış olarak. Yazmalar panik anında görülsün diye ilk kurulan dizi (`main`in `a`sı) SIGABRT'ta basılır.
cat > "$TMP/onu.c" <<'C'
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
typedef struct { int32_t *veri; int32_t boyut; } Dizi;
extern void *__real_kdl_dizi_olustur(void *, int32_t);
static Dizi *ilk;
static void dok(int s) {
    (void)s;
    if (ilk) for (int i = 0; i < ilk->boyut; i++) printf("%d ", (int)ilk->veri[i]);
    fflush(stdout);
    _Exit(9);
}
void *__wrap_kdl_dizi_olustur(void *b, int32_t e) {
    void *d = __real_kdl_dizi_olustur(b, e);
    if (!ilk) { ilk = d; signal(SIGABRT, dok); }
    return d;
}
C
# onu <ad> <panik indisi ya da -> <a'nın son hâli> <kapı var mı> <f'nin gövdesi>; a = [1, 2, 3, 4], b yapı dizisi (3 öğe)
onu() {
    local ad="onu_$1" ind="$2" bek="$3" kapi="$4" o rc iyi=1
    cat > "$TMP/$ad.kem" <<KEM
sabit C3: tam32 = 3;
yapı K { x: tam32; y: tam32; }
yapı S { n: tam32; d: Dizi<tam32>; }
işlev f(a: &değişken Dizi<tam32>, b: Dizi<K>, c: Dizi<tam32>, s: &değişken S, n: tam32) -> tam32 {
    değişken i: tam32 = 0; değişken t: tam32 = 0;
    $5
    ver t;
}
işlev main() -> tam32 {
    değişken a: Dizi<tam32> = [1, 2, 3, 4];
    değişken s: S = S { n: 2, d: a };
    değişken e: Dizi<tam32> = a;   // aynı dizinin ikinci adı (iki kez değiştirilebilir vermek T054)
    değişken t: tam32 = f(&değişken a, [K { x: 5, y: 6 }, K { x: 7, y: 8 }, K { x: 9, y: 10 }], e, &değişken s, 4);
    için x: a { yaz_tam(x); yaz_karakter(' '); }
    ver 0;
}
KEM
    "$KEMGU" --llvm "$TMP/$ad.kem" > "$TMP/$ad.ll" 2> "$TMP/$ad.err" || { echo "  🔴 $ad: üretilemedi: $(head -3 "$TMP/$ad.err")"; fail=$((fail+1)); return; }
    # clang verilen IR'ı doğrulamaz: baskınlığı bozuk değer sessizce çöp okur
    opt -passes=verify -disable-output "$TMP/$ad.ll" 2> "$TMP/$ad.err" || { echo "  🔴 $ad: IR geçersiz: $(head -2 "$TMP/$ad.err" | tr '\n' ' ')"; iyi=0; }
    # denetim öne alındı mı (1) alınmadı mı (0): `f`de göze adresi yardımcısız yalnız hızlı kopyada hesaplanır
    [ "$(sed -n '/^define .*@f(/,/^}/p' "$TMP/$ad.ll" | grep -q 'getelementptr .*, i64 ' && echo 1 || echo 0)" = "$kapi" ] || { echo "  🔴 $ad: kapı $kapi değil"; iyi=0; }
    for o in O0 O2; do
        clang -w "-$o" -Wl,--wrap=kdl_dizi_olustur "$TMP/onu.c" -x ir "$TMP/$ad.ll" -x none "$RT" -lm -pthread -o "$TMP/$ad.exe" || { echo "  🔴 $ad: bağlanamadı"; iyi=0; continue; }
        "${panik_komutu[@]}" "$TMP/$ad.exe" > "$TMP/$ad.out" 2> "$TMP/$ad.err"; rc=$?
        if [ "$ind" = - ]; then [ "$rc" = 0 ] || iyi=0
        else [ "$rc" = 9 ] && grep -qF "(i=$ind, boyut=" "$TMP/$ad.err" || iyi=0; fi
        [ "$(tr -d '\r' < "$TMP/$ad.out")" = "$bek " ] || iyi=0
        [ $iyi = 1 ] || { echo "  🔴 $ad -$o: rc=$rc çıktı '$(cat "$TMP/$ad.out")' ileti '$(cat "$TMP/$ad.err")'; beklenen i=$ind '$bek'"; break; }
    done
    if [ $iyi = 1 ]; then echo "  ✅ $ad"; pass=$((pass+1)); else fail=$((fail+1)); fi
}
onu tam          -           "11 12 13 14" 1 'iken i < n { a[i] = a[i] + 10; i = i + 1; }'
onu son_tur      4           "11 12 13 14" 1 'iken i <= n { a[i] = a[i] + 10; i = i + 1; }'
onu eksi_bas     -1          "1 2 3 4"     1 'i = 0 - 1; iken i < n { a[i] = 9; i = i + 1; }'
onu azalan       -           "4 3 2 1"     1 'i = n - 1; iken i >= 0 { a[i] = n - i; i = i - 1; }'
onu azalan_asan  -1          "9 9 9 9"     1 'i = n - 1; iken i >= 0 - 1 { a[i] = 9; i = i - 1; }'
onu azalan_bas   4           "1 2 3 4"     1 'i = n; iken i > 0 { a[i] = 9; i = i - 1; }'
onu adim_iki     -           "9 2 9 4"     1 'iken i < n { a[i] = 9; i = i + 2; }'
onu adim_ad      6           "9 2 3 9"     1 'değişken k = 3; iken i < 7 { a[i] = 9; i = i + k; }'
onu adim_sarar   -2147483648 "1 9 3 4"     1 'i = 1; değişken k = 2147483647; iken i < 3 { a[i] = 9; i = i + k; }'
onu adim_eksi    -1          "9 2 3 4"     1 'değişken k = 0 - 1; iken i < n { a[i] = 9; i = i + k; }'
onu eksilen      -           "3 2 1 0"     1 'iken i < n { a[n - i - 1] = i; i = i + 1; }'
onu eksilen_asan -1          "2 1 0 4"     1 'iken i <= n - 1 { a[n - i - 2] = i; i = i + 1; }'
# [D-1683] İlk `a[i]` koşulun kanıtladığı yerdir, kapıdan geçer; artıştan sonraki `a[i]` denetimli kalır ve aynı yerde panik verir.
onu sayac_govde  4           "9 2 3 4"     1 'iken i < n { a[i] = 9; i = i + 4; a[i] = 8; i = i + 1; }'
onu sayac_eger   4           "9 2 3 4"     0 'iken i < n { eğer i == 1 { i = i + 3; } a[i] = 9; i = i + 1; }'
onu sinir_govde  4           "9 9 9 9"     0 'değişken m = 1; iken i < m { a[i] = 9; m = m + 1; i = i + 1; }'
onu sinir_alan   4           "9 9 9 9"     0 'iken i < s.n { a[i] = 9; s.n = s.n + 1; i = i + 1; }'
onu taban_govde  6           "9 2 3 9"     0 'değişken m = 0; iken i < n { a[m + i] = 9; m = m + 2; i = i + 1; }'
onu taban_alan   4           "1 2 9 4"     0 'iken i < 2 { a[s.n + i] = 9; s.n = s.n + 1; i = i + 1; }'
onu ekle         -           "2 3 4 5 1 2 3 4" 1 'iken i < n { dizi_ekle(c, a[i]); a[i] = a[i] + 1; i = i + 1; }'
onu iki_ad       4           "3 4 5 6"     1 'iken i < 5 { a[i] = a[i] + 1; c[i] = c[i] + 1; s.d[i] = s.d[i]; i = i + 1; }'
onu taban_sarar  -2147483648 "1 2 3 4"     1 'değişken k = 65536; iken i < 2 { a[k * 32768 + i] = 9; i = i + 1; }'
onu taban_sifir  -           "9 9 3 4"     1 'değişken k = 65536; iken i < 2 { a[k * k + i] = 9; i = i + 1; }'
onu matris       4           "9 9 9 9"     1 'değişken q = 0; iken q < 3 { i = 0; iken i < 2 { a[q * 2 + i] = 9; i = i + 1; } q = q + 1; }'
# [D-1630] Gizli öğeli dizi: kapı açık değerleri sorar; panik turu ve iletisi değişmez.
onu gizli        -           "9 9 9 9"     1 'değişken z: Dizi<sabitsüre<tam32>> = []; için x: c { dizi_ekle(z, sabitsüre_olustur(x)); } iken i < n { z[i] = z[i] + 1; a[i] = 9; i = i + 1; }'
onu gizli_asan   4           "9 9 9 9"     1 'değişken z: Dizi<sabitsüre<tam32>> = []; için x: c { dizi_ekle(z, sabitsüre_olustur(x)); } iken i <= n { z[i] = z[i] + 1; a[i] = 9; i = i + 1; }'
onu gizli_sarma  4           "9 9 9 9"     0 'değişken z: Dizi<sabitsüre<tam32>> = []; için x: c { dizi_ekle(z, sabitsüre_olustur(x)); } iken i <= n { z[i] = sabitsüre_olustur(i); a[i] = 9; i = i + 1; }'
# [D-1632] Sayacın literal katı: aralık katla birlikte sorulur, 32 bitte saran kat eski yola gider.
onu kat          -           "9 8 9 8"     1 'iken i < 2 { a[2 * i] = 9; a[i * 2 + 1] = 8; i = i + 1; }'
onu kat_asan     4           "9 2 9 4"     1 'iken i < 3 { a[2 * i] = 9; i = i + 1; }'
onu kat_eksilen  -1          "1 9 3 9"     1 'iken i < 3 { a[3 - 2 * i] = 9; i = i + 1; }'
onu kat_dagilan  -           "1 9 3 9"     1 'değişken k = 1; iken i < 2 { a[2 * (i + k) - k] = 9; i = i + 1; }'
onu kat_dag_asan 5           "1 2 3 9"     1 'değişken k = 1; iken i < 2 { a[2 * (i + k) + k] = 9; i = i + 1; }'
onu kat_sarar    -           "9 2 3 4"     1 'i = 1048576; iken i < 1048577 { a[4096 * i] = 9; i = i + 1; }'
onu kat_buyuk    -           "9 2 3 4"     0 'iken i < 1 { a[4097 * i] = 9; i = i + 1; }'
onu kat_azalan   -2          "9 2 9 4"     1 'i = 1; iken i >= 0 - 1 { a[i * 2] = 9; i = i - 1; }'
onu ver_erken    -           "9 9 3 4"     1 'iken i < 9 { eğer i == 2 { ver 1; } a[i] = 9; i = i + 1; }'
onu sifir_tur    -           "1 2 3 4"     1 'i = 9; iken i < n { a[i] = 9; i = i + 1; }'
onu kosullu      -           "1 1 2 3"     1 'i = n - 1; iken i >= 0 { t = t + a[i]; eğer i > 0 { a[i] = a[i - 1]; } i = i - 1; }'
onu kisa_devre   -           "1 2 3 4"     1 'iken i < 9 { t = t + b[0].x; eğer i < 4 ve a[i] > 0 { t = t + 1; } i = i + 1; }'
onu yapi         3           "5 7 9 4"     1 'iken i < n { b[i].y = b[i].x; a[i] = b[i].y; i = i + 1; }'
onu yapi_alan    3           "5 7 9 4"     1 'iken i < n { b[i].x = b[i].x + 0; dizi_yaz(a, i, b[i].x); i = i + 1; }'
onu bos_dizi     0           "1 2 3 4"     1 'değişken z: Dizi<tam32> = []; iken i < 1 { t = t + z[i]; i = i + 1; }'
onu sabit_sinir  -           "9 9 9 4"     1 'iken i < C3 { a[i] = 9; i = i + 1; }'
onu isaretsiz    -           "9 9 9 9"     1 'değişken u: dtam32 = 0; iken u < 4 { a[u] = 9; u = u + 1; }'
onu yapi_goze    -           "5 7 3 4"     1 'değişken z: Dizi<K> = []; güvensiz { değişken w: *tam32 = z olarak *tam32; w[4] = 12; } dizi_ekle(z, b[0]); dizi_ekle(z, b[1]); iken i < 2 { a[i] = z[i].x; i = i + 1; }'
# [D-1601] Başlık kapısı: aralık sorulamasa da veri göstergesi ve boy döngü önünde bir kez okunur; denetim her erişimde kalır.
bas() { onu "$@"; sed -n '/^define .*@f(/,/^}/p' "$TMP/onu_$1.ll" | grep -q '@kdl.\(al\|yaz\|yer\)k' || { echo "  🔴 onu_$1: başlık kapısı kurulmadı"; fail=$((fail+1)); }; }
bas bas_ic_ice   4           "2 3 4 5"     0 'iken i <= n { değişken j = i; iken j > 0 ve a[j - 1] > a[j] { j = j - 1; } a[i] = a[i] + 1; i = i + 1; }'
bas bas_kosul    4           "9 9 9 9"     0 'iken a[i] > 0 { a[i] = 9; i = i + 1; }'
bas bas_kosul_ve -           "0 0 0 0"     1 'iken i < n ve a[i] > 0 { a[i] = 0; i = i + 1; }'
bas bas_ver      -1          "1 2 3 4"     0 'i = n; iken doğru { i = i - 1; eğer a[i] == 9 { ver i; } }'
bas bas_alan     3           "1 2 3 4"     0 'iken b[i].y > 0 { b[i].x = 1; i = i + b[i].x; }'
# Gövdesinde dizi okuması olmayan `için`: öğe kapılı yoldan okunur, yardımcının adı ile bağımsız değişkenleri uyuşmalıdır.
onu icin_yalin   -           "7 2 3 4"     0 'için x: s.d { t = t + x; } a[0] = t - 3;'
# [D-1604] Toplu ekleme: yer yetiyorsa denetim bir kez; yetmezse ya da eklenen dizi başka adla geçiyorsa eski yol.
ekl() { onu "$@"; sed -n '/^define .*@f(/,/^}/p' "$TMP/onu_$1.ll" | grep -q '@kdl.eklk' || { echo "  🔴 onu_$1: toplu ekleme kurulmadı"; fail=$((fail+1)); }; }
for yer in 0 3 4 5 9; do
ekl ekle_yer$yer -           "5 6 7 8"     1 "değişken z: Dizi<tam32> = dizi_olustur($yer); iken i < n { dizi_ekle(z, a[i]); i = i + 1; } i = 0; iken i < n { a[i] = z[i] + dizi_boyut(z); i = i + 1; }"
done
ekl ekle_panik   4           "9 9 9 9"     1 'değişken z: Dizi<tam32> = dizi_olustur(9); iken i < 5 { dizi_ekle(z, a[i]); a[i] = 9; i = i + 1; }'
ekl ekle_kosullu -           "2 4 3 4"     1 'değişken z: Dizi<tam32> = dizi_olustur(4); iken i < n { eğer a[i] % 2 == 0 { dizi_ekle(z, a[i]); } i = i + 1; } için x: z { a[t] = x; t = t + 1; }'
ekl ekle_iki     -           "8 1 1 4"     1 'değişken z: Dizi<tam32> = dizi_olustur(7); iken i < n { dizi_ekle(z, a[i]); dizi_ekle(z, 1); i = i + 1; } a[0] = dizi_boyut(z); a[1] = z[1]; a[2] = z[7];'
ekl ekle_adim    -           "8 3 3 4"     1 'değişken z: Dizi<tam32> = dizi_olustur(8); değişken q = 7; iken q >= 1 { dizi_ekle(z, q); dizi_ekle(z, a[0]); q = q - 2; } a[0] = dizi_boyut(z); a[1] = z[4];'
ekl ekle_kez     -           "8000 1 3999 4" 1 'değişken z: Dizi<tam32> = dizi_olustur(4000); değişken q = 0; iken q < 4000 { dizi_ekle(z, q); dizi_ekle(z, q); q = q + 1; } a[0] = dizi_boyut(z); a[1] = 0; eğer dizi_kapasite(z) >= 8000 { a[1] = 1; } a[2] = z[7999]; i = 0; iken i < n { a[i] = a[i]; i = i + 1; }'
ekl ekle_icin    -           "4 1 2 3"     0 'değişken z: Dizi<tam32> = dizi_olustur(9); için x: a { dizi_ekle(z, x); } a[0] = dizi_boyut(z); a[1] = z[0]; a[2] = z[1]; a[3] = z[2];'
ekl ekle_ayni    -           "1 2 3 4 9 8 9 8" 0 'dizi_kapasite_ayarla(a, 64); iken i < 2 { dizi_ekle(a, 9); dizi_ekle(c, 8); i = i + 1; }'
ekl ekle_kendi   -           "1 2 3 4 1 2 3 4" 0 'dizi_kapasite_ayarla(a, 64); için x: a { dizi_ekle(c, x); }'
ekl ekle_boy     -           "1 2 3 4 4 5 6 7" 0 'dizi_kapasite_ayarla(a, 64); iken i < n { dizi_ekle(c, dizi_boyut(a)); i = i + 1; }'
onu ekle_boy_kendi -         "0 1 2 3"     1 'değişken z: Dizi<tam32> = dizi_olustur(9); iken i < n { dizi_ekle(z, dizi_boyut(z)); i = i + 1; } i = 0; iken i < n { a[i] = z[i]; i = i + 1; }'
onu ekle_ver     -           "1 2 3 4 7 7" 0 'dizi_kapasite_ayarla(a, 64); iken i < n { dizi_ekle(c, 7); eğer i == 1 { ver 1; } i = i + 1; }'
# 64 bitlik sayaç: tur sayısı 64 bitte taşsa da yer sorusu yanılmaz.
ekl ekle_uzun    -           "3999 2 3 4"  0 'değişken z: Dizi<tam32> = dizi_olustur(4); değişken k: tam64 = 0 - 9; değişken m: tam64 = 9223372036854775807; iken k < m ve t < 4000 { dizi_ekle(z, t); t = t + 1; k = k + 1; } a[0] = z[3999]; eğer dizi_kapasite(z) < 4000 { a[1] = 0; }'
ekl ekle_uzun_alt -          "3999 2 3 4"  0 'değişken z: Dizi<tam32> = dizi_olustur(4); değişken k: tam64 = 0 - 9223372036854775807; iken k < 9 ve t < 4000 { dizi_ekle(z, t); t = t + 1; k = k + 1; } a[0] = z[3999]; eğer dizi_kapasite(z) < 4000 { a[1] = 0; }'
onu uzun         4           "9 9 9 9"     1 'değişken k: tam64 = 0; iken k < 5 { a[k olarak tam32] = 9; k = k + 1; }'
onu uzun_buyuk   -           "9 9 3 4"     1 'değişken k: tam64 = 4294967296; değişken m = k + 2; iken k < m { a[k olarak tam32] = 9; k = k + 1; }'
# [D-1605] Alan sınırı kapıda okunur; dış döngünün eski kopyasında okunan değer geçerli değildir.
onu sinir_ic     -           "3 4 3 4"     1 'değişken q = 0; iken q < 2 { i = 0; iken i < s.n { a[i] = a[i] + 1; i = i + 1; } q = q + 1; }'
# [D-1736] Üstten sınırlı indis: `p`nin atamaları eksiye inemez, K <= boy kapıda sorulur; ilk atamadan sonraki okuma denetimli kalır.
onu sin_agac     -           "1 9 9 4"     1 'i = 1; iken i < 4 { a[i] = 9; i = 2 * i; }'
onu sin_kollar   -           "1 7 3 7"     1 'i = 1; iken i < 4 { eğer a[i] > 2 { a[i] = 7; i = 2 * i; } değilse { a[i] = 7; i = 2 * i + 1; } }'
onu sin_asan     4           "1 9 9 4"     1 'i = 1; iken i < 8 { a[i] = 9; i = 2 * i; }'
onu sin_ilk_eksi -1          "1 2 3 4"     1 'i = 0 - 1; iken i < 4 { a[i] = 9; i = 2 * i + 3; }'
onu sin_kosul    -           "1 9 9 4"     1 'i = 1; iken i < 4 ve a[i] > 0 { a[i] = 9; i = i * 2; }'
onu sin_degisken -           "1 9 9 4"     1 'değişken m = n; i = 1; iken i < m { a[i] = 9; i = i * 2; }'
onu sin_deg_asan 4           "1 9 9 4"     1 'değişken m = n + 1; i = 1; iken i < m { a[i] = 9; i = i * 2; }'
onu sin_buyuk    4           "1 9 9 4"     1 'değişken m = 2000000; i = 1; iken i < m { a[i] = 9; i = i * 2; }'
onu sin_lit_buyuk 4          "1 9 9 4"     0 'i = 1; iken i < 2000000 { a[i] = 9; i = i * 2; }'
onu sin_sarar    -2147483648 "1 2 9 4"     0 'i = 2; iken i < 4 { a[i] = 9; i = i * 1073741824; }'
onu sin_sarar_top -2147483648 "1 9 3 4"    0 'i = 1; iken i < 4 { a[i] = 9; i = i * 1 + 2147483647; }'
onu sin_ust_sarar -2146435072 "1 2 3 4"    1 'değişken m = 2000000; değişken z: Dizi<tam32> = dizi_olustur(m); iken i < m { dizi_ekle(z, 0); i = i + 1; } i = 1572864; iken i < m { z[i] = 9; i = i * 1366; }'
onu sin_eksilen  -1          "1 2 9 4"     0 'i = 2; iken i < 4 { a[i] = 9; i = i * 2 - 5; }'
onu sin_okunan   -1          "-1 2 3 4"    0 'a[0] = 0 - 1; iken i < 4 { i = a[i]; }'
onu sin_sonra    5           "1 2 3 4"     0 'i = 1; iken i < 4 { i = i * 5; a[i] = 9; }'
onu sin_kol_sonra 5          "1 9 3 4"     1 'i = 1; iken i < 4 { a[i] = 9; eğer t == 0 { i = i * 5; } a[i] = 8; }'
onu sin_iki_ata  -           "1 9 3 4"     0 'i = 1; iken i < 4 { a[i] = 9; i = i * 3; i = i + 1; }'
onu sin_ic_dongu -           "1 9 3 4"     0 'i = 1; iken i < 4 { a[i] = 9; değişken q = 0; iken q < 2 { i = i * 2; q = q + 1; } }'
onu sin_sinir_deg 4          "1 9 9 4"     0 'değişken m = 4; i = 1; iken i < m { a[i] = 9; i = i * 2; m = m + 1; }'
onu sin_esit     4           "1 9 9 4"     0 'i = 1; iken i <= 4 { a[i] = 9; i = i * 2; }'
# Yardımcı çağrısı ile tanımı aynı sayıda bağımsız değişken taşır (opak göstergede LLVM uyuşmazlığı söylemez).
if python3 - "$TMP"/onu_*.ll <<'PY'
import re, sys
bozuk = 0
for yol in sys.argv[1:]:
    s = open(yol, encoding="utf-8").read()
    say = lambda a: a.count(",") + 1 if a.strip() else 0
    tanim = {m[1]: say(m[2]) for m in re.finditer(r"^define [^@\n]*@(kdl\.[\w.]+)\(([^)]*)\)", s, re.M)}
    cagri = [(m[1], say(m[2])) for m in re.finditer(r"call [^@\n]*@(kdl\.[\w.]+)\(([^)]*)\)", s) if m[1] != "kdl.gen"]
    bozuk += not cagri or any(tanim.get(ad) != n for ad, n in cagri)
sys.exit(bozuk > 0 or len(sys.argv) < 40)
PY
then echo "  ✅ onu_arite: yardımcı çağrıları tanımlarına uyuyor"; pass=$((pass+1)); else echo "  🔴 onu_arite: çağrı/tanım uyuşmuyor"; fail=$((fail+1)); fi
# Kazanç: iki boyutlu indis ve yapı dizisi vektörleşir; hızlı kopyada yardımcı çağrısı yoktur.
cat > "$TMP/onu_v.kem" <<'KEM'
yapı N { x: kesirli64; y: kesirli64; }
dışa işlev satir(c: Dizi<kesirli64>, b: Dizi<kesirli64>, i: tam32, k: tam32, n: tam32, x: kesirli64) -> tam32 { değişken j: tam32 = 0; iken j < n { c[i*n+j] = c[i*n+j] + x * b[k*n+j]; j = j + 1; } ver 0; }
dışa işlev nokta(a: Dizi<N>) -> tam32 { değişken i: tam32 = 0; iken i < dizi_boyut(a) { a[i].x = a[i].x + a[i].y; i = i + 1; } ver 0; }
işlev main() -> tam32 { satir([1.0], [2.0], 0, 0, 1, 3.0); ver nokta([N { x: 1.0, y: 2.0 }]); }
KEM
"$KEMGU" --llvm "$TMP/onu_v.kem" > "$TMP/onu_v.ll" && clang -O2 -mllvm -force-vector-width=2 -Wno-override-module -S -emit-llvm -x ir "$TMP/onu_v.ll" -o "$TMP/onu_vo.ll"
for i in satir nokta; do
    if sed -n "/define.*@$i(/,/^}/p" "$TMP/onu_vo.ll" | grep -q '^vector.body:'; then echo "  ✅ onu_vektor $i"; pass=$((pass+1)); else echo "  🔴 onu_vektor $i: vektörleşmedi"; fail=$((fail+1)); fi
done

# [D-1365] Panikten önceki çıktı kaybolmaz: stdout dosyaya giderken satır sonusuz yazı da görünür.
panic_bekle cikti_once 'işlev main() -> tam32 { yazdir_tam(41); yaz_tam(42); değişken d: Dizi<tam32> = [1]; değişken i = 5; ver d[i]; }'
if [ "$(tr '\r\n' ' ;' < "$TMP/cikti_once.out" | tr -d ' ')" = "41;42" ]; then echo "  ✅ cikti_once: panikten önceki çıktı duruyor"; pass=$((pass+1))
else echo "  🔴 cikti_once: panikten önceki çıktı kayıp: $(cat "$TMP/cikti_once.out")"; fail=$((fail+1)); fi

echo "=== dizi sınır-güvenliği: $pass/$((pass+fail)) ==="
[ "$fail" -eq 0 ]
