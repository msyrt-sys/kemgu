#!/bin/bash
# [D-772] Ölçümlü koşum kabuğu. `make test_tumu_olcum` bunu SHELL yapar; make her tarif satırını
# `zaman_kabuk.sh <hedef> -c '<satır>'` olarak çağırır. Satır bash'te AYNEN koşar (çıkış kodu
# korunur); başlangıç/bitiş ve çıkış kodu KEMGU_ZAMAN_DOSYASI'na eklenir.
# $(shell …) ve hedefsiz çağrılarda $@ boştur → ilk argüman doğrudan -c olur: ölçmeden koş.
if [ "$1" = "-c" ] || [ -z "${KEMGU_ZAMAN_DOSYASI:-}" ]; then
    [ "$1" = "-c" ] || shift
    exec /bin/bash "$@"
fi
hedef=$1; shift
case " ${KEMGU_WSL_TCG_KAPILARI:-} " in
    *" $hedef "*) export KEMGU_HIZLANDIRICI=tcg ;;
esac
if [[ -n ${KEMGU_BELLEK_HAVUZU:-} ]]; then
    araclar="${0%/*}/../tools/kosucu"
    if [[ -f "$KEMGU_BELLEK_HAVUZU/agirlik182" ]]; then
        # Üst tarifin payını alt make yeniden istemez. Seri şemsiyede ise
        # pay sahibi doğrudan birbirinden bağımsız çocuklardır.
        if [[ -z ${KEMGU_BELLEK_AYRILAN_HEDEF:-} && $hedef != calistir_x86_surucu_seri \
              && $2 != '#'* && $hedef != _kemgu_tarama_* ]]; then
            exec python3 "$araclar/kabul.py" "$KEMGU_BELLEK_HAVUZU" "$hedef" "$0" "$hedef" "$@"
        fi
    # [D-1703] Düz kipte de aynı kural: iki üst kapı payını tutup alt kapı için
    # yeni pay beklerse takım sonsuza dek durur (G6'da 7,5 saat).
    elif [[ $hedef == calistir_* && -z ${KEMGU_BELLEK_AYRILAN_HEDEF:-} && $hedef != calistir_x86_surucu_seri ]] \
            && grep -q "^$hedef"$'\t' "$araclar/bellek.tsv"; then
        exec python3 "$araclar/kabul.py" "$KEMGU_BELLEK_HAVUZU" "$hedef" "$0" "$hedef" "$@"
    fi
fi
s=$(date +%s.%N)
/bin/bash "$@"; rc=$?
son=$(date +%s.%N)
if command -v flock >/dev/null 2>&1; then
    # Bütün zaman satırı tek kilit altında yazılır, tarif çıkışı ayrıca korunur.
    {
        flock -x 9 || exit 1
        printf '%s\t%s\t%s\t%d\n' "$hedef" "$s" "$son" "$rc" >> "$KEMGU_ZAMAN_DOSYASI" || exit 1
    } 9>> "$KEMGU_ZAMAN_DOSYASI.kilit"
else
    python3 tools/kapi/kilitli.py "$KEMGU_ZAMAN_DOSYASI.kilit" bash -c \
        'printf "%s\t%s\t%s\t%d\n" "$@" >> "$KEMGU_ZAMAN_DOSYASI"' \
        bash "$hedef" "$s" "$son" "$rc" || exit 1
fi
exit "$rc"
