# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `drivers/acilis` | 107 | baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+101) |
| `drivers/acpi` | 110 | baremetal_diff, birim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+104) |
| `drivers/ag` | 123 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+117) |
| `drivers/ahci` | 112 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+106) |
| `drivers/bellek` | 107 | baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+101) |
| `drivers/blok` | 114 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+108) |
| `drivers/disk` | 130 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+124) |
| `drivers/duzenle` | 84 | bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca, bm_x86_ag_pc (+78) |
| `drivers/ekran` | 141 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+135) |
| `drivers/elf` | 109 | arm_fd, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+103) |
| `drivers/fs` | 135 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+129) |
| `drivers/girdi` | 103 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+97) |
| `drivers/nvme` | 112 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+106) |
| `drivers/ortak` | 144 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+138) |
| `drivers/pci` | 108 | baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+102) |
| `drivers/ps2` | 108 | asan_denetim, baremetal_diff, birim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki (+102) |
| `drivers/sim` | 1 | chatgpt_kopru |
| `drivers/smp` | 107 | baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+101) |
| `drivers/usb` | 112 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+106) |
| `drivers/uygulama` | 85 | bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca, bm_x86_ag_pc (+79) |
| `drivers/virtio` | 4 | checker_diff, self_driver, surucu_diff, surucu_kosum |
| `drivers/zaman` | 110 | asan_denetim, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+104) |
| `kütüphane` | 3 | birim, checker_diff, modul_codegen |
| `runtime` | 135 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+129) |
| `runtime/kullanici/x86_64` | 86 | arm_fd, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+80) |
| `runtime/mimari/arm64` | 54 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+48) |
| `runtime/mimari/x86_64` | 117 | arm_fd, baremetal_diff, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+111) |
| `selfhost` | 136 | ag_kosum, arayuz, artimli, baremetal_diff, birim, bm_x86_acilis_suresi (+130) |
| `stdlib` | 8 | belge_kapisi, check_genis, check_kapisi, eszamanli_kosum, kripto_check, kripto_kosum (+2) |
| `stdlib/kripto` | 88 | bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca, bm_x86_ag_pc (+82) |
| `stdlib/temel` | 4 | check_kapisi, codegen_genis, stdlib_check, stdlib_ithal |
| `test` | 1 | drf_gorunurluk |
| `test/ag` | 1 | ag_kosum |
| `test/arayuz` | 1 | arayuz |
| `test/arayuz_tuketim` | 1 | birim |
| `test/artimli` | 1 | artimli |
| `test/asan_matris` | 2 | asan_matris, check_genis |
| `test/bolme` | 1 | sifir_bolme |
| `test/cg_korpus` | 94 | asan_denetim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+88) |
| `test/check_korpus` | 2 | checker_diff, self_driver |
| `test/crossfile` | 1 | check_genis |
| `test/e4k` | 1 | e4k_bellek |
| `test/eszamanli` | 1 | eszamanli_kosum |
| `test/gorev_rho` | 1 | gorev_rho |
| `test/kaydirma` | 1 | sifir_bolme |
| `test/kullanici` | 85 | arm_smp_paralel, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3, bm_x86_ag_parca (+79) |
| `test/lex_korpus` | 3 | dizi_sinir_test, lexer_diff, self_driver |
| `test/moduller` | 3 | birim, checker_diff, modul_codegen |
| `test/moduller/f005/sag` | 91 | asan_denetim, birim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+85) |
| `test/moduller/f005/sol` | 91 | asan_denetim, birim, bm_x86_acilis_suresi, bm_x86_ag_arac, bm_x86_ag_iki, bm_x86_ag_l3 (+85) |
| `test/moduller/ic` | 3 | birim, checker_diff, modul_codegen |
| `test/moduller/ye2` | 3 | birim, checker_diff, modul_codegen |
| `test/olcum` | 2 | eszamanli_kosum, stdlib_check |
| `test/olu_bolge` | 1 | olu_bolge |
| `test/ornekler` | 141 | arm64_test, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+135) |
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
| `tests/qemu` | 119 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+113) |
| `tools/codex` | 2 | bm_x86_arac16, bm_x86_duzenle |
