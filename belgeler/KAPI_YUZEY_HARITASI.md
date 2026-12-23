# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
U045 uyarı sayımı bu kapsam denetiminde ek bir ölçümdür.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `boot/efi` | 135 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+129) |
| `drivers/acilis` | 156 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+150) |
| `drivers/acpi` | 150 | alan_uyari, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+144) |
| `drivers/ag` | 153 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+147) |
| `drivers/ahci` | 152 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+146) |
| `drivers/bellek` | 146 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+140) |
| `drivers/blok` | 154 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+148) |
| `drivers/disk` | 150 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+144) |
| `drivers/duzenle` | 126 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+120) |
| `drivers/ekran` | 161 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+155) |
| `drivers/elf` | 147 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+141) |
| `drivers/fs` | 157 | alan_uyari, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+151) |
| `drivers/girdi` | 146 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+140) |
| `drivers/kripto` | 151 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+145) |
| `drivers/mavlink` | 150 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+144) |
| `drivers/nvme` | 152 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+146) |
| `drivers/ortak` | 167 | alan_uyari, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+161) |
| `drivers/pci` | 151 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+145) |
| `drivers/ps2` | 152 | alan_uyari, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+146) |
| `drivers/rpi` | 2 | rpi, u045_tavan |
| `drivers/ses` | 146 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+140) |
| `drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `drivers/smp` | 146 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+140) |
| `drivers/usb` | 153 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+147) |
| `drivers/uygulama` | 150 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+144) |
| `drivers/virtio` | 150 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+144) |
| `drivers/zaman` | 150 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+144) |
| `kütüphane` | 6 | alan_uyari, birim, bozma_taramasi, checker_diff, modul_codegen, u045_tavan |
| `runtime` | 155 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+149) |
| `runtime/kullanici/x86_64` | 118 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+112) |
| `runtime/mimari/arm64` | 60 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+54) |
| `runtime/mimari/arm64/kullanici` | 117 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+111) |
| `runtime/mimari/arm64/rpi` | 2 | rpi, u045_tavan |
| `runtime/mimari/x86_64` | 155 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+149) |
| `runtime/mimari/x86_64/kullanici` | 118 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+112) |
| `selfhost` | 221 | ag_kosum, alan_uyari, arayuz, arm64_test, arm_ag_yalitim, arm_bag_nesli (+215) |
| `stdlib` | 157 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+151) |
| `stdlib/kripto` | 153 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+147) |
| `stdlib/kripto/cekirdek` | 153 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+147) |
| `stdlib/temel` | 5 | check_kapisi, codegen_genis, stdlib_check, stdlib_ithal, u045_tavan |
| `test` | 2 | drf_gorunurluk, u045_tavan |
| `test/ag` | 2 | ag_kosum, u045_tavan |
| `test/arayuz` | 2 | arayuz, u045_tavan |
| `test/arayuz_tuketim` | 2 | birim, u045_tavan |
| `test/artimli` | 2 | artimli, u045_tavan |
| `test/asan_matris` | 3 | asan_matris, check_genis, u045_tavan |
| `test/bolme` | 2 | sifir_bolme, u045_tavan |
| `test/c_mirasi` | 2 | c_mirasi, u045_tavan |
| `test/cg_korpus` | 134 | altin_denetim, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+128) |
| `test/check_korpus` | 4 | altin_denetim, bozma_taramasi, checker_diff, self_driver |
| `test/cli_korpus` | 3 | altin_denetim, cli_kahin, u045_tavan |
| `test/crossfile` | 4 | bozma_taramasi, check_genis, checker_diff, u045_tavan |
| `test/e4k` | 2 | e4k_bellek, u045_tavan |
| `test/eszamanli` | 2 | eszamanli_kosum, u045_tavan |
| `test/gomulu_korpus` | 3 | bozma_taramasi, checker_diff, u045_tavan |
| `test/gorev_rho` | 2 | gorev_rho, u045_tavan |
| `test/kaydirma` | 2 | sifir_bolme, u045_tavan |
| `test/kullanici` | 126 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+120) |
| `test/kullanici/parcalar` | 117 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+111) |
| `test/kullanici/tarayici` | 124 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+118) |
| `test/lex_korpus` | 5 | altin_denetim, dizi_sinir_test, lexer_diff, self_driver, u045_tavan |
| `test/lsp_korpus/kemgu` | 2 | lsp_kahin, u045_tavan |
| `test/moduller` | 5 | alan_uyari, altin_denetim, birim, checker_diff, modul_codegen |
| `test/moduller/d988` | 4 | alan_uyari, birim, checker_diff, modul_codegen |
| `test/moduller/f005/sag` | 130 | alan_uyari, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+124) |
| `test/moduller/f005/sol` | 130 | alan_uyari, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+124) |
| `test/moduller/ic` | 4 | alan_uyari, birim, checker_diff, modul_codegen |
| `test/moduller/ye2` | 4 | alan_uyari, birim, checker_diff, modul_codegen |
| `test/olcum` | 3 | eszamanli_kosum, stdlib_check, u045_tavan |
| `test/olu_bolge` | 2 | olu_bolge, u045_tavan |
| `test/ornekler` | 162 | arm64_test, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+156) |
| `test/ornekler/eski` | 2 | check_genis, u045_tavan |
| `test/parse_korpus` | 4 | altin_denetim, parser_diff, self_driver, u045_tavan |
| `test/perf` | 4 | bolge_operand, bolge_tembel, perf_bellek, u045_tavan |
| `test/rt_korpus` | 3 | altin_denetim, rt_kahin, u045_tavan |
| `test/snapshots` | 4 | asan_denetim, check_genis, lambda_test, u045_tavan |
| `test/stdlib` | 7 | belge_kapisi, check_genis, kripto_check, kripto_kosum, stdlib_check, stdlib_ithal (+1) |
| `test/tahliye` | 3 | tahliye_dongu, tahliye_uret, u045_tavan |
| `test/tasma` | 2 | tasma, u045_tavan |
| `test/vektor` | 2 | sifir_bolme, u045_tavan |
| `tests/drivers/acilis` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/acpi` | 5 | bm_x86_kapat, bm_x86_pci16, chatgpt_kopru, u045_tavan, x86_dsdt |
| `tests/drivers/ag` | 117 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+111) |
| `tests/drivers/ahci` | 3 | bm_x86_disk_hata, chatgpt_kopru, u045_tavan |
| `tests/drivers/bellek` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/blok` | 4 | bm_x86_disk, bm_x86_ramdisk, chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/d70` | 118 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+112) |
| `tests/drivers/disk` | 4 | bm_x86_dayaniklilik, bm_x86_hda_acilis, chatgpt_kopru, u045_tavan |
| `tests/drivers/ekran` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/ekran/veri` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/elf` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/elf/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/fs` | 5 | bm_x86_disk, cekirdek_onbellek, chatgpt_kopru, kem_os_ayristirici, u045_tavan |
| `tests/drivers/fs/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/girdi` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/gizli` | 117 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+111) |
| `tests/drivers/nvme` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/ortak` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/pci` | 3 | bm_x86_pci16, chatgpt_kopru, u045_tavan |
| `tests/drivers/ps2` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/rpi` | 2 | rpi, u045_tavan |
| `tests/drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/sinir` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/smp` | 3 | bm_x86_smp_kilit, chatgpt_kopru, u045_tavan |
| `tests/drivers/usb` | 5 | bm_x86_usb_ag, bm_x86_usb_hub, chatgpt_kopru, u045_tavan, x86_usb_cikar_tak |
| `tests/drivers/uygulama` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/virtio` | 3 | surucu_diff, surucu_kosum, u045_tavan |
| `tests/editor/ornekler` | 2 | editor_gramer, u045_tavan |
| `tests/qemu` | 137 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+131) |
| `tests/qemu/uygulama` | 116 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+110) |
| `tools/codex` | 3 | bm_x86_arac16, bm_x86_duzenle, u045_tavan |
| `tools/linguist/samples/KEMGU` | 2 | editor_gramer, u045_tavan |
