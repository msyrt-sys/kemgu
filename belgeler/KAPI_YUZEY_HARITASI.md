# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
U045 uyarı sayımı bu kapsam denetiminde ek bir ölçümdür.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `boot/efi` | 128 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+122) |
| `drivers/acilis` | 149 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+143) |
| `drivers/acpi` | 142 | alan_uyari, altin_cikti, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+136) |
| `drivers/ag` | 146 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+140) |
| `drivers/ahci` | 145 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+139) |
| `drivers/bellek` | 139 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+133) |
| `drivers/blok` | 147 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+141) |
| `drivers/disk` | 143 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+137) |
| `drivers/duzenle` | 121 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+115) |
| `drivers/ekran` | 158 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+152) |
| `drivers/elf` | 140 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+134) |
| `drivers/fs` | 148 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+142) |
| `drivers/girdi` | 139 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+133) |
| `drivers/kripto` | 144 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+138) |
| `drivers/mavlink` | 143 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+137) |
| `drivers/nvme` | 145 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+139) |
| `drivers/ortak` | 158 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+152) |
| `drivers/pci` | 144 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+138) |
| `drivers/ps2` | 144 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+138) |
| `drivers/rpi` | 2 | rpi, u045_tavan |
| `drivers/ses` | 139 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+133) |
| `drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `drivers/smp` | 139 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+133) |
| `drivers/usb` | 146 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+140) |
| `drivers/uygulama` | 143 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+137) |
| `drivers/virtio` | 142 | altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+136) |
| `drivers/zaman` | 143 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+137) |
| `kütüphane` | 6 | alan_uyari, altin_cikti, altin_sonuc, birim, bozma_taramasi, u045_tavan |
| `runtime` | 148 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+142) |
| `runtime/kullanici/x86_64` | 113 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+107) |
| `runtime/mimari/arm64` | 55 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+49) |
| `runtime/mimari/arm64/kullanici` | 112 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+106) |
| `runtime/mimari/arm64/rpi` | 19 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+13) |
| `runtime/mimari/x86_64` | 148 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+142) |
| `runtime/mimari/x86_64/kullanici` | 113 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+107) |
| `selfhost` | 211 | ag_kosum, alan_uyari, altin_cikti, altin_sonuc, anotasyon, arayuz (+205) |
| `stdlib` | 149 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+143) |
| `stdlib/kripto` | 146 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+140) |
| `stdlib/kripto/cekirdek` | 146 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+140) |
| `stdlib/temel` | 4 | check_kapisi, stdlib_check, stdlib_ithal, u045_tavan |
| `test` | 2 | drf_gorunurluk, u045_tavan |
| `test/ag` | 2 | ag_kosum, u045_tavan |
| `test/arayuz` | 3 | altin_cikti, arayuz, u045_tavan |
| `test/arayuz_tuketim` | 2 | birim, u045_tavan |
| `test/artimli` | 2 | artimli, u045_tavan |
| `test/asan_matris` | 3 | altin_cikti, asan_matris, u045_tavan |
| `test/bolme` | 2 | sifir_bolme, u045_tavan |
| `test/c_mirasi` | 2 | c_mirasi, u045_tavan |
| `test/cg_korpus` | 126 | altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+120) |
| `test/check_korpus` | 4 | altin_cikti, altin_sonuc, bozma_taramasi, codegen_bootstrap |
| `test/cli_korpus` | 2 | cli_kahin, u045_tavan |
| `test/crossfile` | 4 | altin_cikti, altin_sonuc, bozma_taramasi, u045_tavan |
| `test/e4k` | 2 | e4k_bellek, u045_tavan |
| `test/eszamanli` | 2 | eszamanli_kosum, u045_tavan |
| `test/gomulu_korpus` | 4 | altin_cikti, altin_sonuc, bozma_taramasi, u045_tavan |
| `test/gorev_rho` | 2 | gorev_rho, u045_tavan |
| `test/kaydirma` | 2 | sifir_bolme, u045_tavan |
| `test/kullanici` | 121 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+115) |
| `test/kullanici/parcalar` | 112 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+106) |
| `test/kullanici/tarayici` | 119 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+113) |
| `test/lex_korpus` | 4 | altin_cikti, dizi_sinir_test, lexer_diff, u045_tavan |
| `test/lsp_korpus/kemgu` | 2 | lsp_kahin, u045_tavan |
| `test/moduller` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/d988` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/f005/sag` | 125 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+119) |
| `test/moduller/f005/sol` | 125 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+119) |
| `test/moduller/ic` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/ye2` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/olcum` | 3 | eszamanli_kosum, stdlib_check, u045_tavan |
| `test/olu_bolge` | 2 | olu_bolge, u045_tavan |
| `test/ornekler` | 155 | altin_sonuc, anotasyon, arm64_test, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+149) |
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
| `tests/drivers/ag` | 112 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+106) |
| `tests/drivers/ahci` | 3 | bm_x86_disk_hata, chatgpt_kopru, u045_tavan |
| `tests/drivers/bellek` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/blok` | 4 | bm_x86_disk, bm_x86_ramdisk, chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/d70` | 113 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+107) |
| `tests/drivers/disk` | 21 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+15) |
| `tests/drivers/ekran` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/ekran/veri` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/elf` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/elf/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/fs` | 22 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+16) |
| `tests/drivers/fs/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/girdi` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/gizli` | 112 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+106) |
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
| `tests/qemu` | 130 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+124) |
| `tests/qemu/uygulama` | 111 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+105) |
| `tools/codex` | 3 | bm_x86_arac16, bm_x86_duzenle, u045_tavan |
| `tools/linguist/samples/KEMGU` | 2 | editor_gramer, u045_tavan |

## Bağımsız takımlar

Seçici yalnız `test_tumu` kapılarını kullanır. Ortak önkoşullar her ilgili satırda sayılır.
İstisnaların gerekçeleri [kayıt listesinde](../test/olcum/kapi_disarida.tsv) yer alır.

| takım | kapı | dalga hedefi |
|---|---:|---:|
| test_tumu | 272 | 0 |
| test_surucu_genis | 437 | 280 |
| test_dayaniklilik | 9 | 8 |
| Gerekçeli istisna | 103 | 11 |
