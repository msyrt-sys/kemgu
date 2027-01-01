# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
U045 uyarı sayımı bu kapsam denetiminde ek bir ölçümdür.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `boot/efi` | 172 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_boru_ayir (+166) |
| `docs/drivers/codex121` | 2 | oneri121, u045_tavan |
| `docs/drivers/codex123` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `drivers/acilis` | 213 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+207) |
| `drivers/acpi` | 201 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, arayuz (+195) |
| `drivers/ag` | 215 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+209) |
| `drivers/ahci` | 212 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+206) |
| `drivers/bellek` | 199 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+193) |
| `drivers/blok` | 215 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+209) |
| `drivers/disk` | 211 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+205) |
| `drivers/duzenle` | 183 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+177) |
| `drivers/ekran` | 228 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+222) |
| `drivers/elf` | 198 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+192) |
| `drivers/fs` | 219 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+213) |
| `drivers/girdi` | 204 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+198) |
| `drivers/kripto` | 217 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+211) |
| `drivers/mavlink` | 209 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+203) |
| `drivers/nvme` | 212 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+206) |
| `drivers/ortak` | 230 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+224) |
| `drivers/pci` | 212 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+206) |
| `drivers/ps2` | 214 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+208) |
| `drivers/rpi` | 2 | rpi, u045_tavan |
| `drivers/seri` | 199 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+193) |
| `drivers/ses` | 203 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+197) |
| `drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `drivers/smp` | 197 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+191) |
| `drivers/usb` | 213 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+207) |
| `drivers/uygulama` | 210 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+204) |
| `drivers/virtio` | 204 | ag104, ag105, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim (+198) |
| `drivers/zaman` | 210 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+204) |
| `examples/okur` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `examples/orta` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `examples/orta/defter` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `examples/orta/ders` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `examples/orta/duzen` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `examples/orta/markdown` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `examples/orta/rota` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `examples/orta/satranc` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `examples/orta/tablo` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `examples/orta/yorum` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `kütüphane` | 10 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, bozma_taramasi (+4) |
| `ornekler/atolye` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `ornekler/gercek` | 2 | gercek162, u045_tavan |
| `ornekler/gunluk` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `ornekler/kilavuz` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `ornekler/tur` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `runtime` | 212 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+206) |
| `runtime/kullanici/arm64` | 78 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_boru_ayir, arm_bosta106 (+72) |
| `runtime/kullanici/arm64/parcalar` | 78 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_boru_ayir, arm_bosta106 (+72) |
| `runtime/kullanici/ortak` | 168 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+162) |
| `runtime/kullanici/x86_64` | 167 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+161) |
| `runtime/kullanici/x86_64/parcalar` | 78 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_boru_ayir, arm_bosta106 (+72) |
| `runtime/mimari/arm64` | 95 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+89) |
| `runtime/mimari/arm64/kullanici` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+160) |
| `runtime/mimari/arm64/rpi` | 54 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_boru_ayir, arm_bosta106 (+48) |
| `runtime/mimari/x86_64` | 207 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+201) |
| `runtime/mimari/x86_64/kullanici` | 167 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+161) |
| `selfhost` | 298 | abi_imza, ag104, ag105, ag_kosum, alan_uyari, altin_cikti (+292) |
| `stdlib` | 225 | ag104, ag105, ag_kosum, altin_sonuc, anotasyon, arm_ag_yalitim (+219) |
| `stdlib/kripto` | 214 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+208) |
| `stdlib/kripto/cekirdek` | 214 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+208) |
| `stdlib/temel` | 193 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+187) |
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
| `test/cg_korpus` | 187 | abi_imza, ag104, ag105, altin_cikti, altin_sonuc, anotasyon (+181) |
| `test/check_korpus` | 8 | altin_cikti, altin_sonuc, bozma_taramasi, codegen_bootstrap, kitap, konak267 (+2) |
| `test/cli_korpus` | 1 | cli_kahin |
| `test/crossfile` | 7 | altin_cikti, altin_sonuc, bozma_taramasi, konak267, modul_cifti, sabotaj158 (+1) |
| `test/dilsinama110` | 5 | dil_tanimi, kitap, konak267, sabotaj158, u045_tavan |
| `test/e4k` | 4 | e4k_bellek, konak267, sabotaj158, u045_tavan |
| `test/eszamanli` | 4 | eszamanli_kosum, konak267, sabotaj158, u045_tavan |
| `test/gomulu_korpus` | 7 | altin_cikti, altin_sonuc, bozma_taramasi, konak267, modul_cifti, sabotaj158 (+1) |
| `test/gorev_rho` | 4 | gorev_rho, konak267, sabotaj158, u045_tavan |
| `test/inceleme/10` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/inceleme/11` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/inceleme/12` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/inceleme/14` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/inceleme/2` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/inceleme/3` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/inceleme/4` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/inceleme/5` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/inceleme/6` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/inceleme/7` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/inceleme/8` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/inceleme/9` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/inceleme/c1` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/inceleme/h3` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/kaydirma` | 4 | konak267, sabotaj158, sifir_bolme, u045_tavan |
| `test/kesirli132` | 51 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_boru_ayir, arm_bosta106 (+45) |
| `test/kullanici` | 184 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+178) |
| `test/kullanici/kilavuz` | 2 | bm_x86_belge15, u045_tavan |
| `test/kullanici/parcalar` | 166 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+160) |
| `test/kullanici/tarayici` | 181 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+175) |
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
| `test/moduller/f005/sag` | 184 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+178) |
| `test/moduller/f005/sol` | 184 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+178) |
| `test/moduller/ic` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, konak267 (+1) |
| `test/moduller/test/ornekler` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, konak267 (+1) |
| `test/moduller/ye2` | 7 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, konak267 (+1) |
| `test/olcum` | 7 | eszamanli_kosum, kanit161, konak267, sabotaj158, stdlib_check, u045_tavan (+1) |
| `test/olu_bolge` | 4 | konak267, olu_bolge, sabotaj158, u045_tavan |
| `test/ornekler` | 226 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+220) |
| `test/ornekler/eski` | 2 | altin_cikti, u045_tavan |
| `test/ornekler/gunluk122` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/buyuk` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/ciz` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/csv` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/defter` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/desen` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/duz` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/havuz` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/hesap` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/huffman` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/ini` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/kap` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/kesir` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/kuyruk` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/lz` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/matris` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/pgm` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/plan` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/rapor` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/rota` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/sablon` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/sanal` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/sar` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/satranc` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/sayac` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/ses` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/stok` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/sudoku` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/takvim` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/turnike` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/gunluk122/yasam` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/ornekler/programlar` | 176 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+170) |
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
| `test/ornekler/programlar/satranc` | 175 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+169) |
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
| `test/tani_korpus123` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/tani_korpus123/test/ornekler/gunluk122/ciz` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/tani_korpus123/test/ornekler/gunluk122/kap` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `test/tasma` | 52 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_boru_ayir, arm_bosta106 (+46) |
| `test/tutamac` | 4 | konak267, sabotaj158, tutamac, u045_tavan |
| `test/uretken_acik` | 2 | u045_tavan, uretken |
| `test/vektor` | 4 | konak267, sabotaj158, sifir_bolme, u045_tavan |
| `tests/drivers/acilis` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/acpi` | 7 | bm_x86_kapat, bm_x86_pci16, chatgpt_kopru, konak267, sabotaj158, u045_tavan (+1) |
| `tests/drivers/ag` | 168 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+162) |
| `tests/drivers/ahci` | 3 | bm_x86_disk_hata, chatgpt_kopru, u045_tavan |
| `tests/drivers/bellek` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/blok` | 4 | bm_x86_disk, bm_x86_ramdisk, chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/d70` | 169 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+163) |
| `tests/drivers/dalga99` | 4 | chatgpt_kopru, konak267, sabotaj158, u045_tavan |
| `tests/drivers/disk` | 67 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_boru_ayir, arm_bosta106 (+61) |
| `tests/drivers/ekran` | 54 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_boru_ayir, arm_bosta106 (+48) |
| `tests/drivers/ekran/veri` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/elf` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/elf/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/fs` | 55 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_boru_ayir, arm_bosta106 (+49) |
| `tests/drivers/fs/veri` | 5 | chatgpt_kopru, konak267, sabotaj158, senaryo167, u045_tavan |
| `tests/drivers/girdi` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/gizli` | 168 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+162) |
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
| `tests/drivers/usb` | 55 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_boru_ayir, arm_bosta106 (+49) |
| `tests/drivers/uygulama` | 53 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_boru_ayir, arm_bosta106 (+47) |
| `tests/drivers/virtio` | 4 | konak267, sabotaj158, surucu_kosum, u045_tavan |
| `tests/editor/ornekler` | 2 | editor_gramer, u045_tavan |
| `tests/hizos173` | 2 | u045_tavan, x86_surucu_seri |
| `tests/kural169/olcum` | 2 | kural169, u045_tavan |
| `tests/kural169/ornek` | 2 | kural169, u045_tavan |
| `tests/ornek234` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `tests/qemu` | 199 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+193) |
| `tests/qemu/uygulama` | 163 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+157) |
| `tests/stdlib` | 6 | dil_tanimi, kitap, konak267, modul_cifti, sabotaj158, u045_tavan |
| `tests/stdlib/ek` | 4 | kitap, konak267, sabotaj158, u045_tavan |
| `tests/tutar266` | 173 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_boru_ayir (+167) |
| `tools/codex` | 3 | bm_x86_arac16, bm_x86_duzenle, u045_tavan |
| `tools/linguist/samples/KEMGU` | 2 | editor_gramer, u045_tavan |

## Bağımsız takımlar

Seçici, `test_tumu` kapılarını ve `kapi_secili_ek` altında kayıtlı istisnaları kullanır.
Ortak önkoşullar her ilgili satırda sayılır.
İstisnaların gerekçeleri [kayıt listesinde](../test/olcum/kapi_disarida.tsv) yer alır.

| takım | kapı | dalga hedefi |
|---|---:|---:|
| test_tumu | 526 | 0 |
| test_surucu_genis | 441 | 287 |
| test_dayaniklilik | 49 | 10 |
| Gerekçeli istisna | 94 | 2 |
