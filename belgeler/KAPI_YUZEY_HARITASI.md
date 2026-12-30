# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
U045 uyarı sayımı bu kapsam denetiminde ek bir ölçümdür.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `boot/efi` | 170 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_bosta106 (+164) |
| `docs/drivers/codex121` | 2 | oneri121, u045_tavan |
| `docs/drivers/codex123` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `drivers/acilis` | 209 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+203) |
| `drivers/acpi` | 197 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, arayuz (+191) |
| `drivers/ag` | 211 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+205) |
| `drivers/ahci` | 208 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+202) |
| `drivers/bellek` | 195 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+189) |
| `drivers/blok` | 211 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+205) |
| `drivers/disk` | 207 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+201) |
| `drivers/duzenle` | 179 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+173) |
| `drivers/ekran` | 224 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+218) |
| `drivers/elf` | 194 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+188) |
| `drivers/fs` | 215 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+209) |
| `drivers/girdi` | 200 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+194) |
| `drivers/kripto` | 213 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+207) |
| `drivers/mavlink` | 205 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+199) |
| `drivers/nvme` | 208 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+202) |
| `drivers/ortak` | 226 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+220) |
| `drivers/pci` | 208 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+202) |
| `drivers/ps2` | 210 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+204) |
| `drivers/rpi` | 2 | rpi, u045_tavan |
| `drivers/seri` | 195 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+189) |
| `drivers/ses` | 199 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+193) |
| `drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `drivers/smp` | 193 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+187) |
| `drivers/usb` | 209 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+203) |
| `drivers/uygulama` | 206 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+200) |
| `drivers/virtio` | 200 | ag104, ag105, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim (+194) |
| `drivers/zaman` | 206 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+200) |
| `examples/okur` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `examples/orta` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `examples/orta/defter` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `examples/orta/ders` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `examples/orta/duzen` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `examples/orta/markdown` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `examples/orta/rota` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `examples/orta/satranc` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `examples/orta/tablo` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `examples/orta/yorum` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `kütüphane` | 9 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, bozma_taramasi (+3) |
| `ornekler/atolye` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `ornekler/gercek` | 2 | gercek162, u045_tavan |
| `ornekler/gunluk` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `ornekler/kilavuz` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `runtime` | 208 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+202) |
| `runtime/kullanici/arm64` | 76 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+70) |
| `runtime/kullanici/arm64/parcalar` | 76 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+70) |
| `runtime/kullanici/ortak` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `runtime/kullanici/x86_64` | 163 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+157) |
| `runtime/kullanici/x86_64/parcalar` | 76 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+70) |
| `runtime/mimari/arm64` | 93 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+87) |
| `runtime/mimari/arm64/kullanici` | 162 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+156) |
| `runtime/mimari/arm64/rpi` | 52 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+46) |
| `runtime/mimari/x86_64` | 203 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+197) |
| `runtime/mimari/x86_64/kullanici` | 163 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+157) |
| `selfhost` | 294 | abi_imza, ag104, ag105, ag_kosum, alan_uyari, altin_cikti (+288) |
| `stdlib` | 221 | ag104, ag105, ag_kosum, altin_sonuc, anotasyon, arm_ag_yalitim (+215) |
| `stdlib/kripto` | 210 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+204) |
| `stdlib/kripto/cekirdek` | 210 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+204) |
| `stdlib/temel` | 189 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+183) |
| `test` | 3 | drf_gorunurluk, sabotaj158, u045_tavan |
| `test/ag` | 3 | ag_kosum, sabotaj158, u045_tavan |
| `test/arayuz` | 4 | altin_cikti, arayuz, sabotaj158, u045_tavan |
| `test/arayuz_tuketim` | 3 | birim, sabotaj158, u045_tavan |
| `test/artimli` | 3 | artimli, sabotaj158, u045_tavan |
| `test/asan_matris` | 4 | altin_cikti, asan_matris, sabotaj158, u045_tavan |
| `test/bellek_bitti` | 3 | bellek_bitti, sabotaj158, u045_tavan |
| `test/birim_korpus/c96_001` | 2 | birim96, u045_tavan |
| `test/bolme` | 3 | sabotaj158, sifir_bolme, u045_tavan |
| `test/c_mirasi` | 4 | c_mirasi, modul_cifti, sabotaj158, u045_tavan |
| `test/cg_korpus` | 183 | abi_imza, ag104, ag105, altin_cikti, altin_sonuc, anotasyon (+177) |
| `test/check_korpus` | 7 | altin_cikti, altin_sonuc, bozma_taramasi, codegen_bootstrap, kitap, modul_cifti (+1) |
| `test/cli_korpus` | 1 | cli_kahin |
| `test/crossfile` | 6 | altin_cikti, altin_sonuc, bozma_taramasi, modul_cifti, sabotaj158, u045_tavan |
| `test/dilsinama110` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/e4k` | 3 | e4k_bellek, sabotaj158, u045_tavan |
| `test/eszamanli` | 3 | eszamanli_kosum, sabotaj158, u045_tavan |
| `test/gomulu_korpus` | 6 | altin_cikti, altin_sonuc, bozma_taramasi, modul_cifti, sabotaj158, u045_tavan |
| `test/gorev_rho` | 3 | gorev_rho, sabotaj158, u045_tavan |
| `test/inceleme/10` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/inceleme/11` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/inceleme/12` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/inceleme/14` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/inceleme/2` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/inceleme/3` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/inceleme/4` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/inceleme/5` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/inceleme/6` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/inceleme/7` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/inceleme/8` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/inceleme/9` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/inceleme/c1` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/inceleme/h3` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/kaydirma` | 3 | sabotaj158, sifir_bolme, u045_tavan |
| `test/kesirli132` | 49 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+43) |
| `test/kullanici` | 180 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+174) |
| `test/kullanici/kilavuz` | 2 | bm_x86_belge15, u045_tavan |
| `test/kullanici/parcalar` | 162 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+156) |
| `test/kullanici/tarayici` | 177 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+171) |
| `test/kural_korpus` | 3 | dil_tanimi, modul_cifti, sabotaj158 |
| `test/kural_korpus/alt` | 3 | dil_tanimi, modul_cifti, sabotaj158 |
| `test/lex_korpus` | 5 | altin_cikti, dizi_sinir_test, lexer_diff, sabotaj158, u045_tavan |
| `test/lsp_korpus/kemgu` | 2 | lsp_kahin, u045_tavan |
| `test/moduller` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, artimli, birim (+1) |
| `test/moduller/ad2` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/ad2/alt` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/d1067` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/d1069` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, artimli, birim (+1) |
| `test/moduller/d1069/ic` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, artimli, birim (+1) |
| `test/moduller/d1069/sag` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/d1069/sol` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/d1073` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/d1073/alt` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/d1210_dizin` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/d1704` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/d988` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/f005/sag` | 180 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+174) |
| `test/moduller/f005/sol` | 180 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+174) |
| `test/moduller/ic` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/test/ornekler` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/ye2` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/olcum` | 6 | eszamanli_kosum, kanit161, sabotaj158, stdlib_check, u045_tavan, x86_surucu_ssh |
| `test/olu_bolge` | 3 | olu_bolge, sabotaj158, u045_tavan |
| `test/ornekler` | 222 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+216) |
| `test/ornekler/eski` | 2 | altin_cikti, u045_tavan |
| `test/ornekler/gunluk122` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/buyuk` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/ciz` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/csv` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/defter` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/desen` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/duz` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/havuz` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/hesap` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/huffman` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/ini` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/kap` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/kesir` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/kuyruk` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/lz` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/matris` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/pgm` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/plan` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/rapor` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/rota` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/sablon` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/sanal` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/sar` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/satranc` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/sayac` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/ses` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/stok` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/sudoku` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/takvim` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/turnike` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/gunluk122/yasam` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/ornekler/programlar` | 172 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+166) |
| `test/ornekler/programlar/betik` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/ornekler/programlar/depo` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/ornekler/programlar/desen` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/ornekler/programlar/fark` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/ornekler/programlar/http` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/ornekler/programlar/isin` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/ornekler/programlar/json` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/ornekler/programlar/markdown` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/ornekler/programlar/oyun` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/ornekler/programlar/sanal` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/ornekler/programlar/satranc` | 171 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+165) |
| `test/ornekler/programlar/sikistir` | 5 | dil_tanimi, kitap, sabotaj158, u045_tavan, yigin_geri |
| `test/ornekler/programlar/tablo` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/ornekler/programlar/takvim` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/ornekler/programlar/zaman` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/parse_korpus` | 4 | altin_cikti, parser_diff, sabotaj158, u045_tavan |
| `test/perf` | 5 | altin_sonuc, bolge_tembel, perf_bellek, sabotaj158, u045_tavan |
| `test/programlar110` | 5 | dil_tanimi, kitap, olcum112, sabotaj158, u045_tavan |
| `test/rt_korpus` | 2 | rt_kahin, u045_tavan |
| `test/snapshots` | 8 | altin_cikti, anotasyon, asan_denetim, esdeger, lambda_test, modul_cifti (+2) |
| `test/stdlib` | 11 | altin_cikti, belge_kapisi, imza_tara, kripto_check, kripto_kosum, modul_cifti (+5) |
| `test/stdlib/dalga110` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/tahliye` | 4 | sabotaj158, tahliye_dongu, tahliye_uret, u045_tavan |
| `test/tani_korpus123` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/tani_korpus123/test/ornekler/gunluk122/ciz` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/tani_korpus123/test/ornekler/gunluk122/kap` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `test/tasma` | 50 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+44) |
| `test/tutamac` | 3 | sabotaj158, tutamac, u045_tavan |
| `test/uretken_acik` | 2 | u045_tavan, uretken |
| `test/vektor` | 3 | sabotaj158, sifir_bolme, u045_tavan |
| `tests/drivers/acilis` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/acpi` | 6 | bm_x86_kapat, bm_x86_pci16, chatgpt_kopru, sabotaj158, u045_tavan, x86_dsdt |
| `tests/drivers/ag` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `tests/drivers/ahci` | 3 | bm_x86_disk_hata, chatgpt_kopru, u045_tavan |
| `tests/drivers/bellek` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/blok` | 4 | bm_x86_disk, bm_x86_ramdisk, chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/d70` | 165 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+159) |
| `tests/drivers/dalga99` | 3 | chatgpt_kopru, sabotaj158, u045_tavan |
| `tests/drivers/disk` | 65 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+59) |
| `tests/drivers/ekran` | 52 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+46) |
| `tests/drivers/ekran/veri` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/elf` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/elf/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/fs` | 53 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+47) |
| `tests/drivers/fs/veri` | 4 | chatgpt_kopru, sabotaj158, senaryo167, u045_tavan |
| `tests/drivers/girdi` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/gizli` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `tests/drivers/hiz174` | 2 | hiz174, u045_tavan |
| `tests/drivers/nvme` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/ortak` | 4 | chatgpt_kopru, sabotaj158, senaryo167, u045_tavan |
| `tests/drivers/pci` | 3 | bm_x86_pci16, chatgpt_kopru, u045_tavan |
| `tests/drivers/ps2` | 3 | chatgpt_kopru, sabotaj158, u045_tavan |
| `tests/drivers/rpi` | 2 | rpi, u045_tavan |
| `tests/drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/sinir` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/smp` | 3 | bm_x86_smp_kilit, chatgpt_kopru, u045_tavan |
| `tests/drivers/uart` | 40 | ag104, ag105, arm_bosta106, arm_http111, arm_kaynak_omru, arm_kesme111 (+34) |
| `tests/drivers/usb` | 53 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+47) |
| `tests/drivers/uygulama` | 51 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+45) |
| `tests/drivers/virtio` | 3 | sabotaj158, surucu_kosum, u045_tavan |
| `tests/editor/ornekler` | 2 | editor_gramer, u045_tavan |
| `tests/hizos173` | 2 | u045_tavan, x86_surucu_seri |
| `tests/kural169/olcum` | 2 | kural169, u045_tavan |
| `tests/kural169/ornek` | 2 | kural169, u045_tavan |
| `tests/ornek234` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `tests/qemu` | 195 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+189) |
| `tests/qemu/uygulama` | 159 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+153) |
| `tests/stdlib` | 5 | dil_tanimi, kitap, modul_cifti, sabotaj158, u045_tavan |
| `tests/stdlib/ek` | 3 | kitap, sabotaj158, u045_tavan |
| `tests/tutar266` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+163) |
| `tools/codex` | 3 | bm_x86_arac16, bm_x86_duzenle, u045_tavan |
| `tools/linguist/samples/KEMGU` | 2 | editor_gramer, u045_tavan |

## Bağımsız takımlar

Seçici, `test_tumu` kapılarını ve `kapi_secili_ek` altında kayıtlı istisnaları kullanır.
Ortak önkoşullar her ilgili satırda sayılır.
İstisnaların gerekçeleri [kayıt listesinde](../test/olcum/kapi_disarida.tsv) yer alır.

| takım | kapı | dalga hedefi |
|---|---:|---:|
| test_tumu | 497 | 0 |
| test_surucu_genis | 441 | 287 |
| test_dayaniklilik | 49 | 10 |
| Gerekçeli istisna | 94 | 2 |
