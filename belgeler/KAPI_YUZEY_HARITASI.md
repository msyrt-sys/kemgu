# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
U045 uyarı sayımı bu kapsam denetiminde ek bir ölçümdür.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `boot/efi` | 171 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_bosta106 (+165) |
| `docs/drivers/codex121` | 2 | oneri121, u045_tavan |
| `docs/drivers/codex123` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `drivers/acilis` | 210 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+204) |
| `drivers/acpi` | 198 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, arayuz (+192) |
| `drivers/ag` | 212 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+206) |
| `drivers/ahci` | 209 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+203) |
| `drivers/bellek` | 196 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+190) |
| `drivers/blok` | 212 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+206) |
| `drivers/disk` | 208 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+202) |
| `drivers/duzenle` | 180 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+174) |
| `drivers/ekran` | 225 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+219) |
| `drivers/elf` | 195 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+189) |
| `drivers/fs` | 216 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+210) |
| `drivers/girdi` | 201 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+195) |
| `drivers/kripto` | 214 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+208) |
| `drivers/mavlink` | 206 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+200) |
| `drivers/nvme` | 209 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+203) |
| `drivers/ortak` | 227 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+221) |
| `drivers/pci` | 209 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+203) |
| `drivers/ps2` | 211 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+205) |
| `drivers/rpi` | 2 | rpi, u045_tavan |
| `drivers/seri` | 196 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+190) |
| `drivers/ses` | 200 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+194) |
| `drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `drivers/smp` | 194 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+188) |
| `drivers/usb` | 210 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+204) |
| `drivers/uygulama` | 207 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+201) |
| `drivers/virtio` | 201 | ag104, ag105, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim (+195) |
| `drivers/zaman` | 207 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+201) |
| `examples/okur` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `examples/orta` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `examples/orta/defter` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `examples/orta/ders` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `examples/orta/duzen` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `examples/orta/markdown` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `examples/orta/rota` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `examples/orta/satranc` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `examples/orta/tablo` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `examples/orta/yorum` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `kütüphane` | 10 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, bozma_taramasi (+4) |
| `ornekler/atolye` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `ornekler/gercek` | 2 | gercek162, u045_tavan |
| `ornekler/gunluk` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `ornekler/kilavuz` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `ornekler/tur` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `runtime` | 209 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+203) |
| `runtime/kullanici/arm64` | 77 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+71) |
| `runtime/kullanici/arm64/parcalar` | 77 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+71) |
| `runtime/kullanici/ortak` | 165 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+159) |
| `runtime/kullanici/x86_64` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `runtime/kullanici/x86_64/parcalar` | 77 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+71) |
| `runtime/mimari/arm64` | 94 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+88) |
| `runtime/mimari/arm64/kullanici` | 163 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+157) |
| `runtime/mimari/arm64/rpi` | 53 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+47) |
| `runtime/mimari/x86_64` | 204 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+198) |
| `runtime/mimari/x86_64/kullanici` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `selfhost` | 297 | abi_imza, ag104, ag105, ag_kosum, alan_uyari, altin_cikti (+291) |
| `stdlib` | 226 | ag104, ag105, ag_kosum, alan_uyari, altin_cikti, altin_sonuc (+220) |
| `stdlib/kripto` | 215 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+209) |
| `stdlib/kripto/cekirdek` | 211 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+205) |
| `stdlib/temel` | 190 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+184) |
| `test` | 4 | drf_gorunurluk, konak267, sabotaj158, u045_tavan |
| `test/ag` | 4 | ag_kosum, konak267, sabotaj158, u045_tavan |
| `test/arayuz` | 5 | altin_cikti, arayuz, konak267, sabotaj158, u045_tavan |
| `test/arayuz_tuketim` | 4 | birim, konak267, sabotaj158, u045_tavan |
| `test/artimli` | 4 | artimli, konak267, sabotaj158, u045_tavan |
| `test/asan_matris` | 5 | altin_cikti, asan_matris, konak267, sabotaj158, u045_tavan |
| `test/bellek_bitti` | 4 | bellek_bitti, konak267, sabotaj158, u045_tavan |
| `test/birim_korpus/c96_001` | 2 | birim96, u045_tavan |
| `test/bolme` | 4 | konak267, sabotaj158, sifir_bolme, u045_tavan |
| `test/c_mirasi` | 5 | c_mirasi, konak267, modul_cifti, sabotaj158, u045_tavan |
| `test/cg_korpus` | 184 | abi_imza, ag104, ag105, altin_cikti, altin_sonuc, anotasyon (+178) |
| `test/check_korpus` | 8 | altin_cikti, altin_sonuc, bozma_taramasi, codegen_bootstrap, kitap, konak267 (+2) |
| `test/cli_korpus` | 1 | cli_kahin |
| `test/crossfile` | 7 | altin_cikti, altin_sonuc, bozma_taramasi, konak267, modul_cifti, sabotaj158 (+1) |
| `test/dilsinama110` | 5 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan |
| `test/e4k` | 4 | e4k_bellek, konak267, sabotaj158, u045_tavan |
| `test/eszamanli` | 4 | eszamanli_kosum, konak267, sabotaj158, u045_tavan |
| `test/gomulu_korpus` | 7 | altin_cikti, altin_sonuc, bozma_taramasi, konak267, modul_cifti, sabotaj158 (+1) |
| `test/gorev_rho` | 4 | gorev_rho, konak267, sabotaj158, u045_tavan |
| `test/gorev_sahip` | 4 | gorev_sahip, konak267, sabotaj158, u045_tavan |
| `test/inceleme/10` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/inceleme/11` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/inceleme/12` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/inceleme/14` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/inceleme/2` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/inceleme/3` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/inceleme/4` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/inceleme/5` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/inceleme/6` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/inceleme/7` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/inceleme/8` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/inceleme/9` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/inceleme/c1` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/inceleme/h3` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/kaydirma` | 4 | konak267, sabotaj158, sifir_bolme, u045_tavan |
| `test/kesirli132` | 50 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+44) |
| `test/kullanici` | 181 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+175) |
| `test/kullanici/kilavuz` | 2 | bm_x86_belge15, u045_tavan |
| `test/kullanici/parcalar` | 163 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+157) |
| `test/kullanici/tarayici` | 178 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+172) |
| `test/kural_korpus` | 4 | dil_tanimi, konak267, modul_cifti, sabotaj158 |
| `test/kural_korpus/alt` | 4 | dil_tanimi, konak267, modul_cifti, sabotaj158 |
| `test/lex_korpus` | 6 | altin_cikti, dizi_sinir_test, konak267, lexer_diff, sabotaj158, u045_tavan |
| `test/lsp_korpus/kemgu` | 2 | lsp_kahin, u045_tavan |
| `test/moduller` | 8 | alan_uyari, altin_cikti, altin_sonuc, arayuz, artimli, birim (+2) |
| `test/moduller/ad2` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, konak267 (+1) |
| `test/moduller/ad2/alt` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, konak267 (+1) |
| `test/moduller/d1067` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, konak267 (+1) |
| `test/moduller/d1069` | 8 | alan_uyari, altin_cikti, altin_sonuc, arayuz, artimli, birim (+2) |
| `test/moduller/d1069/ic` | 8 | alan_uyari, altin_cikti, altin_sonuc, arayuz, artimli, birim (+2) |
| `test/moduller/d1069/sag` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, konak267 (+1) |
| `test/moduller/d1069/sol` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, konak267 (+1) |
| `test/moduller/d1073` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, konak267 (+1) |
| `test/moduller/d1073/alt` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, konak267 (+1) |
| `test/moduller/d1210_dizin` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, konak267 (+1) |
| `test/moduller/d1704` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, konak267 (+1) |
| `test/moduller/d988` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, konak267 (+1) |
| `test/moduller/f005/sag` | 181 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+175) |
| `test/moduller/f005/sol` | 181 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+175) |
| `test/moduller/ic` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, konak267 (+1) |
| `test/moduller/test/ornekler` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, konak267 (+1) |
| `test/moduller/ye2` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, konak267 (+1) |
| `test/olcum` | 7 | eszamanli_kosum, kanit161, konak267, sabotaj158, stdlib_check, u045_tavan (+1) |
| `test/olu_bolge` | 4 | konak267, olu_bolge, sabotaj158, u045_tavan |
| `test/ornekler` | 223 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+217) |
| `test/ornekler/eski` | 2 | altin_cikti, u045_tavan |
| `test/ornekler/gunluk122` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/buyuk` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/ciz` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/csv` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/defter` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/desen` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/duz` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/havuz` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/hesap` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/huffman` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/ini` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/kap` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/kesir` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/kuyruk` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/lz` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/matris` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/pgm` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/plan` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/rapor` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/rota` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/sablon` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/sanal` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/sar` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/satranc` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/sayac` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/ses` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/stok` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/sudoku` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/takvim` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/turnike` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/gunluk122/yasam` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/ornekler/programlar` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+167) |
| `test/ornekler/programlar/betik` | 5 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan |
| `test/ornekler/programlar/depo` | 5 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan |
| `test/ornekler/programlar/desen` | 5 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan |
| `test/ornekler/programlar/fark` | 5 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan |
| `test/ornekler/programlar/http` | 5 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan |
| `test/ornekler/programlar/isin` | 5 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan |
| `test/ornekler/programlar/json` | 5 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan |
| `test/ornekler/programlar/markdown` | 5 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan |
| `test/ornekler/programlar/oyun` | 5 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan |
| `test/ornekler/programlar/sanal` | 5 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan |
| `test/ornekler/programlar/satranc` | 172 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+166) |
| `test/ornekler/programlar/sikistir` | 6 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan, yigin_geri |
| `test/ornekler/programlar/tablo` | 5 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan |
| `test/ornekler/programlar/takvim` | 5 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan |
| `test/ornekler/programlar/zaman` | 5 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan |
| `test/parse_korpus` | 5 | altin_cikti, konak267, parser_diff, sabotaj158, u045_tavan |
| `test/perf` | 6 | altin_sonuc, bolge_tembel, konak267, perf_bellek, sabotaj158, u045_tavan |
| `test/programlar110` | 6 | dil_tanimi, kitap, konak267, olcum112, sabotaj158, u045_tavan |
| `test/rt_korpus` | 2 | rt_kahin, u045_tavan |
| `test/snapshots` | 9 | altin_cikti, anotasyon, asan_denetim, esdeger, konak267, lambda_test (+3) |
| `test/stdlib` | 12 | altin_cikti, belge_kapisi, imza_tara, konak267, kripto_check, kripto_kosum (+6) |
| `test/stdlib/dalga110` | 5 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan |
| `test/tahliye` | 5 | konak267, sabotaj158, tahliye_dongu, tahliye_uret, u045_tavan |
| `test/tani_korpus123` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/tani_korpus123/test/ornekler/gunluk122/ciz` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/tani_korpus123/test/ornekler/gunluk122/kap` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `test/tasma` | 51 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+45) |
| `test/tutamac` | 4 | konak267, sabotaj158, tutamac, u045_tavan |
| `test/uretken_acik` | 2 | u045_tavan, uretken |
| `test/vektor` | 4 | konak267, sabotaj158, sifir_bolme, u045_tavan |
| `tests/drivers/acilis` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/acpi` | 7 | bm_x86_kapat, bm_x86_pci16, chatgpt_kopru, konak267, sabotaj158, u045_tavan (+1) |
| `tests/drivers/ag` | 165 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+159) |
| `tests/drivers/ahci` | 3 | bm_x86_disk_hata, chatgpt_kopru, u045_tavan |
| `tests/drivers/bellek` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/blok` | 4 | bm_x86_disk, bm_x86_ramdisk, chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/d70` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `tests/drivers/dalga99` | 4 | chatgpt_kopru, konak267, sabotaj158, u045_tavan |
| `tests/drivers/disk` | 66 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+60) |
| `tests/drivers/ekran` | 53 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+47) |
| `tests/drivers/ekran/veri` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/elf` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/elf/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/fs` | 54 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+48) |
| `tests/drivers/fs/veri` | 5 | chatgpt_kopru, konak267, sabotaj158, senaryo167, u045_tavan |
| `tests/drivers/girdi` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/gizli` | 165 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+159) |
| `tests/drivers/hiz174` | 2 | hiz174, u045_tavan |
| `tests/drivers/nvme` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/ortak` | 5 | chatgpt_kopru, konak267, sabotaj158, senaryo167, u045_tavan |
| `tests/drivers/pci` | 3 | bm_x86_pci16, chatgpt_kopru, u045_tavan |
| `tests/drivers/ps2` | 4 | chatgpt_kopru, konak267, sabotaj158, u045_tavan |
| `tests/drivers/rpi` | 2 | rpi, u045_tavan |
| `tests/drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/sinir` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/smp` | 3 | bm_x86_smp_kilit, chatgpt_kopru, u045_tavan |
| `tests/drivers/uart` | 41 | ag104, ag105, arm_bosta106, arm_http111, arm_kaynak_omru, arm_kesme111 (+35) |
| `tests/drivers/usb` | 54 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+48) |
| `tests/drivers/uygulama` | 52 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+46) |
| `tests/drivers/virtio` | 4 | konak267, sabotaj158, surucu_kosum, u045_tavan |
| `tests/editor/ornekler` | 2 | editor_gramer, u045_tavan |
| `tests/hizos173` | 2 | u045_tavan, x86_surucu_seri |
| `tests/kural169/olcum` | 2 | kural169, u045_tavan |
| `tests/kural169/ornek` | 2 | kural169, u045_tavan |
| `tests/ornek234` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `tests/qemu` | 196 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+190) |
| `tests/qemu/uygulama` | 160 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+154) |
| `tests/stdlib` | 6 | dil_tanimi, kitap, konak267, modul_cifti, sabotaj158, u045_tavan |
| `tests/stdlib/ek` | 4 | kitap, konak267, sabotaj158, u045_tavan |
| `tests/tutar266` | 170 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+164) |
| `tools/codex` | 3 | bm_x86_arac16, bm_x86_duzenle, u045_tavan |
| `tools/linguist/samples/KEMGU` | 2 | editor_gramer, u045_tavan |

## Bağımsız takımlar

Seçici, `test_tumu` kapılarını ve `kapi_secili_ek` altında kayıtlı istisnaları kullanır.
Ortak önkoşullar her ilgili satırda sayılır.
İstisnaların gerekçeleri [kayıt listesinde](../test/olcum/kapi_disarida.tsv) yer alır.

| takım | kapı | dalga hedefi |
|---|---:|---:|
| test_tumu | 529 | 0 |
| test_surucu_genis | 441 | 287 |
| test_dayaniklilik | 49 | 10 |
| Gerekçeli istisna | 94 | 2 |
