# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
U045 uyarı sayımı bu kapsam denetiminde ek bir ölçümdür.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `boot/efi` | 137 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+131) |
| `drivers/acilis` | 168 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+162) |
| `drivers/acpi` | 158 | alan_uyari, altin_cikti, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+152) |
| `drivers/ag` | 165 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+159) |
| `drivers/ahci` | 164 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+158) |
| `drivers/bellek` | 155 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+149) |
| `drivers/blok` | 166 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+160) |
| `drivers/disk` | 162 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+156) |
| `drivers/duzenle` | 139 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+133) |
| `drivers/ekran` | 178 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+172) |
| `drivers/elf` | 156 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+150) |
| `drivers/fs` | 167 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+161) |
| `drivers/girdi` | 158 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+152) |
| `drivers/kripto` | 163 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+157) |
| `drivers/mavlink` | 162 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+156) |
| `drivers/nvme` | 164 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+158) |
| `drivers/ortak` | 178 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+172) |
| `drivers/pci` | 163 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+157) |
| `drivers/ps2` | 163 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+157) |
| `drivers/rpi` | 2 | rpi, u045_tavan |
| `drivers/ses` | 158 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+152) |
| `drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `drivers/smp` | 155 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+149) |
| `drivers/usb` | 165 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+159) |
| `drivers/uygulama` | 162 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+156) |
| `drivers/virtio` | 161 | altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+155) |
| `drivers/zaman` | 162 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+156) |
| `kütüphane` | 7 | alan_uyari, altin_cikti, altin_sonuc, birim, bozma_taramasi, modul_cifti (+1) |
| `runtime` | 165 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+159) |
| `runtime/kullanici/x86_64` | 126 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+120) |
| `runtime/mimari/arm64` | 59 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+53) |
| `runtime/mimari/arm64/kullanici` | 125 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+119) |
| `runtime/mimari/arm64/rpi` | 20 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+14) |
| `runtime/mimari/x86_64` | 164 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+158) |
| `runtime/mimari/x86_64/kullanici` | 126 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+120) |
| `selfhost` | 231 | ag_kosum, alan_uyari, altin_cikti, altin_sonuc, anotasyon, arayuz (+225) |
| `stdlib` | 170 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+164) |
| `stdlib/kripto` | 166 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+160) |
| `stdlib/kripto/cekirdek` | 166 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+160) |
| `stdlib/temel` | 5 | check_kapisi, kitap, stdlib_check, stdlib_ithal, u045_tavan |
| `test` | 2 | drf_gorunurluk, u045_tavan |
| `test/ag` | 2 | ag_kosum, u045_tavan |
| `test/arayuz` | 3 | altin_cikti, arayuz, u045_tavan |
| `test/arayuz_tuketim` | 2 | birim, u045_tavan |
| `test/artimli` | 2 | artimli, u045_tavan |
| `test/asan_matris` | 3 | altin_cikti, asan_matris, u045_tavan |
| `test/birim_korpus/c96_001` | 2 | birim96, u045_tavan |
| `test/bolme` | 2 | sifir_bolme, u045_tavan |
| `test/c_mirasi` | 3 | c_mirasi, modul_cifti, u045_tavan |
| `test/cg_korpus` | 142 | altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+136) |
| `test/check_korpus` | 6 | altin_cikti, altin_sonuc, bozma_taramasi, codegen_bootstrap, kitap, modul_cifti |
| `test/cli_korpus` | 1 | cli_kahin |
| `test/crossfile` | 5 | altin_cikti, altin_sonuc, bozma_taramasi, modul_cifti, u045_tavan |
| `test/e4k` | 2 | e4k_bellek, u045_tavan |
| `test/eszamanli` | 2 | eszamanli_kosum, u045_tavan |
| `test/gomulu_korpus` | 5 | altin_cikti, altin_sonuc, bozma_taramasi, modul_cifti, u045_tavan |
| `test/gorev_rho` | 2 | gorev_rho, u045_tavan |
| `test/kaydirma` | 2 | sifir_bolme, u045_tavan |
| `test/kullanici` | 140 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+134) |
| `test/kullanici/kilavuz` | 2 | bm_x86_belge15, u045_tavan |
| `test/kullanici/parcalar` | 125 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+119) |
| `test/kullanici/tarayici` | 137 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+131) |
| `test/kural_korpus` | 2 | dil_tanimi, modul_cifti |
| `test/kural_korpus/alt` | 2 | dil_tanimi, modul_cifti |
| `test/lex_korpus` | 4 | altin_cikti, dizi_sinir_test, lexer_diff, u045_tavan |
| `test/lsp_korpus/kemgu` | 2 | lsp_kahin, u045_tavan |
| `test/moduller` | 5 | alan_uyari, altin_cikti, altin_sonuc, artimli, birim |
| `test/moduller/ad2` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/ad2/alt` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/d1067` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/d1069` | 5 | alan_uyari, altin_cikti, altin_sonuc, artimli, birim |
| `test/moduller/d1069/ic` | 5 | alan_uyari, altin_cikti, altin_sonuc, artimli, birim |
| `test/moduller/d1069/sag` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/d1069/sol` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/d988` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/f005/sag` | 141 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+135) |
| `test/moduller/f005/sol` | 141 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+135) |
| `test/moduller/ic` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/test/ornekler` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/ye2` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/olcum` | 3 | eszamanli_kosum, stdlib_check, u045_tavan |
| `test/olu_bolge` | 2 | olu_bolge, u045_tavan |
| `test/ornekler` | 179 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm64_test, arm_ag_yalitim (+173) |
| `test/ornekler/eski` | 2 | altin_cikti, u045_tavan |
| `test/ornekler/programlar` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/betik` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/depo` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/desen` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/fark` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/http` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/isin` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/json` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/markdown` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/oyun` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/sanal` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/satranc` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/sikistir` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/tablo` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/takvim` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/zaman` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/parse_korpus` | 3 | altin_cikti, parser_diff, u045_tavan |
| `test/perf` | 4 | altin_sonuc, bolge_tembel, perf_bellek, u045_tavan |
| `test/rt_korpus` | 2 | rt_kahin, u045_tavan |
| `test/snapshots` | 7 | altin_cikti, anotasyon, asan_denetim, esdeger, lambda_test, modul_cifti (+1) |
| `test/stdlib` | 9 | altin_cikti, belge_kapisi, imza_tara, kripto_check, kripto_kosum, modul_cifti (+3) |
| `test/tahliye` | 3 | tahliye_dongu, tahliye_uret, u045_tavan |
| `test/tasma` | 19 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+13) |
| `test/vektor` | 2 | sifir_bolme, u045_tavan |
| `tests/drivers/acilis` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/acpi` | 5 | bm_x86_kapat, bm_x86_pci16, chatgpt_kopru, u045_tavan, x86_dsdt |
| `tests/drivers/ag` | 126 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+120) |
| `tests/drivers/ahci` | 3 | bm_x86_disk_hata, chatgpt_kopru, u045_tavan |
| `tests/drivers/bellek` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/blok` | 4 | bm_x86_disk, bm_x86_ramdisk, chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/d70` | 127 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+121) |
| `tests/drivers/dalga99` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/disk` | 30 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+24) |
| `tests/drivers/ekran` | 21 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+15) |
| `tests/drivers/ekran/veri` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/elf` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/elf/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/fs` | 22 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+16) |
| `tests/drivers/fs/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/girdi` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/gizli` | 126 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+120) |
| `tests/drivers/nvme` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/ortak` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/pci` | 3 | bm_x86_pci16, chatgpt_kopru, u045_tavan |
| `tests/drivers/ps2` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/rpi` | 2 | rpi, u045_tavan |
| `tests/drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/sinir` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/smp` | 3 | bm_x86_smp_kilit, chatgpt_kopru, u045_tavan |
| `tests/drivers/uart` | 8 | ekran100, gop_tam_hd, kilavuz, kurulum_qemu, ortak_kur, u045_tavan (+2) |
| `tests/drivers/usb` | 22 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+16) |
| `tests/drivers/uygulama` | 20 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+14) |
| `tests/drivers/virtio` | 2 | surucu_kosum, u045_tavan |
| `tests/editor/ornekler` | 2 | editor_gramer, u045_tavan |
| `tests/qemu` | 147 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+141) |
| `tests/qemu/uygulama` | 124 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+118) |
| `tests/stdlib` | 4 | dil_tanimi, kitap, modul_cifti, u045_tavan |
| `tests/stdlib/ek` | 2 | kitap, u045_tavan |
| `tools/codex` | 3 | bm_x86_arac16, bm_x86_duzenle, u045_tavan |
| `tools/linguist/samples/KEMGU` | 2 | editor_gramer, u045_tavan |

## Bağımsız takımlar

Seçici, `test_tumu` kapılarını ve `kapi_secili_ek` altında kayıtlı istisnaları kullanır.
Ortak önkoşullar her ilgili satırda sayılır.
İstisnaların gerekçeleri [kayıt listesinde](../test/olcum/kapi_disarida.tsv) yer alır.

| takım | kapı | dalga hedefi |
|---|---:|---:|
| test_tumu | 297 | 0 |
| test_surucu_genis | 447 | 280 |
| test_dayaniklilik | 11 | 8 |
| Gerekçeli istisna | 104 | 11 |
