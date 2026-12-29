# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
U045 uyarı sayımı bu kapsam denetiminde ek bir ölçümdür.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `boot/efi` | 169 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_bosta106 (+163) |
| `docs/drivers/codex121` | 2 | oneri121, u045_tavan |
| `docs/drivers/codex123` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `drivers/acilis` | 204 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+198) |
| `drivers/acpi` | 193 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, arayuz (+187) |
| `drivers/ag` | 207 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+201) |
| `drivers/ahci` | 203 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+197) |
| `drivers/bellek` | 191 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+185) |
| `drivers/blok` | 206 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+200) |
| `drivers/disk` | 202 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+196) |
| `drivers/duzenle` | 175 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+169) |
| `drivers/ekran` | 222 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+216) |
| `drivers/elf` | 190 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+184) |
| `drivers/fs` | 210 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+204) |
| `drivers/girdi` | 196 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+190) |
| `drivers/kripto` | 209 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+203) |
| `drivers/mavlink` | 200 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+194) |
| `drivers/nvme` | 203 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+197) |
| `drivers/ortak` | 222 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+216) |
| `drivers/pci` | 203 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+197) |
| `drivers/ps2` | 205 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+199) |
| `drivers/rpi` | 2 | rpi, u045_tavan |
| `drivers/ses` | 195 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+189) |
| `drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `drivers/smp` | 189 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+183) |
| `drivers/usb` | 204 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+198) |
| `drivers/uygulama` | 201 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+195) |
| `drivers/virtio` | 196 | ag104, ag105, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim (+190) |
| `drivers/zaman` | 201 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+195) |
| `examples/okur` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `examples/orta` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `examples/orta/defter` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `examples/orta/ders` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `examples/orta/duzen` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `examples/orta/markdown` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `examples/orta/rota` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `examples/orta/satranc` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `examples/orta/tablo` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `examples/orta/yorum` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `kütüphane` | 9 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, bozma_taramasi (+3) |
| `ornekler/gercek` | 2 | gercek162, u045_tavan |
| `runtime` | 204 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+198) |
| `runtime/kullanici/arm64` | 75 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+69) |
| `runtime/kullanici/arm64/parcalar` | 75 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+69) |
| `runtime/kullanici/ortak` | 160 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+154) |
| `runtime/kullanici/x86_64` | 159 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+153) |
| `runtime/kullanici/x86_64/parcalar` | 75 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+69) |
| `runtime/mimari/arm64` | 90 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+84) |
| `runtime/mimari/arm64/kullanici` | 158 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+152) |
| `runtime/mimari/arm64/rpi` | 51 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+45) |
| `runtime/mimari/x86_64` | 199 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+193) |
| `runtime/mimari/x86_64/kullanici` | 159 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+153) |
| `selfhost` | 289 | abi_imza, ag104, ag105, ag_kosum, alan_uyari, altin_cikti (+283) |
| `stdlib` | 217 | ag104, ag105, ag_kosum, altin_sonuc, anotasyon, arm_ag_yalitim (+211) |
| `stdlib/kripto` | 206 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+200) |
| `stdlib/kripto/cekirdek` | 206 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+200) |
| `stdlib/temel` | 185 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+179) |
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
| `test/cg_korpus` | 178 | abi_imza, ag104, ag105, altin_cikti, altin_sonuc, anotasyon (+172) |
| `test/check_korpus` | 7 | altin_cikti, altin_sonuc, bozma_taramasi, codegen_bootstrap, kitap, modul_cifti (+1) |
| `test/cli_korpus` | 1 | cli_kahin |
| `test/crossfile` | 6 | altin_cikti, altin_sonuc, bozma_taramasi, modul_cifti, sabotaj158, u045_tavan |
| `test/dilsinama110` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/e4k` | 3 | e4k_bellek, sabotaj158, u045_tavan |
| `test/eszamanli` | 3 | eszamanli_kosum, sabotaj158, u045_tavan |
| `test/gomulu_korpus` | 6 | altin_cikti, altin_sonuc, bozma_taramasi, modul_cifti, sabotaj158, u045_tavan |
| `test/gorev_rho` | 3 | gorev_rho, sabotaj158, u045_tavan |
| `test/inceleme/10` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/inceleme/11` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/inceleme/12` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/inceleme/14` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/inceleme/2` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/inceleme/3` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/inceleme/4` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/inceleme/5` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/inceleme/6` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/inceleme/7` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/inceleme/8` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/inceleme/9` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/inceleme/c1` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/inceleme/h3` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/kaydirma` | 3 | sabotaj158, sifir_bolme, u045_tavan |
| `test/kesirli132` | 48 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+42) |
| `test/kullanici` | 176 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+170) |
| `test/kullanici/kilavuz` | 2 | bm_x86_belge15, u045_tavan |
| `test/kullanici/parcalar` | 158 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+152) |
| `test/kullanici/tarayici` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+167) |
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
| `test/moduller/d988` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/f005/sag` | 176 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+170) |
| `test/moduller/f005/sol` | 176 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+170) |
| `test/moduller/ic` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/test/ornekler` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/ye2` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/olcum` | 6 | eszamanli_kosum, kanit161, sabotaj158, stdlib_check, u045_tavan, x86_surucu_ssh |
| `test/olu_bolge` | 3 | olu_bolge, sabotaj158, u045_tavan |
| `test/ornekler` | 218 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+212) |
| `test/ornekler/eski` | 2 | altin_cikti, u045_tavan |
| `test/ornekler/gunluk122` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/buyuk` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/ciz` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/csv` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/defter` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/desen` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/duz` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/havuz` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/hesap` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/huffman` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/ini` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/kap` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/kesir` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/kuyruk` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/lz` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/matris` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/pgm` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/plan` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/rapor` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/rota` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/sablon` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/sanal` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/sar` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/satranc` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/sayac` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/ses` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/stok` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/sudoku` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/takvim` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/turnike` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/gunluk122/yasam` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/ornekler/programlar` | 5 | dil_tanimi, kitap, sabotaj158, u045_tavan, yigin_geri |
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
| `test/ornekler/programlar/satranc` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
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
| `test/tani_korpus123` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/tani_korpus123/test/ornekler/gunluk122/ciz` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/tani_korpus123/test/ornekler/gunluk122/kap` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+160) |
| `test/tasma` | 49 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+43) |
| `test/tutamac` | 3 | sabotaj158, tutamac, u045_tavan |
| `test/uretken_acik` | 2 | u045_tavan, uretken |
| `test/vektor` | 3 | sabotaj158, sifir_bolme, u045_tavan |
| `tests/drivers/acilis` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/acpi` | 6 | bm_x86_kapat, bm_x86_pci16, chatgpt_kopru, sabotaj158, u045_tavan, x86_dsdt |
| `tests/drivers/ag` | 160 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+154) |
| `tests/drivers/ahci` | 3 | bm_x86_disk_hata, chatgpt_kopru, u045_tavan |
| `tests/drivers/bellek` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/blok` | 4 | bm_x86_disk, bm_x86_ramdisk, chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/d70` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `tests/drivers/dalga99` | 3 | chatgpt_kopru, sabotaj158, u045_tavan |
| `tests/drivers/disk` | 63 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+57) |
| `tests/drivers/ekran` | 51 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+45) |
| `tests/drivers/ekran/veri` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/elf` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/elf/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/fs` | 52 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+46) |
| `tests/drivers/fs/veri` | 4 | chatgpt_kopru, sabotaj158, senaryo167, u045_tavan |
| `tests/drivers/girdi` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/gizli` | 160 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+154) |
| `tests/drivers/hiz174` | 2 | hiz174, u045_tavan |
| `tests/drivers/nvme` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/ortak` | 4 | chatgpt_kopru, sabotaj158, senaryo167, u045_tavan |
| `tests/drivers/pci` | 3 | bm_x86_pci16, chatgpt_kopru, u045_tavan |
| `tests/drivers/ps2` | 3 | chatgpt_kopru, sabotaj158, u045_tavan |
| `tests/drivers/rpi` | 2 | rpi, u045_tavan |
| `tests/drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/sinir` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/smp` | 3 | bm_x86_smp_kilit, chatgpt_kopru, u045_tavan |
| `tests/drivers/uart` | 39 | ag104, ag105, arm_bosta106, arm_http111, arm_kaynak_omru, arm_kesme111 (+33) |
| `tests/drivers/usb` | 52 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+46) |
| `tests/drivers/uygulama` | 50 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+44) |
| `tests/drivers/virtio` | 3 | sabotaj158, surucu_kosum, u045_tavan |
| `tests/editor/ornekler` | 2 | editor_gramer, u045_tavan |
| `tests/hizos173` | 2 | u045_tavan, x86_surucu_seri |
| `tests/kural169/olcum` | 2 | kural169, u045_tavan |
| `tests/kural169/ornek` | 2 | kural169, u045_tavan |
| `tests/qemu` | 191 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+185) |
| `tests/qemu/uygulama` | 156 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+150) |
| `tests/stdlib` | 5 | dil_tanimi, kitap, modul_cifti, sabotaj158, u045_tavan |
| `tests/stdlib/ek` | 3 | kitap, sabotaj158, u045_tavan |
| `tools/codex` | 3 | bm_x86_arac16, bm_x86_duzenle, u045_tavan |
| `tools/linguist/samples/KEMGU` | 2 | editor_gramer, u045_tavan |

## Bağımsız takımlar

Seçici, `test_tumu` kapılarını ve `kapi_secili_ek` altında kayıtlı istisnaları kullanır.
Ortak önkoşullar her ilgili satırda sayılır.
İstisnaların gerekçeleri [kayıt listesinde](../test/olcum/kapi_disarida.tsv) yer alır.

| takım | kapı | dalga hedefi |
|---|---:|---:|
| test_tumu | 415 | 0 |
| test_surucu_genis | 441 | 287 |
| test_dayaniklilik | 48 | 10 |
| Gerekçeli istisna | 94 | 2 |
