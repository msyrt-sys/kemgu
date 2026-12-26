# Kapı-Yüzey Haritası (ÜRETİLİR — elle düzenleme)

Yenilemek: `python3 tools/kapi/yuzey_haritasi.py --yaz` · denetim: `make calistir_kapi_yuzey`.
Her `.kem` dizini için onu okuyan kapılar. Dosya SAYISI bilerek yok: her yeni fikstür belgeyi bayatlatırdı
(D-869'da ölçüldü); "her dosya en az bir kapıca okunur" değişmezini kapının kendisi denetler.
U045 uyarı sayımı bu kapsam denetiminde ek bir ölçümdür.
(`test_tumu` altında; tarif + harness + `kullan` ithalatı izlenir — `tools/kapi/kapi_haritasi.py`).
Kapı listesi 6'dan uzunsa ilk 6'sı + kalan sayı gösterilir.

| dizin | kapı | kapılar |
|---|---|---|
| `boot/efi` | 146 | ag104, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk (+140) |
| `drivers/acilis` | 179 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+173) |
| `drivers/acpi` | 168 | ag104, alan_uyari, altin_cikti, altin_sonuc, arm_ag_yalitim, arm_bag_nesli (+162) |
| `drivers/ag` | 177 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+171) |
| `drivers/ahci` | 175 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+169) |
| `drivers/bellek` | 166 | ag104, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+160) |
| `drivers/blok` | 178 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+172) |
| `drivers/disk` | 174 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+168) |
| `drivers/duzenle` | 149 | ag104, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+143) |
| `drivers/ekran` | 193 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+187) |
| `drivers/elf` | 166 | ag104, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+160) |
| `drivers/fs` | 179 | ag104, alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim (+173) |
| `drivers/girdi` | 170 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+164) |
| `drivers/kripto` | 175 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+169) |
| `drivers/mavlink` | 174 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+168) |
| `drivers/nvme` | 175 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+169) |
| `drivers/ortak` | 189 | ag104, alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim (+183) |
| `drivers/pci` | 174 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+168) |
| `drivers/ps2` | 175 | ag104, alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim (+169) |
| `drivers/rpi` | 2 | rpi, u045_tavan |
| `drivers/ses` | 169 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+163) |
| `drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `drivers/smp` | 165 | ag104, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+159) |
| `drivers/usb` | 176 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+170) |
| `drivers/uygulama` | 174 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+168) |
| `drivers/virtio` | 172 | ag104, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+166) |
| `drivers/zaman` | 174 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+168) |
| `kütüphane` | 7 | alan_uyari, altin_cikti, altin_sonuc, birim, bozma_taramasi, modul_cifti (+1) |
| `runtime` | 175 | ag104, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+169) |
| `runtime/kullanici/arm64` | 54 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+48) |
| `runtime/kullanici/arm64/parcalar` | 54 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+48) |
| `runtime/kullanici/ortak` | 136 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+130) |
| `runtime/kullanici/x86_64` | 136 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+130) |
| `runtime/kullanici/x86_64/parcalar` | 54 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+48) |
| `runtime/mimari/arm64` | 69 | ag104, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+63) |
| `runtime/mimari/arm64/kullanici` | 135 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+129) |
| `runtime/mimari/arm64/rpi` | 29 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+23) |
| `runtime/mimari/x86_64` | 174 | ag104, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32 (+168) |
| `runtime/mimari/x86_64/kullanici` | 136 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+130) |
| `selfhost` | 247 | ag104, ag_kosum, alan_uyari, altin_cikti, altin_sonuc, anotasyon (+241) |
| `stdlib` | 184 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+178) |
| `stdlib/kripto` | 179 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+173) |
| `stdlib/kripto/cekirdek` | 179 | ag104, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum (+173) |
| `stdlib/temel` | 6 | check_kapisi, kitap, stdlib_check, stdlib_ithal, u045_tavan, x86_surucu_ssh |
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
| `test/cg_korpus` | 153 | ag104, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim, arm_bag_nesli (+147) |
| `test/check_korpus` | 6 | altin_cikti, altin_sonuc, bozma_taramasi, codegen_bootstrap, kitap, modul_cifti |
| `test/cli_korpus` | 1 | cli_kahin |
| `test/crossfile` | 5 | altin_cikti, altin_sonuc, bozma_taramasi, modul_cifti, u045_tavan |
| `test/e4k` | 2 | e4k_bellek, u045_tavan |
| `test/eszamanli` | 2 | eszamanli_kosum, u045_tavan |
| `test/gomulu_korpus` | 5 | altin_cikti, altin_sonuc, bozma_taramasi, modul_cifti, u045_tavan |
| `test/gorev_rho` | 2 | gorev_rho, u045_tavan |
| `test/kaydirma` | 2 | sifir_bolme, u045_tavan |
| `test/kullanici` | 150 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+144) |
| `test/kullanici/kilavuz` | 2 | bm_x86_belge15, u045_tavan |
| `test/kullanici/parcalar` | 135 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+129) |
| `test/kullanici/tarayici` | 147 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+141) |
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
| `test/moduller/f005/sag` | 152 | ag104, alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim (+146) |
| `test/moduller/f005/sol` | 152 | ag104, alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm_ag_yalitim (+146) |
| `test/moduller/ic` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/test/ornekler` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/moduller/ye2` | 4 | alan_uyari, altin_cikti, altin_sonuc, birim |
| `test/olcum` | 4 | eszamanli_kosum, stdlib_check, u045_tavan, x86_surucu_ssh |
| `test/olu_bolge` | 2 | olu_bolge, u045_tavan |
| `test/ornekler` | 190 | ag104, alan_uyari, altin_cikti, altin_sonuc, anotasyon, arm64_test (+184) |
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
| `test/stdlib` | 10 | altin_cikti, belge_kapisi, imza_tara, kripto_check, kripto_kosum, modul_cifti (+4) |
| `test/tahliye` | 3 | tahliye_dongu, tahliye_uret, u045_tavan |
| `test/tasma` | 28 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+22) |
| `test/vektor` | 2 | sifir_bolme, u045_tavan |
| `tests/drivers/acilis` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/acpi` | 5 | bm_x86_kapat, bm_x86_pci16, chatgpt_kopru, u045_tavan, x86_dsdt |
| `tests/drivers/ag` | 136 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+130) |
| `tests/drivers/ahci` | 3 | bm_x86_disk_hata, chatgpt_kopru, u045_tavan |
| `tests/drivers/bellek` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/blok` | 4 | bm_x86_disk, bm_x86_ramdisk, chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/bulanik/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/d70` | 137 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+131) |
| `tests/drivers/dalga99` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/disk` | 39 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+33) |
| `tests/drivers/ekran` | 30 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+24) |
| `tests/drivers/ekran/veri` | 3 | bm_x86_program15, chatgpt_kopru, u045_tavan |
| `tests/drivers/elf` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/elf/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/fs` | 31 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+25) |
| `tests/drivers/fs/veri` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/girdi` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/gizli` | 136 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+130) |
| `tests/drivers/nvme` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/ortak` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/pci` | 3 | bm_x86_pci16, chatgpt_kopru, u045_tavan |
| `tests/drivers/ps2` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/rpi` | 2 | rpi, u045_tavan |
| `tests/drivers/sim` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/sinir` | 2 | chatgpt_kopru, u045_tavan |
| `tests/drivers/smp` | 3 | bm_x86_smp_kilit, chatgpt_kopru, u045_tavan |
| `tests/drivers/uart` | 16 | ag104, arm_masa102, arm_masa103, arm_oturum104, arm_surec103, arm_yigin102 (+10) |
| `tests/drivers/usb` | 31 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+25) |
| `tests/drivers/uygulama` | 29 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk, arm_fd (+23) |
| `tests/drivers/virtio` | 2 | surucu_kosum, u045_tavan |
| `tests/editor/ornekler` | 2 | editor_gramer, u045_tavan |
| `tests/qemu` | 156 | ag104, altin_sonuc, arm_ag_yalitim, arm_bag_nesli, arm_fat32, arm_fat_kabuk (+150) |
| `tests/qemu/uygulama` | 134 | ag104, arm_ag_yalitim, arm_bag_nesli, arm_blok_bolum, arm_fat32, arm_fat_kabuk (+128) |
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
| test_tumu | 331 | 0 |
| test_surucu_genis | 439 | 288 |
| test_dayaniklilik | 12 | 9 |
| Gerekçeli istisna | 94 | 2 |
