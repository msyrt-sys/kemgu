# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
U045 uyarı sayımı bu kapsam denetiminde ek bir ölçümdür.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `boot/efi` | 163 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_bosta106 (+157) |
| `drivers/acilis` | 197 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+191) |
| `drivers/acpi` | 185 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, arayuz (+179) |
| `drivers/ag` | 195 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+189) |
| `drivers/ahci` | 193 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+187) |
| `drivers/bellek` | 182 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+176) |
| `drivers/blok` | 196 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+190) |
| `drivers/disk` | 192 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+186) |
| `drivers/duzenle` | 165 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+159) |
| `drivers/ekran` | 212 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+206) |
| `drivers/elf` | 182 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+176) |
| `drivers/fs` | 198 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+192) |
| `drivers/girdi` | 186 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+180) |
| `drivers/kripto` | 193 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+187) |
| `drivers/mavlink` | 192 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+186) |
| `drivers/nvme` | 193 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+187) |
| `drivers/ortak` | 209 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+203) |
| `drivers/pci` | 192 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+186) |
| `drivers/ps2` | 194 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+188) |
| `drivers/rpi` | 2 | rpi, u045_tavan |
| `drivers/ses` | 185 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+179) |
| `drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `drivers/smp` | 181 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+175) |
| `drivers/usb` | 194 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+188) |
| `drivers/uygulama` | 192 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+186) |
| `drivers/virtio` | 188 | ag104, ag105, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim (+182) |
| `drivers/zaman` | 192 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+186) |
| `kütüphane` | 8 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, bozma_taramasi (+2) |
| `runtime` | 194 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+188) |
| `runtime/kullanici/arm64` | 71 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+65) |
| `runtime/kullanici/arm64/parcalar` | 71 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+65) |
| `runtime/kullanici/ortak` | 152 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+146) |
| `runtime/kullanici/x86_64` | 152 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+146) |
| `runtime/kullanici/x86_64/parcalar` | 71 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+65) |
| `runtime/mimari/arm64` | 86 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+80) |
| `runtime/mimari/arm64/kullanici` | 151 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+145) |
| `runtime/mimari/arm64/rpi` | 47 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+41) |
| `runtime/mimari/x86_64` | 191 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+185) |
| `runtime/mimari/x86_64/kullanici` | 152 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+146) |
| `selfhost` | 270 | ag104, ag105, ag_kosum, alan_uyari, altin_cikti, altin_sonuc (+264) |
| `stdlib` | 204 | ag104, ag105, ag_kosum, altin_sonuc, anotasyon, arm_ag_yalitim (+198) |
| `stdlib/kripto` | 198 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+192) |
| `stdlib/kripto/cekirdek` | 198 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+192) |
| `stdlib/temel` | 172 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+166) |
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
| `test/cg_korpus` | 170 | ag104, ag105, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim (+164) |
| `test/check_korpus` | 6 | altin_cikti, altin_sonuc, bozma_taramasi, codegen_bootstrap, kitap, modul_cifti |
| `test/cli_korpus` | 1 | cli_kahin |
| `test/crossfile` | 5 | altin_cikti, altin_sonuc, bozma_taramasi, modul_cifti, u045_tavan |
| `test/dilsinama110` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/e4k` | 2 | e4k_bellek, u045_tavan |
| `test/eszamanli` | 2 | eszamanli_kosum, u045_tavan |
| `test/gomulu_korpus` | 5 | altin_cikti, altin_sonuc, bozma_taramasi, modul_cifti, u045_tavan |
| `test/gorev_rho` | 2 | gorev_rho, u045_tavan |
| `test/kaydirma` | 2 | sifir_bolme, u045_tavan |
| `test/kullanici` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/kullanici/kilavuz` | 2 | bm_x86_belge15, u045_tavan |
| `test/kullanici/parcalar` | 151 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+145) |
| `test/kullanici/tarayici` | 163 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+157) |
| `test/kural_korpus` | 2 | dil_tanimi, modul_cifti |
| `test/kural_korpus/alt` | 2 | dil_tanimi, modul_cifti |
| `test/lex_korpus` | 4 | altin_cikti, dizi_sinir_test, lexer_diff, u045_tavan |
| `test/lsp_korpus/kemgu` | 2 | lsp_kahin, u045_tavan |
| `test/moduller` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, artimli, birim |
| `test/moduller/ad2` | 5 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim |
| `test/moduller/ad2/alt` | 5 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim |
| `test/moduller/d1067` | 5 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim |
| `test/moduller/d1069` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, artimli, birim |
| `test/moduller/d1069/ic` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, artimli, birim |
| `test/moduller/d1069/sag` | 5 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim |
| `test/moduller/d1069/sol` | 5 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim |
| `test/moduller/d1073` | 5 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim |
| `test/moduller/d1073/alt` | 5 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim |
| `test/moduller/d1210_dizin` | 5 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim |
| `test/moduller/d988` | 5 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim |
| `test/moduller/f005/sag` | 169 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+163) |
| `test/moduller/f005/sol` | 169 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+163) |
| `test/moduller/ic` | 5 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim |
| `test/moduller/test/ornekler` | 5 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim |
| `test/moduller/ye2` | 5 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim |
| `test/olcum` | 4 | eszamanli_kosum, stdlib_check, u045_tavan, x86_surucu_ssh |
| `test/olu_bolge` | 2 | olu_bolge, u045_tavan |
| `test/ornekler` | 207 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+201) |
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
| `test/programlar110` | 4 | dil_tanimi, kitap, olcum112, u045_tavan |
| `test/rt_korpus` | 2 | rt_kahin, u045_tavan |
| `test/snapshots` | 7 | altin_cikti, anotasyon, asan_denetim, esdeger, lambda_test, modul_cifti (+1) |
| `test/stdlib` | 10 | altin_cikti, belge_kapisi, imza_tara, kripto_check, kripto_kosum, modul_cifti (+4) |
| `test/stdlib/dalga110` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/tahliye` | 3 | tahliye_dongu, tahliye_uret, u045_tavan |
| `test/tasma` | 45 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+39) |
| `test/tutamac` | 2 | tutamac, u045_tavan |
| `test/uretken_acik` | 2 | u045_tavan, uretken |
| `test/vektor` | 2 | sifir_bolme, u045_tavan |
| `tests/drivers/acilis` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/acpi` | 5 | bm_x86_kapat, bm_x86_pci16, chatgpt_kopru, u045_tavan, x86_dsdt |
| `tests/drivers/ag` | 154 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+148) |
| `tests/drivers/ahci` | 3 | bm_x86_disk_hata, chatgpt_kopru, u045_tavan |
| `tests/drivers/bellek` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/blok` | 4 | bm_x86_disk, bm_x86_ramdisk, chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/d70` | 155 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+149) |
| `tests/drivers/dalga99` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/disk` | 58 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+52) |
| `tests/drivers/ekran` | 47 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+41) |
| `tests/drivers/ekran/veri` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/elf` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/elf/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/fs` | 48 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+42) |
| `tests/drivers/fs/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/girdi` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/gizli` | 154 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+148) |
| `tests/drivers/nvme` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/ortak` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/pci` | 3 | bm_x86_pci16, chatgpt_kopru, u045_tavan |
| `tests/drivers/ps2` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/rpi` | 2 | rpi, u045_tavan |
| `tests/drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/sinir` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/smp` | 3 | bm_x86_smp_kilit, chatgpt_kopru, u045_tavan |
| `tests/drivers/uart` | 34 | ag104, ag105, arm_bosta106, arm_http111, arm_kaynak_omru, arm_kesme111 (+28) |
| `tests/drivers/usb` | 48 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+42) |
| `tests/drivers/uygulama` | 46 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+40) |
| `tests/drivers/virtio` | 2 | surucu_kosum, u045_tavan |
| `tests/editor/ornekler` | 2 | editor_gramer, u045_tavan |
| `tests/qemu` | 174 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_bosta106 (+168) |
| `tests/qemu/uygulama` | 150 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+144) |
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
| test_tumu | 358 | 0 |
| test_surucu_genis | 441 | 287 |
| test_dayaniklilik | 40 | 10 |
| Gerekçeli istisna | 94 | 2 |
