# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
U045 uyarı sayımı bu kapsam denetiminde ek bir ölçümdür.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `boot/efi` | 167 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_bosta106 (+161) |
| `docs/drivers/codex121` | 2 | oneri121, u045_tavan |
| `docs/drivers/codex123` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `drivers/acilis` | 201 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+195) |
| `drivers/acpi` | 189 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, arayuz (+183) |
| `drivers/ag` | 200 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+194) |
| `drivers/ahci` | 197 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+191) |
| `drivers/bellek` | 186 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+180) |
| `drivers/blok` | 200 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+194) |
| `drivers/disk` | 197 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+191) |
| `drivers/duzenle` | 170 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+164) |
| `drivers/ekran` | 217 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+211) |
| `drivers/elf` | 186 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+180) |
| `drivers/fs` | 203 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+197) |
| `drivers/girdi` | 191 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+185) |
| `drivers/kripto` | 205 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+199) |
| `drivers/mavlink` | 196 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+190) |
| `drivers/nvme` | 197 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+191) |
| `drivers/ortak` | 215 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+209) |
| `drivers/pci` | 197 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+191) |
| `drivers/ps2` | 199 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+193) |
| `drivers/rpi` | 2 | rpi, u045_tavan |
| `drivers/ses` | 190 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+184) |
| `drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `drivers/smp` | 185 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+179) |
| `drivers/usb` | 198 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+192) |
| `drivers/uygulama` | 197 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+191) |
| `drivers/virtio` | 192 | ag104, ag105, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim (+186) |
| `drivers/zaman` | 197 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+191) |
| `examples/okur` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `examples/orta` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `examples/orta/defter` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `examples/orta/ders` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `examples/orta/duzen` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `examples/orta/markdown` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `examples/orta/rota` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `examples/orta/satranc` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `examples/orta/tablo` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `examples/orta/yorum` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `kütüphane` | 8 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim, bozma_taramasi (+2) |
| `runtime` | 198 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+192) |
| `runtime/kullanici/arm64` | 73 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+67) |
| `runtime/kullanici/arm64/parcalar` | 73 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+67) |
| `runtime/kullanici/ortak` | 155 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+149) |
| `runtime/kullanici/x86_64` | 155 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+149) |
| `runtime/kullanici/x86_64/parcalar` | 73 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+67) |
| `runtime/mimari/arm64` | 88 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+82) |
| `runtime/mimari/arm64/kullanici` | 154 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+148) |
| `runtime/mimari/arm64/rpi` | 49 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+43) |
| `runtime/mimari/x86_64` | 195 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+189) |
| `runtime/mimari/x86_64/kullanici` | 155 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+149) |
| `selfhost` | 278 | abi_imza, ag104, ag105, ag_kosum, alan_uyari, altin_cikti (+272) |
| `stdlib` | 212 | ag104, ag105, ag_kosum, altin_sonuc, anotasyon, arm_ag_yalitim (+206) |
| `stdlib/kripto` | 202 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+196) |
| `stdlib/kripto/cekirdek` | 202 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+196) |
| `stdlib/temel` | 180 | ag104, ag105, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+174) |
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
| `test/cg_korpus` | 174 | abi_imza, ag104, ag105, altin_cikti, altin_sonuc, anotasyon (+168) |
| `test/check_korpus` | 6 | altin_cikti, altin_sonuc, bozma_taramasi, codegen_bootstrap, kitap, modul_cifti |
| `test/cli_korpus` | 1 | cli_kahin |
| `test/crossfile` | 5 | altin_cikti, altin_sonuc, bozma_taramasi, modul_cifti, u045_tavan |
| `test/dilsinama110` | 3 | dil_tanimi, kitap, u045_tavan |
| `test/e4k` | 2 | e4k_bellek, u045_tavan |
| `test/eszamanli` | 2 | eszamanli_kosum, u045_tavan |
| `test/gomulu_korpus` | 5 | altin_cikti, altin_sonuc, bozma_taramasi, modul_cifti, u045_tavan |
| `test/gorev_rho` | 2 | gorev_rho, u045_tavan |
| `test/inceleme/10` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/inceleme/11` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/inceleme/12` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/inceleme/14` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/inceleme/2` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/inceleme/3` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/inceleme/4` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/inceleme/5` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/inceleme/6` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/inceleme/7` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/inceleme/8` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/inceleme/9` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/inceleme/c1` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/inceleme/h3` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/kaydirma` | 2 | sifir_bolme, u045_tavan |
| `test/kesirli132` | 46 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+40) |
| `test/kullanici` | 171 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+165) |
| `test/kullanici/kilavuz` | 2 | bm_x86_belge15, u045_tavan |
| `test/kullanici/parcalar` | 154 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+148) |
| `test/kullanici/tarayici` | 168 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+162) |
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
| `test/moduller/f005/sag` | 172 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+166) |
| `test/moduller/f005/sol` | 172 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+166) |
| `test/moduller/ic` | 5 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim |
| `test/moduller/test/ornekler` | 5 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim |
| `test/moduller/ye2` | 5 | alan_uyari, altin_cikti, altin_sonuc, arayuz, birim |
| `test/olcum` | 4 | eszamanli_kosum, stdlib_check, u045_tavan, x86_surucu_ssh |
| `test/olu_bolge` | 2 | olu_bolge, u045_tavan |
| `test/ornekler` | 212 | ag104, ag105, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+206) |
| `test/ornekler/eski` | 2 | altin_cikti, u045_tavan |
| `test/ornekler/gunluk122` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/buyuk` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/ciz` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/csv` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/defter` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/desen` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/duz` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/havuz` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/hesap` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/huffman` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/ini` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/kap` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/kesir` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/kuyruk` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/lz` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/matris` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/pgm` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/plan` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/rapor` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/rota` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/sablon` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/sanal` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/sar` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/satranc` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/sayac` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/ses` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/stok` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/sudoku` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/takvim` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/turnike` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/ornekler/gunluk122/yasam` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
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
| `test/tani_korpus123` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/tani_korpus123/test/ornekler/gunluk122/ciz` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/tani_korpus123/test/ornekler/gunluk122/kap` | 161 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+155) |
| `test/tasma` | 47 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+41) |
| `test/tutamac` | 2 | tutamac, u045_tavan |
| `test/uretken_acik` | 2 | u045_tavan, uretken |
| `test/vektor` | 2 | sifir_bolme, u045_tavan |
| `tests/drivers/acilis` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/acpi` | 5 | bm_x86_kapat, bm_x86_pci16, chatgpt_kopru, u045_tavan, x86_dsdt |
| `tests/drivers/ag` | 157 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+151) |
| `tests/drivers/ahci` | 3 | bm_x86_disk_hata, chatgpt_kopru, u045_tavan |
| `tests/drivers/bellek` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/blok` | 4 | bm_x86_disk, bm_x86_ramdisk, chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/d70` | 158 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+152) |
| `tests/drivers/dalga99` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/disk` | 61 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+55) |
| `tests/drivers/ekran` | 49 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+43) |
| `tests/drivers/ekran/veri` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/elf` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/elf/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/fs` | 50 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+44) |
| `tests/drivers/fs/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/girdi` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/gizli` | 157 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+151) |
| `tests/drivers/nvme` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/ortak` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/pci` | 3 | bm_x86_pci16, chatgpt_kopru, u045_tavan |
| `tests/drivers/ps2` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/rpi` | 2 | rpi, u045_tavan |
| `tests/drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/sinir` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/smp` | 3 | bm_x86_smp_kilit, chatgpt_kopru, u045_tavan |
| `tests/drivers/uart` | 37 | ag104, ag105, arm_bosta106, arm_http111, arm_kaynak_omru, arm_kesme111 (+31) |
| `tests/drivers/usb` | 50 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+44) |
| `tests/drivers/uygulama` | 48 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_bosta106, arm_fat32 (+42) |
| `tests/drivers/virtio` | 2 | surucu_kosum, u045_tavan |
| `tests/editor/ornekler` | 2 | editor_gramer, u045_tavan |
| `tests/qemu` | 178 | ag104, ag105, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_bosta106 (+172) |
| `tests/qemu/uygulama` | 152 | ag104, ag105, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_bosta106 (+146) |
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
| test_tumu | 389 | 0 |
| test_surucu_genis | 441 | 287 |
| test_dayaniklilik | 46 | 10 |
| Gerekçeli istisna | 94 | 2 |
