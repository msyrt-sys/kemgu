# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
U045 uyarı sayımı bu kapsam denetiminde ek bir ölçümdür.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `boot/efi` | 168 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_bosta106 (+162) |
| `docs/drivers/codex121` | 2 | oneri121, u045_tavan |
| `docs/drivers/codex123` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `drivers/acilis` | 203 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+197) |
| `drivers/acpi` | 192 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, arayuz (+186) |
| `drivers/ag` | 204 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+198) |
| `drivers/ahci` | 201 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+195) |
| `drivers/bellek` | 189 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+183) |
| `drivers/blok` | 204 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+198) |
| `drivers/disk` | 199 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+193) |
| `drivers/duzenle` | 173 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+167) |
| `drivers/ekran` | 220 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+214) |
| `drivers/elf` | 189 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+183) |
| `drivers/fs` | 207 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+201) |
| `drivers/girdi` | 194 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+188) |
| `drivers/kripto` | 207 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+201) |
| `drivers/mavlink` | 198 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+192) |
| `drivers/nvme` | 201 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+195) |
| `drivers/ortak` | 219 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+213) |
| `drivers/pci` | 201 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+195) |
| `drivers/ps2` | 203 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+197) |
| `drivers/rpi` | 2 | rpi, u045_tavan |
| `drivers/ses` | 193 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+187) |
| `drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `drivers/smp` | 188 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+182) |
| `drivers/usb` | 202 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+196) |
| `drivers/uygulama` | 199 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+193) |
| `drivers/virtio` | 195 | ag104, ag105, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim (+189) |
| `drivers/zaman` | 199 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+193) |
| `examples/okur` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `examples/orta` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `examples/orta/defter` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `examples/orta/ders` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `examples/orta/duzen` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `examples/orta/markdown` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `examples/orta/rota` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `examples/orta/satranc` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `examples/orta/tablo` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `examples/orta/yorum` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `kütüphane` | 9 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, bozma_taramasi (+3) |
| `ornekler/gercek` | 2 | gercek162, u045_tavan |
| `runtime` | 201 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+195) |
| `runtime/kullanici/arm64` | 74 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+68) |
| `runtime/kullanici/arm64/parcalar` | 74 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+68) |
| `runtime/kullanici/ortak` | 158 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+152) |
| `runtime/kullanici/x86_64` | 158 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+152) |
| `runtime/kullanici/x86_64/parcalar` | 74 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+68) |
| `runtime/mimari/arm64` | 89 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+83) |
| `runtime/mimari/arm64/kullanici` | 157 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+151) |
| `runtime/mimari/arm64/rpi` | 50 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+44) |
| `runtime/mimari/x86_64` | 198 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+192) |
| `runtime/mimari/x86_64/kullanici` | 158 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+152) |
| `selfhost` | 283 | abi_imza, ag104, ag105, ag_kosum, alan_uyari, altin_cikti (+277) |
| `stdlib` | 214 | ag104, ag105, ag_kosum, altin_sonuc, anotasyon, arm_ag_yalitim (+208) |
| `stdlib/kripto` | 204 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+198) |
| `stdlib/kripto/cekirdek` | 204 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+198) |
| `stdlib/temel` | 183 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+177) |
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
| `test/cg_korpus` | 177 | abi_imza, ag104, ag105, altin_cikti, altin_sonuc, anotasyon (+171) |
| `test/check_korpus` | 7 | altin_cikti, altin_sonuc, bozma_taramasi, codegen_bootstrap, kitap, modul_cifti (+1) |
| `test/cli_korpus` | 1 | cli_kahin |
| `test/crossfile` | 6 | altin_cikti, altin_sonuc, bozma_taramasi, modul_cifti, sabotaj158, u045_tavan |
| `test/dilsinama110` | 4 | dil_tanimi, kitap, sabotaj158, u045_tavan |
| `test/e4k` | 3 | e4k_bellek, sabotaj158, u045_tavan |
| `test/eszamanli` | 3 | eszamanli_kosum, sabotaj158, u045_tavan |
| `test/gomulu_korpus` | 6 | altin_cikti, altin_sonuc, bozma_taramasi, modul_cifti, sabotaj158, u045_tavan |
| `test/gorev_rho` | 3 | gorev_rho, sabotaj158, u045_tavan |
| `test/inceleme/10` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/inceleme/11` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/inceleme/12` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/inceleme/14` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/inceleme/2` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/inceleme/3` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/inceleme/4` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/inceleme/5` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/inceleme/6` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/inceleme/7` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/inceleme/8` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/inceleme/9` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/inceleme/c1` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/inceleme/h3` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/kaydirma` | 3 | sabotaj158, sifir_bolme, u045_tavan |
| `test/kesirli132` | 47 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+41) |
| `test/kullanici` | 174 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+168) |
| `test/kullanici/kilavuz` | 2 | bm_x86_belge15, u045_tavan |
| `test/kullanici/parcalar` | 157 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+151) |
| `test/kullanici/tarayici` | 171 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+165) |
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
| `test/moduller/f005/sag` | 175 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+169) |
| `test/moduller/f005/sol` | 175 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+169) |
| `test/moduller/ic` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/test/ornekler` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/moduller/ye2` | 6 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, sabotaj158 |
| `test/olcum` | 6 | eszamanli_kosum, kanit161, sabotaj158, stdlib_check, u045_tavan, x86_surucu_ssh |
| `test/olu_bolge` | 3 | olu_bolge, sabotaj158, u045_tavan |
| `test/ornekler` | 215 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+209) |
| `test/ornekler/eski` | 2 | altin_cikti, u045_tavan |
| `test/ornekler/gunluk122` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/buyuk` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/ciz` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/csv` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/defter` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/desen` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/duz` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/havuz` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/hesap` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/huffman` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/ini` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/kap` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/kesir` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/kuyruk` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/lz` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/matris` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/pgm` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/plan` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/rapor` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/rota` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/sablon` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/sanal` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/sar` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/satranc` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/sayac` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/ses` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/stok` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/sudoku` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/takvim` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/turnike` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/ornekler/gunluk122/yasam` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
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
| `test/tani_korpus123` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/tani_korpus123/test/ornekler/gunluk122/ciz` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/tani_korpus123/test/ornekler/gunluk122/kap` | 164 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+158) |
| `test/tasma` | 48 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+42) |
| `test/tutamac` | 3 | sabotaj158, tutamac, u045_tavan |
| `test/uretken_acik` | 2 | u045_tavan, uretken |
| `test/vektor` | 3 | sabotaj158, sifir_bolme, u045_tavan |
| `tests/drivers/acilis` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/acpi` | 6 | bm_x86_kapat, bm_x86_pci16, chatgpt_kopru, sabotaj158, u045_tavan, x86_dsdt |
| `tests/drivers/ag` | 159 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+153) |
| `tests/drivers/ahci` | 3 | bm_x86_disk_hata, chatgpt_kopru, u045_tavan |
| `tests/drivers/bellek` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/blok` | 4 | bm_x86_disk, bm_x86_ramdisk, chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/d70` | 160 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+154) |
| `tests/drivers/dalga99` | 3 | chatgpt_kopru, sabotaj158, u045_tavan |
| `tests/drivers/disk` | 62 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+56) |
| `tests/drivers/ekran` | 50 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+44) |
| `tests/drivers/ekran/veri` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/elf` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/elf/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/fs` | 51 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+45) |
| `tests/drivers/fs/veri` | 3 | chatgpt_kopru, sabotaj158, u045_tavan |
| `tests/drivers/girdi` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/gizli` | 159 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+153) |
| `tests/drivers/nvme` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/ortak` | 3 | chatgpt_kopru, sabotaj158, u045_tavan |
| `tests/drivers/pci` | 3 | bm_x86_pci16, chatgpt_kopru, u045_tavan |
| `tests/drivers/ps2` | 3 | chatgpt_kopru, sabotaj158, u045_tavan |
| `tests/drivers/rpi` | 2 | rpi, u045_tavan |
| `tests/drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/sinir` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/smp` | 3 | bm_x86_smp_kilit, chatgpt_kopru, u045_tavan |
| `tests/drivers/uart` | 38 | ag104, ag105, arm_bosta106, arm_http111, arm_kaynak_omru, arm_kesme111 (+32) |
| `tests/drivers/usb` | 51 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+45) |
| `tests/drivers/uygulama` | 49 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+43) |
| `tests/drivers/virtio` | 3 | sabotaj158, surucu_kosum, u045_tavan |
| `tests/editor/ornekler` | 2 | editor_gramer, u045_tavan |
| `tests/qemu` | 182 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_bosta106 (+176) |
| `tests/qemu/uygulama` | 155 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+149) |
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
| test_tumu | 399 | 0 |
| test_surucu_genis | 441 | 287 |
| test_dayaniklilik | 46 | 10 |
| Gerekçeli istisna | 94 | 2 |
