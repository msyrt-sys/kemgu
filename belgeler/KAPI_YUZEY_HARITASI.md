# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
U045 uyarı sayımı bu kapsam denetiminde ek bir ölçümdür.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `boot/efi` | 138 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+132) |
| `drivers/acilis` | 164 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+158) |
| `drivers/acpi` | 157 | alan_uyari, altin_cikti, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+151) |
| `drivers/ag` | 161 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+155) |
| `drivers/ahci` | 160 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+154) |
| `drivers/bellek` | 154 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+148) |
| `drivers/blok` | 162 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+156) |
| `drivers/disk` | 158 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+152) |
| `drivers/duzenle` | 136 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+130) |
| `drivers/ekran` | 173 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+167) |
| `drivers/elf` | 155 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+149) |
| `drivers/fs` | 163 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+157) |
| `drivers/girdi` | 154 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+148) |
| `drivers/kripto` | 159 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+153) |
| `drivers/mavlink` | 158 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+152) |
| `drivers/nvme` | 160 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+154) |
| `drivers/ortak` | 173 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+167) |
| `drivers/pci` | 159 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+153) |
| `drivers/ps2` | 159 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+153) |
| `drivers/rpi` | 2 | rpi, u045_tavan |
| `drivers/ses` | 154 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+148) |
| `drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `drivers/smp` | 154 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+148) |
| `drivers/usb` | 161 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+155) |
| `drivers/uygulama` | 158 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+152) |
| `drivers/virtio` | 157 | altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+151) |
| `drivers/zaman` | 158 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+152) |
| `kütüphane` | 6 | alan_uyari, altin_cikti, altin_sonuc, birim, bozma_taramasi, u045_tavan |
| `runtime` | 163 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+157) |
| `runtime/kullanici/x86_64` | 128 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+122) |
| `runtime/mimari/arm64` | 60 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+54) |
| `runtime/mimari/arm64/kullanici` | 127 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+121) |
| `runtime/mimari/arm64/rpi` | 19 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+13) |
| `runtime/mimari/x86_64` | 163 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+157) |
| `runtime/mimari/x86_64/kullanici` | 128 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+122) |
| `selfhost` | 231 | ag_kosum, alan_uyari, altin_cikti, altin_sonuc, anotasyon, arayuz (+225) |
| `stdlib` | 164 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+158) |
| `stdlib/kripto` | 161 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+155) |
| `stdlib/kripto/cekirdek` | 161 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+155) |
| `stdlib/temel` | 4 | check_kapisi, stdlib_check, stdlib_ithal, u045_tavan |
| `test` | 2 | drf_gorunurluk, u045_tavan |
| `test/ag` | 2 | ag_kosum, u045_tavan |
| `test/arayuz` | 3 | altin_cikti, arayuz, u045_tavan |
| `test/arayuz_tuketim` | 2 | birim, u045_tavan |
| `test/artimli` | 2 | artimli, u045_tavan |
| `test/asan_matris` | 3 | altin_cikti, asan_matris, u045_tavan |
| `test/bolme` | 2 | sifir_bolme, u045_tavan |
| `test/c_mirasi` | 2 | c_mirasi, u045_tavan |
| `test/cg_korpus` | 141 | altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+135) |
| `test/check_korpus` | 4 | altin_cikti, altin_sonuc, bozma_taramasi, codegen_bootstrap |
| `test/cli_korpus` | 2 | cli_kahin, u045_tavan |
| `test/crossfile` | 4 | altin_cikti, altin_sonuc, bozma_taramasi, u045_tavan |
| `test/e4k` | 2 | e4k_bellek, u045_tavan |
| `test/eszamanli` | 2 | eszamanli_kosum, u045_tavan |
| `test/gomulu_korpus` | 4 | altin_cikti, altin_sonuc, bozma_taramasi, u045_tavan |
| `test/gorev_rho` | 2 | gorev_rho, u045_tavan |
| `test/kaydirma` | 2 | sifir_bolme, u045_tavan |
| `test/kullanici` | 136 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+130) |
| `test/kullanici/parcalar` | 127 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+121) |
| `test/kullanici/tarayici` | 134 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+128) |
| `test/lex_korpus` | 4 | altin_cikti, dizi_sinir_test, lexer_diff, u045_tavan |
| `test/lsp_korpus/kemgu` | 2 | lsp_kahin, u045_tavan |
| `test/moduller` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/d988` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/f005/sag` | 140 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+134) |
| `test/moduller/f005/sol` | 140 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+134) |
| `test/moduller/ic` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/ye2` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/olcum` | 3 | eszamanli_kosum, stdlib_check, u045_tavan |
| `test/olu_bolge` | 2 | olu_bolge, u045_tavan |
| `test/ornekler` | 172 | altin_sonuc, anotasyon, arm64_test, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+166) |
| `test/ornekler/eski` | 2 | altin_cikti, u045_tavan |
| `test/parse_korpus` | 3 | altin_cikti, parser_diff, u045_tavan |
| `test/perf` | 4 | altin_sonuc, bolge_tembel, perf_bellek, u045_tavan |
| `test/rt_korpus` | 2 | rt_kahin, u045_tavan |
| `test/snapshots` | 6 | altin_cikti, anotasyon, asan_denetim, esdeger, lambda_test, u045_tavan |
| `test/stdlib` | 7 | altin_cikti, belge_kapisi, kripto_check, kripto_kosum, stdlib_check, stdlib_ithal (+1) |
| `test/tahliye` | 3 | tahliye_dongu, tahliye_uret, u045_tavan |
| `test/tasma` | 19 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+13) |
| `test/vektor` | 2 | sifir_bolme, u045_tavan |
| `tests/drivers/acilis` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/acpi` | 5 | bm_x86_kapat, bm_x86_pci16, chatgpt_kopru, u045_tavan, x86_dsdt |
| `tests/drivers/ag` | 127 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+121) |
| `tests/drivers/ahci` | 3 | bm_x86_disk_hata, chatgpt_kopru, u045_tavan |
| `tests/drivers/bellek` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/blok` | 4 | bm_x86_disk, bm_x86_ramdisk, chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/d70` | 128 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+122) |
| `tests/drivers/disk` | 21 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+15) |
| `tests/drivers/ekran` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/ekran/veri` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/elf` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/elf/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/fs` | 22 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+16) |
| `tests/drivers/fs/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/girdi` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/gizli` | 127 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+121) |
| `tests/drivers/nvme` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/ortak` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/pci` | 3 | bm_x86_pci16, chatgpt_kopru, u045_tavan |
| `tests/drivers/ps2` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/rpi` | 2 | rpi, u045_tavan |
| `tests/drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/sinir` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/smp` | 3 | bm_x86_smp_kilit, chatgpt_kopru, u045_tavan |
| `tests/drivers/usb` | 22 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+16) |
| `tests/drivers/uygulama` | 20 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+14) |
| `tests/drivers/virtio` | 2 | surucu_kosum, u045_tavan |
| `tests/editor/ornekler` | 2 | editor_gramer, u045_tavan |
| `tests/qemu` | 140 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+134) |
| `tests/qemu/uygulama` | 126 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+120) |
| `tools/codex` | 3 | bm_x86_arac16, bm_x86_duzenle, u045_tavan |
| `tools/linguist/samples/KEMGU` | 2 | editor_gramer, u045_tavan |
