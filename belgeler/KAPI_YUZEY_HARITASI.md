# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
U045 uyarı sayımı bu kapsam denetiminde ek bir ölçümdür.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `boot/efi` | 133 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+127) |
| `drivers/acilis` | 160 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+154) |
| `drivers/acpi` | 151 | alan_uyari, altin_cikti, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+145) |
| `drivers/ag` | 157 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+151) |
| `drivers/ahci` | 156 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+150) |
| `drivers/bellek` | 148 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+142) |
| `drivers/blok` | 158 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+152) |
| `drivers/disk` | 154 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+148) |
| `drivers/duzenle` | 132 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+126) |
| `drivers/ekran` | 170 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+164) |
| `drivers/elf` | 149 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+143) |
| `drivers/fs` | 159 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+153) |
| `drivers/girdi` | 150 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+144) |
| `drivers/kripto` | 155 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+149) |
| `drivers/mavlink` | 154 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+148) |
| `drivers/nvme` | 156 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+150) |
| `drivers/ortak` | 170 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+164) |
| `drivers/pci` | 155 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+149) |
| `drivers/ps2` | 155 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+149) |
| `drivers/rpi` | 2 | rpi, u045_tavan |
| `drivers/ses` | 150 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+144) |
| `drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `drivers/smp` | 148 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+142) |
| `drivers/usb` | 157 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+151) |
| `drivers/uygulama` | 154 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+148) |
| `drivers/virtio` | 153 | altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+147) |
| `drivers/zaman` | 154 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+148) |
| `kütüphane` | 6 | alan_uyari, altin_cikti, altin_sonuc, birim, bozma_taramasi, u045_tavan |
| `runtime` | 158 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+152) |
| `runtime/kullanici/x86_64` | 119 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+113) |
| `runtime/mimari/arm64` | 59 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+53) |
| `runtime/mimari/arm64/kullanici` | 118 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+112) |
| `runtime/mimari/arm64/rpi` | 20 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+14) |
| `runtime/mimari/x86_64` | 157 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+151) |
| `runtime/mimari/x86_64/kullanici` | 119 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+113) |
| `selfhost` | 223 | ag_kosum, alan_uyari, altin_cikti, altin_sonuc, anotasyon, arayuz (+217) |
| `stdlib` | 162 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+156) |
| `stdlib/kripto` | 158 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+152) |
| `stdlib/kripto/cekirdek` | 158 | altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+152) |
| `stdlib/temel` | 5 | check_kapisi, kitap, stdlib_check, stdlib_ithal, u045_tavan |
| `test` | 2 | drf_gorunurluk, u045_tavan |
| `test/ag` | 2 | ag_kosum, u045_tavan |
| `test/arayuz` | 3 | altin_cikti, arayuz, u045_tavan |
| `test/arayuz_tuketim` | 2 | birim, u045_tavan |
| `test/artimli` | 2 | artimli, u045_tavan |
| `test/asan_matris` | 3 | altin_cikti, asan_matris, u045_tavan |
| `test/birim_korpus/c96_001` | 2 | birim96, u045_tavan |
| `test/bolme` | 2 | sifir_bolme, u045_tavan |
| `test/c_mirasi` | 2 | c_mirasi, u045_tavan |
| `test/cg_korpus` | 134 | altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+128) |
| `test/check_korpus` | 5 | altin_cikti, altin_sonuc, bozma_taramasi, codegen_bootstrap, kitap |
| `test/cli_korpus` | 2 | cli_kahin, u045_tavan |
| `test/crossfile` | 4 | altin_cikti, altin_sonuc, bozma_taramasi, u045_tavan |
| `test/e4k` | 2 | e4k_bellek, u045_tavan |
| `test/eszamanli` | 2 | eszamanli_kosum, u045_tavan |
| `test/gomulu_korpus` | 4 | altin_cikti, altin_sonuc, bozma_taramasi, u045_tavan |
| `test/gorev_rho` | 2 | gorev_rho, u045_tavan |
| `test/kaydirma` | 2 | sifir_bolme, u045_tavan |
| `test/kullanici` | 133 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+127) |
| `test/kullanici/kilavuz` | 2 | bm_x86_belge15, u045_tavan |
| `test/kullanici/parcalar` | 118 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+112) |
| `test/kullanici/tarayici` | 130 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+124) |
| `test/kural_korpus` | 1 | dil_tanimi |
| `test/kural_korpus/alt` | 1 | dil_tanimi |
| `test/lex_korpus` | 4 | altin_cikti, dizi_sinir_test, lexer_diff, u045_tavan |
| `test/lsp_korpus/kemgu` | 2 | lsp_kahin, u045_tavan |
| `test/moduller` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/ad2` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/ad2/alt` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/d988` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/f005/sag` | 133 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+127) |
| `test/moduller/f005/sol` | 133 | alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+127) |
| `test/moduller/ic` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/ye2` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/olcum` | 3 | eszamanli_kosum, stdlib_check, u045_tavan |
| `test/olu_bolge` | 2 | olu_bolge, u045_tavan |
| `test/ornekler` | 167 | altin_sonuc, anotasyon, arm64_test, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+161) |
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
| `test/snapshots` | 6 | altin_cikti, anotasyon, asan_denetim, esdeger, lambda_test, u045_tavan |
| `test/stdlib` | 8 | altin_cikti, belge_kapisi, imza_tara, kripto_check, kripto_kosum, stdlib_check (+2) |
| `test/tahliye` | 3 | tahliye_dongu, tahliye_uret, u045_tavan |
| `test/tasma` | 19 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+13) |
| `test/vektor` | 2 | sifir_bolme, u045_tavan |
| `tests/drivers/acilis` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/acpi` | 5 | bm_x86_kapat, bm_x86_pci16, chatgpt_kopru, u045_tavan, x86_dsdt |
| `tests/drivers/ag` | 119 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+113) |
| `tests/drivers/ahci` | 3 | bm_x86_disk_hata, chatgpt_kopru, u045_tavan |
| `tests/drivers/bellek` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/blok` | 4 | bm_x86_disk, bm_x86_ramdisk, chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/d70` | 120 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+114) |
| `tests/drivers/dalga99` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/disk` | 26 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+20) |
| `tests/drivers/ekran` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/ekran/veri` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/elf` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/elf/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/fs` | 22 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+16) |
| `tests/drivers/fs/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/girdi` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/gizli` | 119 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+113) |
| `tests/drivers/nvme` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/ortak` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/pci` | 3 | bm_x86_pci16, chatgpt_kopru, u045_tavan |
| `tests/drivers/ps2` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/rpi` | 2 | rpi, u045_tavan |
| `tests/drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/sinir` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/smp` | 3 | bm_x86_smp_kilit, chatgpt_kopru, u045_tavan |
| `tests/drivers/uart` | 5 | gop_tam_hd, kilavuz, kurulum_qemu, ortak_kur, u045_tavan |
| `tests/drivers/usb` | 22 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+16) |
| `tests/drivers/uygulama` | 20 | arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd, arm_fd_yalitim (+14) |
| `tests/drivers/virtio` | 2 | surucu_kosum, u045_tavan |
| `tests/editor/ornekler` | 2 | editor_gramer, u045_tavan |
| `tests/qemu` | 140 | altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+134) |
| `tests/qemu/uygulama` | 117 | arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk, arm_fd (+111) |
| `tests/stdlib` | 3 | dil_tanimi, kitap, u045_tavan |
| `tests/stdlib/ek` | 2 | kitap, u045_tavan |
| `tools/codex` | 3 | bm_x86_arac16, bm_x86_duzenle, u045_tavan |
| `tools/linguist/samples/KEMGU` | 2 | editor_gramer, u045_tavan |

## Bağımsız takımlar

Seçici, `test_tumu` kapılarını ve `kapi_secili_ek` altında kayıtlı istisnaları kullanır.
Ortak önkoşullar her ilgili satırda sayılır.
İstisnaların gerekçeleri [kayıt listesinde](../test/olcum/kapi_disarida.tsv) yer alır.

| takım | kapı | dalga hedefi |
|---|---:|---:|
| test_tumu | 288 | 0 |
| test_surucu_genis | 441 | 280 |
| test_dayaniklilik | 10 | 8 |
| Gerekçeli istisna | 104 | 11 |
