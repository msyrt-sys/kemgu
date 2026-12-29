# Süreç kâhinlerinin imaja koyduğu kullanıcı programları. Tanınmayan
# kâhin ve dağıtım imajı tam listeyi alır. Birleşik senaryoda tekrar yok.
surec_kaynaklari() {
    local kahin=${SUREC_KAHIN:-} senaryo ad adlar
    kaynaklar=(test/kullanici/*.kem)
    [[ -z ${SUREC_USB_CIKTI:-} ]] || return 0
    # Bu istisnalar kapalı kipte de vardı.
    case "$kahin" in
        belge15_kahin) kaynaklar=(); return 0 ;;
        kaynak_omru_kahin) kaynaklar=(tests/qemu/kaynak_omru.kem); return 0 ;;
        smp_surec_kahin) kaynaklar=(test/kullanici/smpden.kem); return 0 ;;
        smp_saglamlik_kahin) kaynaklar=(test/kullanici/hesap.kem); return 0 ;;
        smp_paralel_kahin) kaynaklar=(test/kullanici/paralel.kem); return 0 ;;
    esac
    if [[ ${KEMGU_ELF_ONBELLEK:-1} != 1 ]]; then
        if [[ ${SUREC_SENARYO:-} == fd-yalitim ]]; then
            kaynaklar=(test/kullanici/merhaba.kem test/kullanici/surecden.kem)
        elif [[ $kahin == program15_kahin && ${PROGRAM15_TEK:-} == saat ]]; then
            kaynaklar=(test/kullanici/saat.kem)
        fi
        return 0
    fi
    case "$kahin" in
        program15_kahin) adlar=${PROGRAM15_TEK:-hesapla bul goster saat} ;;
        pc_matris|smp_kahin) adlar=merhaba ;;
        usb_hub_kahin) adlar=dosyalar ;;
        girdi15_kahin|arac16_kahin) adlar="dosyalar duzenle" ;;
        klavye16_kahin) adlar="tus hesap" ;;
        ramdisk_kahin) adlar="merhaba kedi bul" ;;
        # kilitle ve Dalga 54–57 programlarını kâhin ayrıca derler.
        boru_kahin) adlar="boruden kedi bul say echo wc head tail sort uniq grep diff" ;;
        saglamlik_kahin|donanim_kahin|log_kahin|bozuk_elf_kahin|acilis_suresi|\
        pci16_kahin|disk_hata_kahin|kapat_kahin|usb_cok_uc|usb_aygit_matris|\
        usb_cikar_tak|usb109|dsdt_kahin|erken_gop|acilis_kaydi|kalici_ev|\
        pc21_matris|kok_guvenligi|rtc_fat_damga|kabuk21_kahin|tani_urun|\
        pc_cpu_matris|dalga46_m900|dalga46_sol) adlar="" ;;
        "")
            adlar=merhaba
            for senaryo in ${SUREC_SENARYO:-matris}; do
                case "$senaryo" in
                    baslat|tekrar) ;;
                    matris) adlar+=" kedi say yazdene tus bolme" ;;
                    dosya) adlar+=" kedi" ;;
                    buyuk) adlar+=" say" ;;
                    yazma) adlar+=" yazdene" ;;
                    tus-usb|tus-ps2) adlar+=" tus" ;;
                    bolme|hesap|buyukelf) adlar+=" $senaryo" ;;
                    arka) adlar+=" hesap isden sinyal surecden" ;;
                    cocuk|fd-yalitim) adlar+=" surecden" ;;
                    kabuk14)
                        # yardim çıktısı diskteki ELF'lere göre süzülür. Kâhin
                        # tam komut listesini bekler, yalnız yerleşikler yetmez.
                        adlar+=" $(PYTHONPATH=tests/qemu python3 -B -c 'from yardim_kayit import program_konulari; print(" ".join(sorted(program_konulari())))')" ;;
                    kaynak-cocuk) adlar+=" kaynakden" ;;
                    kaynak-editor|duzenle|duzenle-icerik) adlar+=" duzenle" ;;
                    gezgin|gezgin-salt|v1-kesinti) adlar+=" dosyalar duzenle" ;;
                    v1) adlar+=" dosyalar duzenle say kedi hesap" ;;
                    ekran-ps2) adlar+=" ekranden masaustu echo" ;;
                    ekran-usb) adlar+=" ekranden" ;;
                    *) return 0 ;;
                esac
            done ;;
        *) return 0 ;;
    esac
    kaynaklar=()
    local secilen=" "
    for ad in $adlar; do
        [[ $secilen != *" $ad "* ]] || continue
        secilen+="$ad "
        kaynaklar+=("test/kullanici/$ad.kem")
    done
}

surec_cekirdegi() {
    UEFI_CALISMA_DIZINI="$1" UEFI_YALNIZ_DERLE=1 UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem \
        UEFI_DERLEYICI="$2" bash test/bm_x86_uefi_harness.sh
}

# Make çağrısına özgü ara ürün. Kâhinlere yalnız değişmez açılış
# girdilerini ver. Her biri kendi disklerini ve OVMF durumunu oluşturur.
if [[ ${BASH_SOURCE[0]} == "$0" ]]; then
    set -euo pipefail
    source test/calisma_dizini.sh
    w=$(mktemp -d build/surec-ortak.XXXXXX)
    calisma_izle "$w"
    mkdir -p "$w/kullanici"
    KEMGU_ELF_ONBELLEK=1 python3 tests/qemu/surec_elf.py "$w/kullanici/merhaba.elf" \
        --kaynak test/kullanici/merhaba.kem --derleyici build/codegen
    surec_cekirdegi "$w" build/codegen
    tar -cf "$w/ortak.tar" -C "$w" k.elf esp/EFI/BOOT/BOOTX64.EFI kullanici/merhaba.elf
    mv "$w/ortak.tar" "$1"
fi
