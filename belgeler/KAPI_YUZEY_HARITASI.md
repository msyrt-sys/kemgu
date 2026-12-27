# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
U045 uyarı sayımı bu kapsam denetiminde ek bir ölçümdür.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `boot/efi` | 150 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_fat32 (+144) |
| `drivers/acilis` | 180 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+174) |
| `drivers/acpi` | 170 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, arm_ag_yalitim (+164) |
| `drivers/ag` | 178 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+172) |
| `drivers/ahci` | 176 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+170) |
| `drivers/bellek` | 168 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+162) |
| `drivers/blok` | 179 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+173) |
| `drivers/disk` | 175 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+169) |
| `drivers/duzenle` | 151 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+145) |
| `drivers/ekran` | 191 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+185) |
| `drivers/elf` | 168 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+162) |
| `drivers/fs` | 180 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+174) |
| `drivers/girdi` | 171 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+165) |
| `drivers/kripto` | 176 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+170) |
| `drivers/mavlink` | 175 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+169) |
| `drivers/nvme` | 176 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+170) |
| `drivers/ortak` | 190 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+184) |
| `drivers/pci` | 175 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+169) |
| `drivers/ps2` | 176 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+170) |
| `drivers/rpi` | 2 | rpi, u045_tavan |
| `drivers/ses` | 170 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+164) |
| `drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `drivers/smp` | 167 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+161) |
| `drivers/usb` | 177 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+171) |
| `drivers/uygulama` | 175 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+169) |
| `drivers/virtio` | 173 | ag104, ag105, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim (+167) |
| `drivers/zaman` | 175 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+169) |
| `kütüphane` | 7 | alan_uyari, altin_cikti, altin_sonuc, birim, bozma_taramasi, modul_cifti (+1) |
| `runtime` | 177 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+171) |
| `runtime/kullanici/arm64` | 58 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk (+52) |
| `runtime/kullanici/arm64/parcalar` | 58 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk (+52) |
| `runtime/kullanici/ortak` | 138 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+132) |
| `runtime/kullanici/x86_64` | 138 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+132) |
| `runtime/kullanici/x86_64/parcalar` | 58 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk (+52) |
| `runtime/mimari/arm64` | 71 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+65) |
| `runtime/mimari/arm64/kullanici` | 137 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+131) |
| `runtime/mimari/arm64/rpi` | 33 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk (+27) |
| `runtime/mimari/x86_64` | 176 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+170) |
| `runtime/mimari/x86_64/kullanici` | 138 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+132) |
| `selfhost` | 245 | ag104, ag105, ag_kosum, alan_uyari, altin_cikti, altin_sonuc (+239) |
| `stdlib` | 184 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+178) |
| `stdlib/kripto` | 179 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+173) |
| `stdlib/kripto/cekirdek` | 179 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+173) |
| `stdlib/temel` | 5 | check_kapisi, kitap, stdlib_check, stdlib_ithal, u045_tavan |
| `test` | 2 | drf_gorunurluk, u045_tavan |
| `test/ag` | 2 | ag_kosum, u045_tavan |
| `test/arayuz` | 3 | altin_cikti, arayuz, u045_tavan |
| `test/arayuz_tuketim` | 2 | birim, u045_tavan |
| `test/artimli` | 2 | artimli, u045_tavan |
| `test/asan_matris` | 3 | altin_cikti, asan_matris, u045_tavan |
| `test/bellek_bitti` | 2 | bellek_bitti, u045_tavan |
| `test/birim_korpus/c96_001` | 2 | birim96, u045_tavan |
| `test/bolme` | 2 | sifir_bolme, u045_tavan |
| `test/c_mirasi` | 3 | c_mirasi, modul_cifti, u045_tavan |
| `test/cg_korpus` | 154 | ag104, ag105, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim (+148) |
| `test/check_korpus` | 6 | altin_cikti, altin_sonuc, bozma_taramasi, codegen_bootstrap, kitap, modul_cifti |
| `test/cli_korpus` | 1 | cli_kahin |
| `test/crossfile` | 5 | altin_cikti, altin_sonuc, bozma_taramasi, modul_cifti, u045_tavan |
| `test/e4k` | 2 | e4k_bellek, u045_tavan |
| `test/eszamanli` | 2 | eszamanli_kosum, u045_tavan |
| `test/gomulu_korpus` | 5 | altin_cikti, altin_sonuc, bozma_taramasi, modul_cifti, u045_tavan |
| `test/gorev_rho` | 2 | gorev_rho, u045_tavan |
| `test/kaydirma` | 2 | sifir_bolme, u045_tavan |
| `test/kullanici` | 152 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+146) |
| `test/kullanici/kilavuz` | 2 | bm_x86_belge15, u045_tavan |
| `test/kullanici/parcalar` | 137 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+131) |
| `test/kullanici/tarayici` | 149 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+143) |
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
| `test/moduller/d1073` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/d1073/alt` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/d988` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/f005/sag` | 153 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+147) |
| `test/moduller/f005/sol` | 153 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+147) |
| `test/moduller/ic` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/test/ornekler` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/ye2` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/olcum` | 3 | eszamanli_kosum, stdlib_check, u045_tavan |
| `test/olu_bolge` | 2 | olu_bolge, u045_tavan |
| `test/ornekler` | 191 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+185) |
| `test/ornekler/eski` | 2 | altin_cikti, u045_tavan |
| `test/ornekler/programlar` | 4 | dil_tanimi, kitap, u045_tavan, yigin_geri |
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
| `test/ornekler/programlar/sikistir` | 4 | dil_tanimi, kitap, u045_tavan, yigin_geri |
| `test/ornekler/programlar/tablo` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/takvim` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/ornekler/programlar/zaman` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/parse_korpus` | 3 | altin_cikti, parser_diff, u045_tavan |
| `test/perf` | 4 | altin_sonuc, bolge_tembel, perf_bellek, u045_tavan |
| `test/rt_korpus` | 2 | rt_kahin, u045_tavan |
| `test/snapshots` | 7 | altin_cikti, anotasyon, asan_denetim, esdeger, lambda_test, modul_cifti (+1) |
| `test/stdlib` | 9 | altin_cikti, belge_kapisi, imza_tara, kripto_check, kripto_kosum, modul_cifti (+3) |
| `test/tahliye` | 3 | tahliye_dongu, tahliye_uret, u045_tavan |
| `test/tasma` | 32 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk (+26) |
| `test/vektor` | 2 | sifir_bolme, u045_tavan |
| `tests/drivers/acilis` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/acpi` | 5 | bm_x86_kapat, bm_x86_pci16, chatgpt_kopru, u045_tavan, x86_dsdt |
| `tests/drivers/ag` | 138 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+132) |
| `tests/drivers/ahci` | 3 | bm_x86_disk_hata, chatgpt_kopru, u045_tavan |
| `tests/drivers/bellek` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/blok` | 4 | bm_x86_disk, bm_x86_ramdisk, chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/d70` | 139 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+133) |
| `tests/drivers/dalga99` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/disk` | 43 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk (+37) |
| `tests/drivers/ekran` | 34 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk (+28) |
| `tests/drivers/ekran/veri` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/elf` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/elf/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/fs` | 35 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk (+29) |
| `tests/drivers/fs/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/girdi` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/gizli` | 138 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+132) |
| `tests/drivers/nvme` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/ortak` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/pci` | 3 | bm_x86_pci16, chatgpt_kopru, u045_tavan |
| `tests/drivers/ps2` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/rpi` | 2 | rpi, u045_tavan |
| `tests/drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/sinir` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/smp` | 3 | bm_x86_smp_kilit, chatgpt_kopru, u045_tavan |
| `tests/drivers/uart` | 20 | ag104, ag105, arm_masa102, arm_masa103, arm_masa_eslik, arm_oturum104 (+14) |
| `tests/drivers/usb` | 35 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk (+29) |
| `tests/drivers/uygulama` | 33 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk (+27) |
| `tests/drivers/virtio` | 2 | surucu_kosum, u045_tavan |
| `tests/editor/ornekler` | 2 | editor_gramer, u045_tavan |
| `tests/qemu` | 159 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_fat32 (+153) |
| `tests/qemu/uygulama` | 136 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+130) |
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
| test_tumu | 312 | 0 |
| test_surucu_genis | 452 | 280 |
| test_dayaniklilik | 13 | 8 |
| Gerekçeli istisna | 103 | 11 |
