#!/usr/bin/env bash
# ============================================================================
# asan_e2e_denetim.sh — KEMGU codegen bellek güvenliği denetimi (ASan + UBSan)
# ----------------------------------------------------------------------------
# ÜRETİLEN KODU AddressSanitizer + UndefinedBehaviorSanitizer ile derleyip
# çalıştırır. test_llvm E2E zinciri (kemgu --llvm | clang | run) üretilen
# programı SANITIZER'SIZ koşturur — codegen bellek hataları (heap-overflow,
# misaligned-access, garbage func-ptr) o yüzden gözden kaçıyordu. Bu betik
# D-030 (dizi_olustur element_byte heap-overflow) sınıfı hataları yakalar.
#
# Kullanım:  bash test/asan_e2e_denetim.sh
#   PATH'te clang (Clang64) + kemgu derlenmiş (build/kemgu.exe) olmalı.
#   build/kdl_runtime.o gerekmez — runtime kaynağı ASan ile birlikte derlenir.
#
# Beklenen sonuç: test/asan_e2e.tsv, her dosya bir satır. `N` çıkış kodu, `panik` çalışma zamanı paniği,
# `ret` --check reddi, `mainsiz` koşacak programı yok, `muaf` ALLOWLIST; satıriçi_asm ikizlerinde `mimari=değer`. Denetleyicinin yanlış reddi, panik, asılma
# ya da yanlış değer "atlandı" ya da "ASan temiz" sayılmasın diye tabloyla ayrışan her dosya kırmızıdır.
#
# Çıkış kodu: 0 = tüm çalışabilir örnekler ASan-temiz ve sonuç tablodaki gibi; 1 = en az bir ihlal.
# ============================================================================
set -u
# [D-471] ZAMAN ASIMI SART. Bu kapi GERCEK programlari calistiriyor ve
# zaman asimi YOKTU: bloklanan tek bir program kapiyi SONSUZA DEK asar.
# Bu sinifin UCUNCU ornegi (ag_kosum D-466, codegen_genis D-468, burasi).
# Bu oturumda tam takim IKI KEZ saatlerce asili kaldi (2.5 sa ve 1.5 sa).
# ASan altinda program yavastir -> sinir cömert (60 sn), ama SONSUZ DEGIL.
# Asilan kapi, sessiz kapi kadar kotudur: kimse onu kosturmaz.
# [D-469] EXE uzantisi: Makefile `export EXE` ile gelir. Dogrudan cagrimda
# (make'siz) TANIMSIZ olurdu ve `set -u` altinda harness COKERDI -> ikilinin
# varligindan TESPIT et. Windows: .exe, Linux/macOS: bos.
: "${EXE=$(test -x build/kemgu.exe && echo .exe)}"
KEMGU=${KEMGU:-./build/kemgu${EXE}}
RT="runtime/kdl_runtime.c runtime/kdl_runtime_mmio.c"
# [D-484] ASLR ENTROPISI — ASan ikilisi SESSIZCE COKER (exit 139, rapor YOK).
# OLCULDU (WSL, m04_ref_buyume): setarch'siz 15 kosumda 5 cokme, `setarch -R`
# ile 15/15 temiz. Cikti tamamen sessiz -- ASan HICBIR SEY basmiyor, yani
# "ihlal=0" oldugu halde kapi kirmizi olur ve kok gorunmez.
# D-478 bu duzeltmeyi Makefile'in KOSUM SATIRLARINA uygulamisti; kendi ASan
# ikilisini KURAN VE KOSTURAN harness'lar o kapsamin DISINDA kalmis.
# ⚠ `command -v setarch` YETMEZ: bazi cekirdeklerde setarch VAR ama -R
# BASARISIZ olur -> gercekten CALISTIGINI olc.
ASAN_RUN=""
if setarch -R true >/dev/null 2>&1; then ASAN_RUN="setarch -R"; fi
# [D-562] GECICI DIZIN DEPO-GORELI (bkz. digger harness'lar): /tmp Windows'ta
# recipe kabugu ile MSYS2 araclari arasinda AYRI baglamalara cozulur.
source test/calisma_dizini.sh
TMP=$(calisma_ac build/asan_denetim) || exit 1
calisma_izle "$TMP"

# Bilinen başarısızlıklar (kök-neden + takip). Bunlar ASan-temiz DEĞİL ama
# nedeni belgeli — denetimi kızartmasınlar diye dışlanır (bkz. DECISIONS_LOG D-031).
#   Sınıf A KAPANDI (D-070): LİTERAL-arg `f([..])` → heap (03_kontrol PASS); DEĞİŞKEN-arg
#     `değişken xs=[..]; f(xs)` artık --check'te G003 REDDİ (Mehmet kararı). 35/40 GEÇERSİZ
#     program (checker reddediyor); --llvm bypass ederse çöker = "checker'ı atladın" →
#     allowlist'te kalır (güvensiz-eşi).
#   Sınıf B (lambda/closure) KAPANDI (D-071): karma temsil (yakalamasız→bare fn-ptr,
#     yakalamalı→closure). 04_islev/10_lambda/25_closure_capture/42_lambda_hesap artık PASS.
#   [D-447] BARE-METAL MMIO — kusur DEĞİL, ortam sınırı. `kem_mmio_ham` ve
#     `kem_pointer` host'ta EŞLENMEMİŞ MMIO adresi (0x0a000000 — QEMU virt)
#     okur; ASan haklı olarak access-violation basar. D-395'te ölçülmüştü:
#     "C DE segfault ediyor, self-host BİREBİR aynı → parite doğru, kusur
#     değil". Bu iki dosya bare-metal keşif dosyasıdır ve host'ta ÇALIŞAMAZ;
#     doğru koşum yeri QEMU'dur: ham işaretçi + volatile MMIO artık
#     `calistir_kem_os_arm` (faz [3]) ve `calistir_baremetal_diff` (D-604
#     volatile/inttoptr paritesi) ile ölçülür; eski `calistir_kem_pointer_*` silindi.
#   [D-483] LEAKSANITIZER — LINUX'TA YENİ ÖLÇÜM, WINDOWS'TA HİÇ YOKTU.
#     Windows ASan runtime'ında LeakSanitizer BULUNMAZ; WSL'de ilk koşumda
#     7 sızıntı raporlandı. Yani bunlar HEP ORADAYDI, proje HİÇ GÖRMEMİŞTİ.
#     Yığın izi OKUNDU (tahmin değil): ikisi de `main` içinde DOĞRUDAN
#     `malloc`, `free` yok:
#       bolge_al_grow / _struct / _tam64  32-80 bayt  (`bölge_al` → D-405:
#         "GERÇEK TAHSİSTİR — malloc(n*sizeof(T))")
#       25_closure_capture / 29_linear_closure / 43_closure_param  4 bayt
#         (kapanış HEAP env kopyası — D-309)
#       kanal_mesaj  8 bayt  (kanal tamponu)
#
#     ⚠ BUNLAR KUSUR DEĞİL, BELGELENMİŞ TASARIM DURUMU: KEMGU bölge tabanlı
#     ve GC'siz. `kdl_sizan_al` runtime'da açıkça "sızan tahsis kısayolu"
#     diye adlandırılmış ve yorumu "deterministik toplu serbest = F4.4"
#     diyor — yani toplu serbest GELECEK BİR FAZ. D-309 ρ_yerel serbestini
#     YALNIZ hapsedilme kanıtı varken yapıyor; kanıtsız durumda sızdırmak
#     BİLİNÇLİ seçim.
#
#   [D-511] KALAN İKİ SIZINTININ KÖKÜ TEK TEK OKUNDU — biri KUSUR DEĞİL:
#     `gorev_temel`  65.580 bayt · `kdl_bolge_olustur` <- `kdl_gorev_basla_kapanis`
#       Bu, ρ_sahip'tir ve D-309'un hapsedilme kanıtı onu BİLEREK reddediyor.
#       IR'dan ÖLÇÜLDÜ: üç `görev_başlat`ın bayrakları `i32 0, 1, 1` — sıfır
#       olan, T'si `metin` (İŞARETÇİ) olan görev. P1 (dönüş skaler) kanıtı
#       tam da tasarlandığı gibi düşüyor: dönüş ρ_sahip'in içine işaret
#       ediyor OLABİLİR, serbest bırakmak UAF olurdu. Diğer iki görev
#       (skaler T) bayrağı 1 alıyor ve bölgeleri SERBEST EDİLİYOR.
#       → Bu satır bir BORÇ DEĞİL, DOĞRU BİR KARARIN maliyetidir. Kapatmak
#         "dönen işaretçi ρ_sahip'in içine mi bakıyor?" sorusunu ister —
#         hapsedilme kanıtından FARKLI ve daha zor bir analiz.
#     `kanal_mesaj`  8 + 168 + 16 bayt · `kdl_kanal_olustur`
#       ⚠ `kdl_kanal_serbest` runtime'da ZATEN VAR (kdl_runtime.c:1758) ama
#       HİÇBİR derleyici onu çağırmıyor (`grep -c` C ve self-host'ta 0) —
#       D-462'nin "kod var, hiçbir ölçüm ateşlemiyor" sınıfı.
#       ⚠⚠ NAİF ONARIM İŞE YARAMAZ: kanalı yaratan işlevin sonunda serbest
#       bırakmak yalnız HAPSEDİLMİŞ kanallar için güvenli; oysa kanalın VARLIK
#       SEBEBİ görevlere yakalanmaktır (D-505 onu taşımadan bilerek muaf
#       tuttu) ve yakalanan bağlama `ky_confined`'in LAMBDA dalından DENY
#       alır. Yani kural bu dosyayı ZATEN kapsamaz. Gerçek kapanış "kanalı
#       tutan tüm görevler birleştirildi mi?" bilgisini ister =
#       BİRLEŞTİRME-DUYARLI ÖMÜR → dil yüzeyi kararı (Mehmet).
#
#     ⚠ MUAFİYET SINIRI KABUL EDİLEBİLİRLİĞİ GENİŞLETMEZ (D-421): bu satır
#     "sızıntı yok" demiyor, "sızıntının kökü ÖLÇÜLDÜ ve F4.4'ün işi" diyor.
#     F4.4 yapıldığında bu dosyalar kendiliğinden ASan-temiz olacak ve
#     harness "MUAF ama artık GEÇİYOR" diye UYARACAK → muafiyet o gün silinir.
#     LeakSanitizer'ı KAPATMAK (ASAN_OPTIONS=detect_leaks=0) bilinçli olarak
#     REDDEDİLDİ: Linux'un kazandırdığı TEK yeni ölçüm yeteneğini çöpe atardı.
#     ⚠ BU LISTE `ALLOWLIST`E EKLENMEDİ VE BU BİLİNÇLİ: `ALLOWLIST` dosyayı
#     TAMAMEN atlar (`continue`), yani bellek-hatası denetimini de kapatırdı.
#     Oysa bu dosyalar Windows'ta ZATEN GEÇİYOR ve orada tam denetleniyorlar.
#     Ayrı ve DAR bir liste kullanılıyor: yalnız SIZINTI raporları süzülür,
#     use-after-free / overflow / UBSan denetimleri AÇIK KALIR.
ALLOWLIST="35_binary_search 40_dizi_islemler kem_mmio_ham kem_pointer"

# [D-483] Yalnız LeakSanitizer sızıntısı hoşgörülen dosyalar (yukarıdaki not).
#     ⚠ [D-494] `bolge_al_struct` BU LISTEDEN CIKARILDI: `bölge_al` artik
#     hapsedilme kaniti varken ρ_yerel'den tahsis ediyor ve islev sonunda
#     TOPLU serbest ediliyor -> o dosya GERCEKTEN sizintisiz (olculdu: 0).
#     Kalan 8 dosyanin sizintisi ya KACAN isaretci (kanit yok -> bilincli
#     malloc) ya kapanis env kopyasi ya kanal tamponudur.
#     ⚠ [D-495] TUM `bolge_al_*` DOSYALARI LISTEDEN CIKTI (4 -> 0). `bölge_al`
#     artik hapsedilme kaniti varken ρ_yerel'den tahsis ediyor; olculdu:
#     grow/tam64/tam8/struct hepsi cikis=42, sizinti=0, UAF=0.
#     KALAN 5 sizinti BASKA KOKENDEN: kapanis HEAP env kopyasi (3) + kanal
#     tamponu + gorev. Onlar `bölge_al` ekseninde DEGIL.
#     ⚠ [D-507] UC KAPANIS DOSYASI LISTEDEN CIKTI (5 -> 2). Kapanis env'i artik
#     hapsedilme kaniti varken ρ_yerel'den aliniyor; olculdu: 25_closure_capture,
#     29_linear_closure, 43_closure_param hepsi sizinti=0 UAF=0.
#     KALAN 2: kanal tamponu + gorev rho_sahip — BASKA KOKENDEN.
SIZINTI_MUAF="kanal_mesaj gorev_temel"

TABLO=test/asan_e2e.tsv
case "$(uname -m)" in aarch64|arm64) MIMARI=arm64;; *) MIMARI=x86_64;; esac
beklenen() { awk -F'\t' -v f="$1" -v m="$MIMARI=" '$1==f{n=split($2,a," "); for(i=1;i<=n;i++) if(n==1) print a[i]; else if(index(a[i],m)==1) print substr(a[i],length(m)+1)}' "$TABLO"; }
# uyar <dosya> <ölçülen>: tabloyla aynıysa 0. Ayrıysa (satır yoksa da) hata sayar.
uyar() {
    local b; b=$(beklenen "$1")
    [ "$b" = "$2" ] && return 0
    fail=$((fail+1)); echo "  🔴 $1: beklenen ${b:-TABLODA YOK}, ölçülen $2"; return 1
}
[ -x "$KEMGU" ] || { echo "🔴 $KEMGU yok"; exit 1; }

pass=0; fail=0; skip=0; allow=0; sizinti_muaf_sayi=0
while IFS=$'\t' read -r f _; do
    case "$f" in '#'*|'') ;; *) [ -f "$f" ] || { fail=$((fail+1)); echo "  🔴 $f: tabloda var, dosya yok"; };; esac
done < "$TABLO"
for f in test/ornekler/*.kem test/snapshots/*.kem; do
    base=$(basename "$f" .kem)
    case " $ALLOWLIST " in *" $base "*) uyar "$f" muaf && allow=$((allow+1)); continue;; esac
    grep -qE "i\xc5\x9flev main|işlev main" "$f" 2>/dev/null || { uyar "$f" mainsiz && skip=$((skip+1)); continue; }
    "$KEMGU" --check "$f" >/dev/null 2>&1; rc=$?
    if [ "$rc" -eq 1 ]; then uyar "$f" ret && skip=$((skip+1)); continue; fi
    [ "$rc" -eq 0 ] || { fail=$((fail+1)); echo "  🔴 $base: --check çıkışı $rc"; continue; }
    # --check geçen program üretimde ya da clang'da düşerse atlama değil hatadır.
    "$KEMGU" --llvm "$f" > "$TMP/a.ll" 2>/dev/null || { fail=$((fail+1)); echo "🔴 $base: --check geçti, --llvm düştü"; continue; }
    python3 tools/derleme/ir_isaretle.py address "$TMP/a.ll" || { echo "🔴 IR işaretlenemedi: $f"; exit 1; }
    if ! clang -fsanitize=address,undefined -x ir "$TMP/a.ll" -x none $RT \
              -o "$TMP/a.exe" 2>/dev/null; then
        fail=$((fail+1)); echo "🔴 $base: clang reddetti"; continue
    fi
    out=$($ASAN_RUN timeout 60 "$TMP/a.exe" 2>&1); rc=$?
    # [D-483] Sızıntı-muaf dosyalarda YALNIZ LeakSanitizer satırlarını süz.
    # Diğer her ASan/UBSan bulgusu (use-after-free, overflow, misalign)
    # AYNEN kırmızı yapar — muafiyet DAR tutuldu.
    # ⚠ `case " $LISTE " in *" $ad "*)` DESENI COK SATIRLI DIZGIDE TUTMAZ:
    # her satirin SON kelimesinden sonra bosluk degil SATIR SONU vardir.
    # Olculdu: `kanal_mesaj` listede oldugu halde suzulmuyordu (D-456'nin
    # MUAF dizgisi tuzaginin ayni sinifi). Bosluk-duyarsiz dongu kullanilir.
    sizinti_muaf_mi=0
    for m in $SIZINTI_MUAF; do [ "$m" = "$base" ] && sizinti_muaf_mi=1; done
    if [ "$sizinti_muaf_mi" -eq 1 ]; then
            if echo "$out" | grep -qiE "LeakSanitizer|leaked in .* allocation"; then
                sizinti_muaf_sayi=$((sizinti_muaf_sayi+1))
                rc=$(beklenen "$f")   # LeakSanitizer çıkış kodunu kendi koduyla ezer
                out=$(echo "$out" | grep -viE "LeakSanitizer|leaked in .* allocation|Direct leak|Indirect leak|SUMMARY: AddressSanitizer: [0-9]+ byte")
            fi
    fi
    if echo "$out" | grep -qiE "AddressSanitizer|runtime error|SUMMARY:.*[Ss]anitizer"; then
        echo "  🔴 ASAN/UBSAN: $base"
        echo "$out" | grep -iE "ERROR|overflow|misalign|use-after|SUMMARY" | head -2
        fail=$((fail+1))
    else
        # Panik kodu platforma göre 134 ya da 127'dir (D-565); iletisi yoksa 127 "koşamadı" demektir.
        case "$rc" in 127|134) echo "$out" | grep -q PANIK && rc=panik;; esac
        uyar "$f" "$rc" && pass=$((pass+1))
    fi
done
# [D-868] G13: özet satırı KARARLI olmalı — önceki yeşille diff'lenir. Muaf dosyaların sızıntısı iş parçacığı
# zamanlamasına bağlı olarak her koşumda görünmüyor (D-648: dört gözlemin birinde 2 yerine 1). Özet artık LİSTE
# büyüklüğünü verir; o koşumda gözlenen sayı ayrı ve DALGALANIR diye işaretli satırdadır.
sizinti_liste_sayi=$(echo $SIZINTI_MUAF | wc -w)
echo "  (sızıntı-muaf dosyalarda bu koşumda gözlenen LeakSanitizer: $sizinti_muaf_sayi/$sizinti_liste_sayi — iş parçacığı zamanlamasına bağlı, DALGALANIR; özete girmez)"
echo "=== ASan E2E denetimi: PASS=$pass  FAIL=$fail  SKIP=$skip  ALLOW(bilinen)=$allow  SIZINTI-MUAF=$sizinti_liste_sayi ==="
[ "$fail" -eq 0 ] && [ "$pass" -gt 0 ]
