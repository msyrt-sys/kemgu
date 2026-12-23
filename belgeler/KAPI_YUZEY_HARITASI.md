# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
U045 uyarı sayımı bu kapsam denetiminde ek bir ölçümdür.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `boot/efi` | 135 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+129) |
| `drivers/acilis` | 154 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+148) |
| `drivers/acpi` | 149 | alan_uyari, altin_cikti, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+143) |
| `drivers/ag` | 151 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+145) |
| `drivers/ahci` | 150 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+144) |
| `drivers/bellek` | 146 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+140) |
| `drivers/blok` | 152 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+146) |
| `drivers/disk` | 148 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+142) |
| `drivers/duzenle` | 126 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+120) |
| `drivers/ekran` | 163 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+157) |
| `drivers/elf` | 147 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+141) |
| `drivers/fs` | 153 | alan_uyari, altin_cikti, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+147) |
| `drivers/girdi` | 144 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+138) |
| `drivers/kripto` | 149 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+143) |
| `drivers/mavlink` | 148 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+142) |
| `drivers/nvme` | 150 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+144) |
| `drivers/ortak` | 163 | alan_uyari, altin_cikti, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+157) |
| `drivers/pci` | 149 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+143) |
| `drivers/ps2` | 149 | alan_uyari, altin_cikti, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+143) |
| `drivers/rpi` | 2 | rpi, u045_tavan |
| `drivers/ses` | 144 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+138) |
| `drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `drivers/smp` | 146 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+140) |
| `drivers/usb` | 151 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+145) |
| `drivers/uygulama` | 148 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+142) |
| `drivers/virtio` | 147 | altin_cikti, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+141) |
| `drivers/zaman` | 148 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+142) |
| `kütüphane` | 6 | alan_uyari, altin_cikti, altin_sonuc, birim, bozma_taramasi, u045_tavan |
| `runtime` | 155 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+149) |
| `runtime/kullanici/x86_64` | 118 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+112) |
| `runtime/mimari/arm64` | 60 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+54) |
| `runtime/mimari/arm64/kullanici` | 117 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+111) |
| `runtime/mimari/arm64/rpi` | 2 | rpi, u045_tavan |
| `runtime/mimari/x86_64` | 155 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+149) |
| `runtime/mimari/x86_64/kullanici` | 118 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+112) |
| `selfhost` | 214 | ag_kosum, alan_uyari, altin_cikti, altin_sonuc, arayuz, arm64_test (+208) |
| `stdlib` | 154 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+148) |
| `stdlib/kripto` | 151 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+145) |
| `stdlib/kripto/cekirdek` | 151 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+145) |
| `stdlib/temel` | 4 | check_kapisi, stdlib_check, stdlib_ithal, u045_tavan |
| `test` | 2 | drf_gorunurluk, u045_tavan |
| `test/ag` | 2 | ag_kosum, u045_tavan |
| `test/arayuz` | 3 | altin_cikti, arayuz, u045_tavan |
| `test/arayuz_tuketim` | 2 | birim, u045_tavan |
| `test/artimli` | 2 | artimli, u045_tavan |
| `test/asan_matris` | 3 | altin_cikti, asan_matris, u045_tavan |
| `test/bolme` | 2 | sifir_bolme, u045_tavan |
| `test/c_mirasi` | 2 | c_mirasi, u045_tavan |
| `test/cg_korpus` | 129 | altin_cikti, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+123) |
| `test/check_korpus` | 4 | altin_cikti, altin_sonuc, bozma_taramasi, codegen_bootstrap |
| `test/cli_korpus` | 2 | cli_kahin, u045_tavan |
| `test/crossfile` | 4 | altin_cikti, altin_sonuc, bozma_taramasi, u045_tavan |
| `test/e4k` | 2 | e4k_bellek, u045_tavan |
| `test/eszamanli` | 2 | eszamanli_kosum, u045_tavan |
| `test/gomulu_korpus` | 4 | altin_cikti, altin_sonuc, bozma_taramasi, u045_tavan |
| `test/gorev_rho` | 2 | gorev_rho, u045_tavan |
| `test/kaydirma` | 2 | sifir_bolme, u045_tavan |
| `test/kullanici` | 126 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+120) |
| `test/kullanici/parcalar` | 117 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+111) |
| `test/kullanici/tarayici` | 124 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+118) |
| `test/lex_korpus` | 4 | altin_cikti, dizi_sinir_test, lexer_diff, u045_tavan |
| `test/lsp_korpus/kemgu` | 2 | lsp_kahin, u045_tavan |
| `test/moduller` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/d988` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/f005/sag` | 128 | alan_uyari, altin_cikti, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+122) |
| `test/moduller/f005/sol` | 128 | alan_uyari, altin_cikti, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+122) |
| `test/moduller/ic` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/ye2` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/olcum` | 3 | eszamanli_kosum, stdlib_check, u045_tavan |
| `test/olu_bolge` | 2 | olu_bolge, u045_tavan |
| `test/ornekler` | 160 | altin_sonuc, arm64_test, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+154) |
| `test/ornekler/eski` | 2 | altin_cikti, u045_tavan |
| `test/parse_korpus` | 3 | altin_cikti, parser_diff, u045_tavan |
| `test/perf` | 4 | altin_sonuc, bolge_tembel, perf_bellek, u045_tavan |
| `test/rt_korpus` | 2 | rt_kahin, u045_tavan |
| `test/snapshots` | 4 | altin_cikti, asan_denetim, lambda_test, u045_tavan |
| `test/stdlib` | 7 | altin_cikti, belge_kapisi, kripto_check, kripto_kosum, stdlib_check, stdlib_ithal (+1) |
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
| `tests/drivers/virtio` | 2 | surucu_kosum, u045_tavan |
| `tests/editor/ornekler` | 2 | editor_gramer, u045_tavan |
| `tests/qemu` | 137 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+131) |
| `tests/qemu/uygulama` | 116 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+110) |
| `tools/codex` | 3 | bm_x86_arac16, bm_x86_duzenle, u045_tavan |
| `tools/linguist/samples/KEMGU` | 2 | editor_gramer, u045_tavan |
