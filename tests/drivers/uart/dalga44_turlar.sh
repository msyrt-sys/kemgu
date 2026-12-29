# İki derleyici de sınanır. Tek işçi istendiğinde konukları üst üste
# bindirme. İlk tur kalsa bile ikinci turun sonucunu da topla.
dalga44_turlar() {
    local ilk rc=0
    tur kemgu &
    ilk=$!
    if [[ ${UEFI_ACILIS_ISCISI:-2} == 1 ]]; then
        wait "$ilk" || rc=$?
        tur codegen &
        wait "$!" || rc=$?
    else
        tur codegen &
        local ikinci=$!
        wait "$ilk" || rc=$?
        wait "$ikinci" || rc=$?
    fi
    return "$rc"
}
