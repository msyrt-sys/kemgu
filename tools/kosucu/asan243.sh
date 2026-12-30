# BASH_ENV yalnız bu tarifte etkin. Çocuk kabuklara ve diğer kapılara taşıma.
unset BASH_ENV
[[ $0 == test/asan_e2e_denetim.sh ]] || return 0

# Çalışma alanını ve ömrünü harness belirler. İlk bağlantıda iki kaynak da
# aynı sanitizer seçenekleriyle derlenir. Başka bir çağrı biçimini değiştirme.
clang() {
    if [[ $# != 10 || $1 != -fsanitize=address,undefined || $2 != -x ||
          $3 != ir || $5 != -x || $6 != none || $7 != runtime/kdl_runtime.c ||
          $8 != runtime/kdl_runtime_mmio.c || $9 != -o ]]; then
        command clang "$@"
        return
    fi
    local kaynak nesne
    local -a nesneler=()
    for kaynak in "$7" "$8"; do
        nesne="$TMP/${kaynak##*/}.o"
        if [[ ! -f $nesne ]]; then
            command clang "$1" -c "$kaynak" -o "$nesne.tmp" || return 1
            mv "$nesne.tmp" "$nesne" || return 1
        fi
        nesneler+=("$nesne")
    done
    command clang "${@:1:6}" "${nesneler[@]}" "${@:9}"
}
