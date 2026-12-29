#!/usr/bin/env bash
# ============================================================================
# bolge_yonlendirme_harness.sh — [D-488] YAPISAL kapi: cagrilan-ozeti
# ----------------------------------------------------------------------------
# ⚠ NEDEN YAPISAL? Davranissal kapilar bu ozellige KORDUR: ozet calissa da
# calismasa da program 42 doner, IR gecerli kalir, hicbir test kizarmaz.
# D-417'nin dersi (spekulasyon bariyeri) burada birebir tekrar ediyor:
# "program dogru calisti" bir BELLEK-YONETIMI ozelliginde YETERSIZ KANITTIR.
#
# OLCULEN INVARYANT (`test/cg_korpus/cg_bolge_ozet.kem`):
#   dizi `a` -> SAKLAMAYAN `topla`ya gecer -> ρ_yerel  (kdl_bolge_olustur)
#   dizi `b` -> SAKLAYAN   `aynen`e gecer  -> ρ_caller (donduruyor)
#   dizi `d` -> SAKLAYAN   `sakla`ya gecer -> ρ_caller (YAPI ALANINA yaziyor —
#                          `stdlib/regex.kem`in GERCEK deseni: Regex.op: Dizi<tam32>)
# Ikisi de ayni bolgeye giderse ozet ya HIC calismiyor (ikisi de caller) ya da
# SAGLAMSIZ (ikisi de yerel = saklanan dizi serbest edilir = UAF).
#
# ⚠⚠ OLCULDU: SAGLAMSIZ HAL BU FIKSTURDE GOZLENEBILIR DEGILDIR.
# Sabotaj S73b (`ea_param_tutmuyor` daima 1 = saklanan dizi de ρ_yerel'e) ile
# olculdu: program exit=42 VERDI ve ASan/UBSan SIFIR bulgu bastı. Sebep:
# ρ_yerel serbest birakmasi `main` SONUNDA olur, okumalar ondan ONCE biter.
# Yani bu kapi kaldirilirsa D-488'in sagligini olcen HICBIR SEY KALMAZ:
# davranissal kapilar da, ASan da SESSIZ kalir.
# D-417'nin dersinin (spekulasyon bariyeri) ampirik tekrari:
# "program dogru calisti" + "ASan temiz" BELLEK-YONETIMI ozelliginde
# YETERSIZ KANITTIR.
# ============================================================================
set -u
: "${EXE=$(test -x build/codegen.exe && echo .exe)}"
CODEGEN="${CODEGEN:-build/codegen${EXE}}"
[ -x "$CODEGEN" ] || CODEGEN="build/codegen"
# [D-487] eksik ikili = HATA, atlama DEGIL.
[ -x "$CODEGEN" ] || { echo "🔴 HATA: codegen ikilisi YOK ($CODEGEN) — kapı KOŞMADI"; exit 1; }

F=test/cg_korpus/cg_bolge_ozet.kem
[ -f "$F" ] || { echo "🔴 HATA: fikstür YOK ($F)"; exit 1; }

IR=$("$CODEGEN" --llvm "$F" 2>/dev/null) || { echo "🔴 HATA: IR üretilemedi"; exit 1; }

# ⚠ HER islevin kendi `kdl_bolge_olustur` cagrisi vardir -> dosya genelinde
# `head -1` `topla`nınkini secer ve kapi SAHTE KIRMIZI verir (bu harness'in
# ilk surumunde tam bu oldu). Once `main` GOVDESINI ayikla.
IR=$(echo "$IR" | awk '/^define i32 @main\(\)/{f=1} f{print} f&&/^}$/{exit}')
# main gövdesindeki iki bölge kaydını çöz.
YEREL=$(echo "$IR" | grep -oE '%[0-9]+ = call ptr @kdl_bolge_olustur\(\)' | head -1 | grep -oE '^%[0-9]+')
CALLER=$(echo "$IR" | grep -oE '%[0-9]+ = call ptr @kdl_global_bolge_al\(\)' | head -1 | grep -oE '^%[0-9]+')
if [ -z "$YEREL" ] || [ -z "$CALLER" ]; then
    echo "🔴 HATA: bölge kayıtları çözülemedi (ρ_yerel='$YEREL' ρ_caller='$CALLER')"; exit 1
fi

# Dizi tahsislerinin bölge operandlarını say.
NY=$(echo "$IR" | grep -cE "call ptr @kdl_dizi_olustur\(ptr ${YEREL}," )
NC=$(echo "$IR" | grep -cE "call ptr @kdl_dizi_olustur\(ptr ${CALLER}," )

hata=0
if [ "$NY" -ne 1 ]; then
    echo "  🔴 SAKLAMAYAN çağrıya giden dizi ρ_yerel'de DEĞİL (beklenen 1, gelen $NY)"
    echo "     → çağrılan-özeti çalışmıyor (D-488 gerilemesi)"
    hata=1
fi
if [ "$NC" -ne 2 ]; then
    echo "  🔴 SAKLAYAN çağrılara giden diziler ρ_caller'da DEĞİL (beklenen 2, gelen $NC)"
    echo "     → özet SAĞLAMSIZ: saklanan dizi serbest edilir = UAF"
    hata=1
fi


# --- [D-494] F4.4: `bölge_al` hapsedilme yönlendirmesi -----------------------
# ⚠ AYNI SINIF, AYNI KORLUK: özet çalışsa da çalışmasa da program 42 döner ve
# ASan TEMİZ görünür (sızıntı bir ASan hatası DEĞİLDİR; LeakSanitizer ise
# Windows'ta YOKTUR). Yapısal ölçüm ŞART.
#   hapsedilmiş işaretçi (yalnız deref)  -> kdl_bolge_ayir(ρ_yerel)
#   kaçan işaretçi (döndürülür)          -> malloc  (serbest EDİLMEZ, UAF YOK)
F2=test/cg_korpus/cg_bolge_al_hapsedilme.kem
if [ -f "$F2" ]; then
    IR2=$("$CODEGEN" --llvm "$F2" 2>/dev/null) || { echo "🔴 HATA: $F2 için IR üretilemedi"; exit 1; }
    # [D-1389] Boş bölgeyle çağrı (`ptr null`) tahsis değil, D-1371'in "bellek bitti" paniğidir: kaçan yolda iki tane. Hapsedilmiş
    # tahsis `hapsedilmis` gövdesinde ve onun kendi (işlev sonunda serbest edilen) bölgesinde aranır.
    HG=$(echo "$IR2" | sed -n '/^define .*@hapsedilmis(/,/^}/p')
    HR=$(echo "$HG" | sed -nE 's/.*call ptr @kdl_bolge_ayir\(ptr (%[A-Za-z0-9_.]+), .*/\1/p')
    NA=$(echo "$IR2" | grep -cE "call ptr @kdl_bolge_ayir\(ptr %")
    if [ -z "$HR" ] || ! echo "$HG" | grep -qF "call void @kdl_bolge_serbest(ptr $HR)"; then
        echo "  🔴 bölge_al: hapsedilmiş tahsis işlevin kendi bölgesinde değil (bölge: ${HR:-yok})"
        hata=1
    fi
    NM=$(echo "$IR2" | grep -cE "call ptr @malloc\(")
    if [ "$NA" -ne 1 ]; then
        echo "  🔴 bölge_al: hapsedilmiş tahsis ρ_yerel'de DEĞİL (beklenen 1, gelen $NA)"
        echo "     → F4.4 gerilemesi: kanıt kurulmuyor, tahsis yine sızıyor"
        hata=1
    fi
    if [ "$NM" -ne 1 ]; then
        echo "  🔴 bölge_al: kaçan tahsis malloc'ta DEĞİL (beklenen 1, gelen $NM)"
        echo "     → SAĞLAMSIZ: kaçan işaretçi ρ_yerel'de serbest edilir = UAF"
        hata=1
    fi
    [ "$hata" -eq 0 ] && echo "    bölge_al: ρ_yerel=$NA malloc=$NM — DOĞRU"
else
    echo "🔴 HATA: fikstür YOK ($F2)"; exit 1
fi

# [D-936] G52 BÖLGE-KAPALI İŞLEV — codegen ile MUTLAK ölçüm (bolge_operand yalnız C=self paritesini
# ölçer; ikisi birlikte yanlışsa yeşil kalırdı). Her işlevin İLK dizi tahsisinin bölgesi: K_ önekli YEREL
# (yalnız bölge-kapalı kuraldan gelebilir — dizi yerel yapıya konuyor), A_ önekli ÇAĞIRAN (kaçış kapısı:
# Dizi parametresi, metin dönüşü, kapanış, GEÇİŞLİ kapanış, D-939 `bölge_bu`). Bir K_ ÇAĞIRAN'a düşerse kural ölü (G52
# gerilemesi: bellek), bir A_ YEREL'e düşerse kural SAĞLAMSIZ (dönüşte serbest = UAF).
F3=test/cg_korpus/cg_bolge_kapali.kem
[ -f "$F3" ] || { echo "🔴 HATA: fikstür YOK ($F3)"; exit 1; }
derl="$CODEGEN"
    [ -x "$derl" ] || { echo "🔴 HATA: derleyici YOK ($derl)"; exit 1; }
    SINIF=$("$derl" --llvm "$F3" 2>/dev/null | awk '/^define/{fn=$0; sub(/.*@/,"",fn); sub(/\(.*/,"",fn); bas=""}
        /kdl_bolge_olustur\(\)/{ if(bas==""){ bas=$1 } }
        /= call ptr @kdl_dizi_olustur\(ptr/{ if(!(fn in s)){ s[fn]=1; r=$0; sub(/.*kdl_dizi_olustur\(ptr /,"",r); sub(/,.*/,"",r);
            print fn, (r=="%rho" ? "CAGIRAN" : (r==bas ? "YEREL" : "BILINMEYEN")) } }' | tr -d '\r')
    nk=0; na=0
    while read -r fn sinif; do
        case "$fn" in
            K_*) nk=$((nk+1)); [ "$sinif" = YEREL ] || { echo "  🔴 $(basename "$derl"): $fn $sinif (beklenen YEREL — bölge-kapalı kural çalışmıyor)"; hata=1; } ;;
            A_*) na=$((na+1)); [ "$sinif" = CAGIRAN ] || { echo "  🔴 $(basename "$derl"): $fn $sinif (beklenen CAGIRAN — kaçış kapısı görülmedi = UAF)"; hata=1; } ;;
        esac
    done <<< "$SINIF"
    if [ "$nk" -ne 2 ] || [ "$na" -ne 5 ]; then echo "  🔴 $(basename "$derl"): ölçülen işlev sayısı K=$nk A=$na (beklenen 2/5)"; hata=1; fi

[ "$hata" -eq 0 ] && echo "    bölge-kapalı: K_ 2/2 YEREL, A_ 5/5 ÇAĞIRAN — DOĞRU"

if [ "$hata" -eq 0 ]; then
    echo "=== bölge yönlendirme (çağrılan-özeti): ρ_yerel=$NY ρ_caller=$NC — DOĞRU ==="
else
    echo "=== bölge yönlendirme: BAŞARISIZ ==="
fi
exit $hata
