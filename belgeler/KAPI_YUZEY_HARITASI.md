# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için: dosya sayısı, en az bir kapının okuduğu dosya sayısı ve o kapılar
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | dosya | ölçülen | kapı | kapılar |
|---|---|---|---|---|
| `drivers/acilis` | 3 | 3 | 95 | baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+89) |
| `drivers/acpi` | 7 | 7 | 98 | baremetal_diff, birim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+92) |
| `drivers/ag` | 18 | 18 | 111 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+105) |
| `drivers/ahci` | 4 | 4 | 100 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+94) |
| `drivers/bellek` | 2 | 2 | 95 | baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+89) |
| `drivers/blok` | 4 | 4 | 102 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+96) |
| `drivers/disk` | 4 | 4 | 118 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+112) |
| `drivers/duzenle` | 2 | 2 | 72 | bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca, bm_x86_ag_pc (+66) |
| `drivers/ekran` | 8 | 8 | 125 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+119) |
| `drivers/elf` | 1 | 1 | 97 | arm_fd, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+91) |
| `drivers/fs` | 16 | 16 | 123 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+117) |
| `drivers/girdi` | 5 | 5 | 91 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+85) |
| `drivers/nvme` | 4 | 4 | 100 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+94) |
| `drivers/ortak` | 5 | 5 | 132 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+126) |
| `drivers/pci` | 1 | 1 | 96 | baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+90) |
| `drivers/ps2` | 2 | 2 | 96 | asan_denetim, baremetal_diff, birim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki (+90) |
| `drivers/sim` | 1 | 1 | 1 | chatgpt_kopru |
| `drivers/smp` | 2 | 2 | 95 | baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+89) |
| `drivers/usb` | 11 | 11 | 100 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+94) |
| `drivers/uygulama` | 3 | 3 | 73 | bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca, bm_x86_ag_pc (+67) |
| `drivers/virtio` | 10 | 10 | 4 | checker_diff, self_driver, surucu_diff, surucu_kosum |
| `drivers/zaman` | 1 | 1 | 98 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+92) |
| `kütüphane` | 1 | 1 | 3 | birim, checker_diff, modul_codegen |
| `runtime` | 14 | 14 | 123 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+117) |
| `runtime/kullanici/x86_64` | 4 | 4 | 74 | arm_fd, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+68) |
| `runtime/mimari/arm64` | 19 | 19 | 53 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+47) |
| `runtime/mimari/x86_64` | 23 | 23 | 105 | arm_fd, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+99) |
| `selfhost` | 5 | 5 | 124 | ag_kosum, arayuz, artimli, baremetal_diff, birim, bm_x86_acilis_suresi (+118) |
| `stdlib` | 27 | 27 | 8 | belge_kapisi, check_genis, check_kapisi, eszamanli_kosum, kripto_check, kripto_kosum (+2) |
| `stdlib/kripto` | 5 | 5 | 76 | bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca, bm_x86_ag_pc (+70) |
| `stdlib/temel` | 3 | 3 | 4 | check_kapisi, codegen_genis, stdlib_check, stdlib_ithal |
| `test` | 1 | 1 | 1 | drf_gorunurluk |
| `test/ag` | 1 | 1 | 1 | ag_kosum |
| `test/arayuz` | 17 | 17 | 1 | arayuz |
| `test/arayuz_tuketim` | 2 | 2 | 1 | birim |
| `test/artimli` | 4 | 4 | 1 | artimli |
| `test/asan_matris` | 12 | 12 | 2 | asan_matris, check_genis |
| `test/bolme` | 5 | 5 | 1 | sifir_bolme |
| `test/cg_korpus` | 242 | 242 | 82 | asan_denetim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+76) |
| `test/check_korpus` | 377 | 377 | 2 | checker_diff, self_driver |
| `test/crossfile` | 5 | 5 | 1 | check_genis |
| `test/e4k` | 5 | 5 | 1 | e4k_bellek |
| `test/eszamanli` | 4 | 4 | 1 | eszamanli_kosum |
| `test/gorev_rho` | 22 | 22 | 1 | gorev_rho |
| `test/kaydirma` | 5 | 5 | 1 | sifir_bolme |
| `test/kullanici` | 32 | 32 | 73 | arm_smp_paralel, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+67) |
| `test/lex_korpus` | 22 | 22 | 3 | dizi_sinir_test, lexer_diff, self_driver |
| `test/moduller` | 109 | 109 | 3 | birim, checker_diff, modul_codegen |
| `test/moduller/f005/sag` | 1 | 1 | 79 | asan_denetim, birim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+73) |
| `test/moduller/f005/sol` | 2 | 2 | 79 | asan_denetim, birim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+73) |
| `test/moduller/ic` | 1 | 1 | 3 | birim, checker_diff, modul_codegen |
| `test/moduller/ye2` | 2 | 2 | 3 | birim, checker_diff, modul_codegen |
| `test/olcum` | 2 | 2 | 2 | eszamanli_kosum, stdlib_check |
| `test/olu_bolge` | 2 | 2 | 1 | olu_bolge |
| `test/ornekler` | 101 | 101 | 129 | arm64_test, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+123) |
| `test/ornekler/eski` | 16 | 16 | 1 | check_genis |
| `test/parse_korpus` | 15 | 15 | 2 | parser_diff, self_driver |
| `test/perf` | 2 | 2 | 2 | bolge_operand, perf_bellek |
| `test/snapshots` | 84 | 84 | 3 | asan_denetim, check_genis, lambda_test |
| `test/stdlib` | 33 | 33 | 6 | belge_kapisi, check_genis, kripto_check, kripto_kosum, stdlib_check, stdlib_ithal |
| `test/tahliye` | 3 | 3 | 2 | tahliye_dongu, tahliye_uret |
| `test/tasma` | 3 | 3 | 1 | tasma |
| `test/vektor` | 4 | 4 | 1 | sifir_bolme |
| `tests/drivers/acilis` | 5 | 5 | 1 | chatgpt_kopru |
| `tests/drivers/acpi` | 8 | 8 | 3 | bm_x86_kapat, bm_x86_pci16, chatgpt_kopru |
| `tests/drivers/ag` | 12 | 12 | 1 | chatgpt_kopru |
| `tests/drivers/ahci` | 10 | 10 | 2 | bm_x86_disk_hata, chatgpt_kopru |
| `tests/drivers/bellek` | 3 | 3 | 1 | chatgpt_kopru |
| `tests/drivers/blok` | 3 | 3 | 3 | bm_x86_disk, bm_x86_ramdisk, chatgpt_kopru |
| `tests/drivers/bulanik` | 17 | 17 | 1 | chatgpt_kopru |
| `tests/drivers/bulanik/veri` | 1 | 1 | 1 | chatgpt_kopru |
| `tests/drivers/disk` | 3 | 3 | 1 | chatgpt_kopru |
| `tests/drivers/ekran` | 8 | 8 | 2 | bm_x86_program15, chatgpt_kopru |
| `tests/drivers/ekran/veri` | 3 | 3 | 2 | bm_x86_program15, chatgpt_kopru |
| `tests/drivers/elf` | 1 | 1 | 1 | chatgpt_kopru |
| `tests/drivers/elf/veri` | 1 | 1 | 1 | chatgpt_kopru |
| `tests/drivers/fs` | 20 | 20 | 2 | chatgpt_kopru, kem_os_ayristirici |
| `tests/drivers/fs/veri` | 2 | 2 | 1 | chatgpt_kopru |
| `tests/drivers/girdi` | 4 | 4 | 1 | chatgpt_kopru |
| `tests/drivers/nvme` | 9 | 9 | 1 | chatgpt_kopru |
| `tests/drivers/ortak` | 7 | 7 | 1 | chatgpt_kopru |
| `tests/drivers/pci` | 2 | 2 | 2 | bm_x86_pci16, chatgpt_kopru |
| `tests/drivers/ps2` | 4 | 4 | 1 | chatgpt_kopru |
| `tests/drivers/sim` | 3 | 3 | 1 | chatgpt_kopru |
| `tests/drivers/sinir` | 40 | 40 | 1 | chatgpt_kopru |
| `tests/drivers/smp` | 2 | 2 | 2 | bm_x86_smp_kilit, chatgpt_kopru |
| `tests/drivers/usb` | 25 | 25 | 3 | bm_x86_usb_ag, bm_x86_usb_hub, chatgpt_kopru |
| `tests/drivers/uygulama` | 1 | 1 | 2 | bm_x86_program15, chatgpt_kopru |
| `tests/drivers/virtio` | 9 | 9 | 2 | surucu_diff, surucu_kosum |
| `tests/qemu` | 29 | 29 | 107 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+101) |
| `tools/codex` | 2 | 2 | 2 | bm_x86_arac16, bm_x86_duzenle |
