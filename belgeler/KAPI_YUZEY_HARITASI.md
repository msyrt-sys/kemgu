# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `drivers/acilis` | 95 | baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+89) |
| `drivers/acpi` | 98 | baremetal_diff, birim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+92) |
| `drivers/ag` | 111 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+105) |
| `drivers/ahci` | 100 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+94) |
| `drivers/bellek` | 95 | baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+89) |
| `drivers/blok` | 102 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+96) |
| `drivers/disk` | 118 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+112) |
| `drivers/duzenle` | 72 | bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca, bm_x86_ag_pc (+66) |
| `drivers/ekran` | 125 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+119) |
| `drivers/elf` | 97 | arm_fd, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+91) |
| `drivers/fs` | 123 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+117) |
| `drivers/girdi` | 91 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+85) |
| `drivers/nvme` | 100 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+94) |
| `drivers/ortak` | 132 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+126) |
| `drivers/pci` | 96 | baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+90) |
| `drivers/ps2` | 96 | asan_denetim, baremetal_diff, birim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki (+90) |
| `drivers/sim` | 1 | chatgpt_kopru |
| `drivers/smp` | 95 | baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+89) |
| `drivers/usb` | 100 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+94) |
| `drivers/uygulama` | 73 | bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca, bm_x86_ag_pc (+67) |
| `drivers/virtio` | 4 | checker_diff, self_driver, surucu_diff, surucu_kosum |
| `drivers/zaman` | 98 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+92) |
| `kütüphane` | 3 | birim, checker_diff, modul_codegen |
| `runtime` | 123 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+117) |
| `runtime/kullanici/x86_64` | 74 | arm_fd, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+68) |
| `runtime/mimari/arm64` | 53 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+47) |
| `runtime/mimari/x86_64` | 105 | arm_fd, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+99) |
| `selfhost` | 124 | ag_kosum, arayuz, artimli, baremetal_diff, birim, bm_x86_acilis_suresi (+118) |
| `stdlib` | 8 | belge_kapisi, check_genis, check_kapisi, eszamanli_kosum, kripto_check, kripto_kosum (+2) |
| `stdlib/kripto` | 76 | bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca, bm_x86_ag_pc (+70) |
| `stdlib/temel` | 4 | check_kapisi, codegen_genis, stdlib_check, stdlib_ithal |
| `test` | 1 | drf_gorunurluk |
| `test/ag` | 1 | ag_kosum |
| `test/arayuz` | 1 | arayuz |
| `test/arayuz_tuketim` | 1 | birim |
| `test/artimli` | 1 | artimli |
| `test/asan_matris` | 2 | asan_matris, check_genis |
| `test/bolme` | 1 | sifir_bolme |
| `test/cg_korpus` | 82 | asan_denetim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+76) |
| `test/check_korpus` | 2 | checker_diff, self_driver |
| `test/crossfile` | 1 | check_genis |
| `test/e4k` | 1 | e4k_bellek |
| `test/eszamanli` | 1 | eszamanli_kosum |
| `test/gorev_rho` | 1 | gorev_rho |
| `test/kaydirma` | 1 | sifir_bolme |
| `test/kullanici` | 73 | arm_smp_paralel, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+67) |
| `test/lex_korpus` | 3 | dizi_sinir_test, lexer_diff, self_driver |
| `test/moduller` | 3 | birim, checker_diff, modul_codegen |
| `test/moduller/f005/sag` | 79 | asan_denetim, birim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+73) |
| `test/moduller/f005/sol` | 79 | asan_denetim, birim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+73) |
| `test/moduller/ic` | 3 | birim, checker_diff, modul_codegen |
| `test/moduller/ye2` | 3 | birim, checker_diff, modul_codegen |
| `test/olcum` | 2 | eszamanli_kosum, stdlib_check |
| `test/olu_bolge` | 1 | olu_bolge |
| `test/ornekler` | 129 | arm64_test, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+123) |
| `test/ornekler/eski` | 1 | check_genis |
| `test/parse_korpus` | 2 | parser_diff, self_driver |
| `test/perf` | 2 | bolge_operand, perf_bellek |
| `test/snapshots` | 3 | asan_denetim, check_genis, lambda_test |
| `test/stdlib` | 6 | belge_kapisi, check_genis, kripto_check, kripto_kosum, stdlib_check, stdlib_ithal |
| `test/tahliye` | 2 | tahliye_dongu, tahliye_uret |
| `test/tasma` | 1 | tasma |
| `test/vektor` | 1 | sifir_bolme |
| `tests/drivers/acilis` | 1 | chatgpt_kopru |
| `tests/drivers/acpi` | 3 | bm_x86_kapat, bm_x86_pci16, chatgpt_kopru |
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
| `tests/qemu` | 107 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+101) |
| `tools/codex` | 2 | bm_x86_arac16, bm_x86_duzenle |
