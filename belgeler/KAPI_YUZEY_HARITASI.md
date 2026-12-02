# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `drivers/acilis` | 100 | baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+94) |
| `drivers/acpi` | 103 | baremetal_diff, birim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+97) |
| `drivers/ag` | 116 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+110) |
| `drivers/ahci` | 105 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+99) |
| `drivers/bellek` | 100 | baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+94) |
| `drivers/blok` | 107 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+101) |
| `drivers/disk` | 123 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+117) |
| `drivers/duzenle` | 77 | bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca, bm_x86_ag_pc (+71) |
| `drivers/ekran` | 134 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+128) |
| `drivers/elf` | 102 | arm_fd, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+96) |
| `drivers/fs` | 128 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+122) |
| `drivers/girdi` | 96 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+90) |
| `drivers/nvme` | 105 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+99) |
| `drivers/ortak` | 137 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+131) |
| `drivers/pci` | 101 | baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+95) |
| `drivers/ps2` | 101 | asan_denetim, baremetal_diff, birim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki (+95) |
| `drivers/sim` | 1 | chatgpt_kopru |
| `drivers/smp` | 100 | baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+94) |
| `drivers/usb` | 105 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+99) |
| `drivers/uygulama` | 78 | bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca, bm_x86_ag_pc (+72) |
| `drivers/virtio` | 4 | checker_diff, self_driver, surucu_diff, surucu_kosum |
| `drivers/zaman` | 103 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+97) |
| `kütüphane` | 3 | birim, checker_diff, modul_codegen |
| `runtime` | 128 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+122) |
| `runtime/kullanici/x86_64` | 79 | arm_fd, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+73) |
| `runtime/mimari/arm64` | 53 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+47) |
| `runtime/mimari/x86_64` | 110 | arm_fd, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+104) |
| `selfhost` | 129 | ag_kosum, arayuz, artimli, baremetal_diff, birim, bm_x86_acilis_suresi (+123) |
| `stdlib` | 8 | belge_kapisi, check_genis, check_kapisi, eszamanli_kosum, kripto_check, kripto_kosum (+2) |
| `stdlib/kripto` | 81 | bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca, bm_x86_ag_pc (+75) |
| `stdlib/temel` | 4 | check_kapisi, codegen_genis, stdlib_check, stdlib_ithal |
| `test` | 1 | drf_gorunurluk |
| `test/ag` | 1 | ag_kosum |
| `test/arayuz` | 1 | arayuz |
| `test/arayuz_tuketim` | 1 | birim |
| `test/artimli` | 1 | artimli |
| `test/asan_matris` | 2 | asan_matris, check_genis |
| `test/bolme` | 1 | sifir_bolme |
| `test/cg_korpus` | 87 | asan_denetim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+81) |
| `test/check_korpus` | 2 | checker_diff, self_driver |
| `test/crossfile` | 1 | check_genis |
| `test/e4k` | 1 | e4k_bellek |
| `test/eszamanli` | 1 | eszamanli_kosum |
| `test/gorev_rho` | 1 | gorev_rho |
| `test/kaydirma` | 1 | sifir_bolme |
| `test/kullanici` | 78 | arm_smp_paralel, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+72) |
| `test/lex_korpus` | 3 | dizi_sinir_test, lexer_diff, self_driver |
| `test/moduller` | 3 | birim, checker_diff, modul_codegen |
| `test/moduller/f005/sag` | 84 | asan_denetim, birim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+78) |
| `test/moduller/f005/sol` | 84 | asan_denetim, birim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+78) |
| `test/moduller/ic` | 3 | birim, checker_diff, modul_codegen |
| `test/moduller/ye2` | 3 | birim, checker_diff, modul_codegen |
| `test/olcum` | 2 | eszamanli_kosum, stdlib_check |
| `test/olu_bolge` | 1 | olu_bolge |
| `test/ornekler` | 134 | arm64_test, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+128) |
| `test/ornekler/eski` | 1 | check_genis |
| `test/parse_korpus` | 2 | parser_diff, self_driver |
| `test/perf` | 2 | bolge_operand, perf_bellek |
| `test/snapshots` | 3 | asan_denetim, check_genis, lambda_test |
| `test/stdlib` | 6 | belge_kapisi, check_genis, kripto_check, kripto_kosum, stdlib_check, stdlib_ithal |
| `test/tahliye` | 2 | tahliye_dongu, tahliye_uret |
| `test/tasma` | 1 | tasma |
| `test/vektor` | 1 | sifir_bolme |
| `tests/drivers/acilis` | 1 | chatgpt_kopru |
| `tests/drivers/acpi` | 4 | bm_x86_kapat, bm_x86_pci16, chatgpt_kopru, x86_dsdt |
| `tests/drivers/ag` | 1 | chatgpt_kopru |
| `tests/drivers/ahci` | 2 | bm_x86_disk_hata, chatgpt_kopru |
| `tests/drivers/bellek` | 1 | chatgpt_kopru |
| `tests/drivers/blok` | 3 | bm_x86_disk, bm_x86_ramdisk, chatgpt_kopru |
| `tests/drivers/bulanik` | 1 | chatgpt_kopru |
| `tests/drivers/bulanik/veri` | 1 | chatgpt_kopru |
| `tests/drivers/disk` | 1 | chatgpt_kopru |
| `tests/drivers/ekran` | 2 | bm_x86_program15, chatgpt_kopru |
| `tests/drivers/ekran/veri` | 2 | bm_x86_program15, chatgpt_kopru |
| `tests/drivers/elf` | 1 | chatgpt_kopru |
| `tests/drivers/elf/veri` | 1 | chatgpt_kopru |
| `tests/drivers/fs` | 2 | chatgpt_kopru, kem_os_ayristirici |
| `tests/drivers/fs/veri` | 1 | chatgpt_kopru |
| `tests/drivers/girdi` | 1 | chatgpt_kopru |
| `tests/drivers/nvme` | 1 | chatgpt_kopru |
| `tests/drivers/ortak` | 1 | chatgpt_kopru |
| `tests/drivers/pci` | 2 | bm_x86_pci16, chatgpt_kopru |
| `tests/drivers/ps2` | 1 | chatgpt_kopru |
| `tests/drivers/sim` | 1 | chatgpt_kopru |
| `tests/drivers/sinir` | 1 | chatgpt_kopru |
| `tests/drivers/smp` | 2 | bm_x86_smp_kilit, chatgpt_kopru |
| `tests/drivers/usb` | 3 | bm_x86_usb_ag, bm_x86_usb_hub, chatgpt_kopru |
| `tests/drivers/uygulama` | 2 | bm_x86_program15, chatgpt_kopru |
| `tests/drivers/virtio` | 2 | surucu_diff, surucu_kosum |
| `tests/qemu` | 112 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+106) |
| `tools/codex` | 2 | bm_x86_arac16, bm_x86_duzenle |
