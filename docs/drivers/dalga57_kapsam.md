# Dalga 57 · x86-64 konuk kabul ölçümü

Her .kem ayrı bir derleme birimidir. Konakta `build/codegen --llvm --mimari x86_64-none` çalışır. Ön uç tanısı ve boyut nedeniyle atlanan girdiler ayrıca sayılır. Geri kalan her dosyayı Spark üzerinde iki ayrı QEMU konuğunda C ve self-host ile kurulan `ir.elf` okur. Kabul, ELF yazımının başarıyla tamamlanmasıdır. Yürütme doğrulaması ayrı korpustadır. Ret sütununda aracın durduğu ilk satırın başı veya bağlanamayan çağrı görünür.

Tekrar için `bash tests/drivers/dalga54.sh kapsam 56 > build/tarama.log` ve `python3 tools/codex/dalga56_kapsam.py build/tarama.log` kullanın. İkinci günlük verilirse aynı kaynak kümesini karşılaştırır.

## Önce

192/384 kabul (%50.00). Konuğa verilen IR için 192/349 (%55.01). Ön uç reddi 32, boyut sınırı 3.

| İlk engel | Program |
|---|---:|
| `yapı tanımı` | 18 |
| `insertvalue` | 12 |
| `alloca %kdl_yetki` | 11 |
| `call @kdl_kanal_olustur` | 9 |
| `alloca double` | 8 |
| `main yok` | 8 |
| `call asm` | 6 |
| `call @kdl_gorev_basla_kapanis` | 6 |
| `and` | 5 |
| `load volatile` | 5 |

## Dosyalar

| Kaynak | Önce |
|---|---|
| `test/cg_korpus/cg1_aritmetik.kem` | `kabul` |
| `test/cg_korpus/cg1_bolme.kem` | `kabul` |
| `test/cg_korpus/cg1_cikarma.kem` | `kabul` |
| `test/cg_korpus/cg1_mod.kem` | `kabul` |
| `test/cg_korpus/cg1_sabit.kem` | `kabul` |
| `test/cg_korpus/cg2_bool_lit.kem` | `kabul` |
| `test/cg_korpus/cg2_buyuk.kem` | `kabul` |
| `test/cg_korpus/cg2_degil.kem` | `kabul` |
| `test/cg_korpus/cg2_esit.kem` | `kabul` |
| `test/cg_korpus/cg2_farkli.kem` | `kabul` |
| `test/cg_korpus/cg2_kucuk.kem` | `kabul` |
| `test/cg_korpus/cg2_neg.kem` | `kabul` |
| `test/cg_korpus/cg2_ve.kem` | `kabul` |
| `test/cg_korpus/cg2_veya.kem` | `kabul` |
| `test/cg_korpus/cg3_atama.kem` | `kabul` |
| `test/cg_korpus/cg3_iki.kem` | `kabul` |
| `test/cg_korpus/cg3_oku_yaz.kem` | `kabul` |
| `test/cg_korpus/cg3_yerel.kem` | `kabul` |
| `test/cg_korpus/cg3_zincir.kem` | `kabul` |
| `test/cg_korpus/cg4_elseif.kem` | `kabul` |
| `test/cg_korpus/cg4_gcd.kem` | `kabul` |
| `test/cg_korpus/cg4_if.kem` | `kabul` |
| `test/cg_korpus/cg4_ifelse.kem` | `kabul` |
| `test/cg_korpus/cg4_iken_dogru.kem` | `kabul` |
| `test/cg_korpus/cg4_while.kem` | `kabul` |
| `test/cg_korpus/cg5_fakt.kem` | `kabul` |
| `test/cg_korpus/cg5_fib.kem` | `kabul` |
| `test/cg_korpus/cg5_gcd.kem` | `kabul` |
| `test/cg_korpus/cg5_kare.kem` | `kabul` |
| `test/cg_korpus/cg5_topla.kem` | `kabul` |
| `test/cg_korpus/cg6_i64param.kem` | `kabul` |
| `test/cg_korpus/cg6_tam16.kem` | `%6 = add i16 %4, %5` |
| `test/cg_korpus/cg6_tam64.kem` | `kabul` |
| `test/cg_korpus/cg6_tam8_sext.kem` | `kabul` |
| `test/cg_korpus/cg6_trunc.kem` | `ön uç E004` |
| `test/cg_korpus/cg7a_birlestir.kem` | `kabul` |
| `test/cg_korpus/cg7a_esit.kem` | `kabul` |
| `test/cg_korpus/cg7a_metin_donus.kem` | `kabul` |
| `test/cg_korpus/cg7a_param_bayt.kem` | `kabul` |
| `test/cg_korpus/cg7a_turkce.kem` | `kabul` |
| `test/cg_korpus/cg7a_uzunluk.kem` | `kabul` |
| `test/cg_korpus/cg7b_alan_sira.kem` | `kabul` |
| `test/cg_korpus/cg7b_donus.kem` | `kabul` |
| `test/cg_korpus/cg7b_karisik.kem` | `kabul` |
| `test/cg_korpus/cg7b_nokta.kem` | `kabul` |
| `test/cg_korpus/cg7b_uc_alan.kem` | `kabul` |
| `test/cg_korpus/cg7c_coklu.kem` | `kabul` |
| `test/cg_korpus/cg7c_mutasyon.kem` | `kabul` |
| `test/cg_korpus/cg7c_nested.kem` | `kabul` |
| `test/cg_korpus/cg7c_ref_oku.kem` | `kabul` |
| `test/cg_korpus/cg8_boyut.kem` | `kabul` |
| `test/cg_korpus/cg8_indeks.kem` | `kabul` |
| `test/cg_korpus/cg8_indeks_yaz.kem` | `kabul` |
| `test/cg_korpus/cg8_literal.kem` | `kabul` |
| `test/cg_korpus/cg8_metin.kem` | `kabul` |
| `test/cg_korpus/cg8_struct_ref.kem` | `kabul` |
| `test/cg_korpus/cg8_temel.kem` | `kabul` |
| `test/cg_korpus/cg_adres_ifade.kem` | `kabul` |
| `test/cg_korpus/cg_alan_metin_esitlik.kem` | `%Dis = type { %Kutu$ptr }` |
| `test/cg_korpus/cg_annotasyonsuz_heap_dizi.kem` | `kabul` |
| `test/cg_korpus/cg_arg_param_genisletme.kem` | `kabul` |
| `test/cg_korpus/cg_asm_cok_diyez.kem` | `call void asm sideeffect "nop", "~{memory}"()` |
| `test/cg_korpus/cg_asm_cok_diyez_arm64.kem` | `ön uç AS001` |
| `test/cg_korpus/cg_asm_sablon_yuzde.kem` | `%3 = call i32 asm sideeffect "movl $$(101%1), $0", "=r"()` |
| `test/cg_korpus/cg_asm_sablon_yuzde_arm64.kem` | `ön uç AS001` |
| `test/cg_korpus/cg_bellek_kopyala.kem` | `%0 = alloca %kdl_yetki` |
| `test/cg_korpus/cg_bilinmeyen_eleman.kem` | `kabul` |
| `test/cg_korpus/cg_birim_deger.kem` | `%13 = call double @birim$double(ptr %3, double 2.5, i32 0)` |
| `test/cg_korpus/cg_bitop_kaydirma.kem` | `%12 = and i32 %10, %11` |
| `test/cg_korpus/cg_bolge_al.kem` | `%1 = alloca %kdl_yetki` |
| `test/cg_korpus/cg_bolge_al_hapsedilme.kem` | `%0 = alloca %kdl_yetki` |
| `test/cg_korpus/cg_bolge_bu.kem` | `define i64 @ciplak_bolge() noredzone {` |
| `test/cg_korpus/cg_bolge_kapali.kem` | `%3 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_bolge_ozet.kem` | `kabul` |
| `test/cg_korpus/cg_bos_donus.kem` | `kabul` |
| `test/cg_korpus/cg_c002_yapi_kurucu.kem` | `kabul` |
| `test/cg_korpus/cg_c003_sonuc_dizi.kem` | `kabul` |
| `test/cg_korpus/cg_c004_bayt_kopya.kem` | `%50 = sub i8 0, %49` |
| `test/cg_korpus/cg_c008_sonuc_donus.kem` | `kabul` |
| `test/cg_korpus/cg_c009_yerel.kem` | `kabul` |
| `test/cg_korpus/cg_c011_tam32_alan.kem` | `kabul` |
| `test/cg_korpus/cg_c6_001_alan.kem` | `kabul` |
| `test/cg_korpus/cg_c6_001_ic_ice.kem` | `kabul` |
| `test/cg_korpus/cg_c6_001_iki_alan.kem` | `kabul` |
| `test/cg_korpus/cg_c6_001_jenerik.kem` | `%Kutu$float = type {i64, float, i64}` |
| `test/cg_korpus/cg_c6_001_parametre.kem` | `kabul` |
| `test/cg_korpus/cg_c6_001_yerel.kem` | `kabul` |
| `test/cg_korpus/cg_c6_002_alan.kem` | `kabul` |
| `test/cg_korpus/cg_c6_002_ic_ice.kem` | `kabul` |
| `test/cg_korpus/cg_c6_002_parametre.kem` | `kabul` |
| `test/cg_korpus/cg_c6_002_yerel.kem` | `kabul` |
| `test/cg_korpus/cg_c6_003_alan.kem` | `kabul` |
| `test/cg_korpus/cg_c6_003_bos.kem` | `kabul` |
| `test/cg_korpus/cg_c6_003_ic_ice.kem` | `kabul` |
| `test/cg_korpus/cg_c6_003_isaretsiz.kem` | `kabul` |
| `test/cg_korpus/cg_c6_003_metin.kem` | `kabul` |
| `test/cg_korpus/cg_c6_003_parametre.kem` | `kabul` |
| `test/cg_korpus/cg_c6_003_yapi.kem` | `kabul` |
| `test/cg_korpus/cg_c6_003_yerel.kem` | `kabul` |
| `test/cg_korpus/cg_c6_004_baglam.kem` | `%6 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_c6_004_bos.kem` | `kabul` |
| `test/cg_korpus/cg_c6_004_dogrudan.kem` | `kabul` |
| `test/cg_korpus/cg_c6_004_yerel.kem` | `kabul` |
| `test/cg_korpus/cg_cast_literal_genislik.kem` | `kabul` |
| `test/cg_korpus/cg_cesit_bos_yuk.kem` | `kabul` |
| `test/cg_korpus/cg_cesit_dizi_agregat.kem` | `kabul` |
| `test/cg_korpus/cg_cesit_dizi_payload.kem` | `kabul` |
| `test/cg_korpus/cg_cesit_enum.kem` | `kabul` |
| `test/cg_korpus/cg_cesit_ic_ayirici.kem` | `kabul` |
| `test/cg_korpus/cg_cesit_mantiksal_yuk.kem` | `kabul` |
| `test/cg_korpus/cg_cesit_payload.kem` | `kabul` |
| `test/cg_korpus/cg_ciplak.kem` | `@g_next = internal global i64 0` |
| `test/cg_korpus/cg_ciplak_islev_degeri.kem` | `define i64 @fark(i64 %a0, i64 %a1) noredzone {` |
| `test/cg_korpus/cg_dar_eleman_kapasite.kem` | `kabul` |
| `test/cg_korpus/cg_deref_donusturme.kem` | `%12 = ptrtoint ptr %11 to i64` |
| `test/cg_korpus/cg_deref_donusum_pointee.kem` | `%3 = load volatile ptr, ptr %0` |
| `test/cg_korpus/cg_deref_genislik.kem` | `%10 = load volatile i8, ptr %9` |
| `test/cg_korpus/cg_deref_pointer.kem` | `ön uç T001` |
| `test/cg_korpus/cg_deref_volatile.kem` | `define i32 @ham_oku(ptr %a0) noredzone {` |
| `test/cg_korpus/cg_deref_yaz_genislik.kem` | `store volatile i64 0, ptr %14` |
| `test/cg_korpus/cg_disa.kem` | `kabul` |
| `test/cg_korpus/cg_dizi_atama_eleman.kem` | `%16 = bitcast double 0.0 to i64` |
| `test/cg_korpus/cg_dizi_dar_eleman.kem` | `kabul` |
| `test/cg_korpus/cg_dizi_eleman_isaretsiz.kem` | `call void asm sideeffect "lfence", "~{memory}"()` |
| `test/cg_korpus/cg_dizi_literal_cikarsama.kem` | `%5 = alloca double` |
| `test/cg_korpus/cg_dizi_olustur_8bayt.kem` | `%3 = alloca double` |
| `test/cg_korpus/cg_dizi_olustur_cagri.kem` | `kabul` |
| `test/cg_korpus/cg_dizi_olustur_sozlesmesi.kem` | `@sayac = internal global i32 0` |
| `test/cg_korpus/cg_dizi_olustur_yapi_baglam.kem` | `kabul` |
| `test/cg_korpus/cg_dizi_secimlik_yapici.kem` | `kabul` |
| `test/cg_korpus/cg_dizi_yaz_genislik.kem` | `%41 = bitcast float 1.0 to i32` |
| `test/cg_korpus/cg_dondur.kem` | `kabul` |
| `test/cg_korpus/cg_dongu_yapi_yigin.kem` | `kabul` |
| `test/cg_korpus/cg_donustur_ref_sizinti.kem` | `define i32 @literal(ptr %a0) noredzone {` |
| `test/cg_korpus/cg_dosya_bayt_dizin.kem` | `%2 = call ptr @kdl_dosya_gecersiz()` |
| `test/cg_korpus/cg_dtam64_ust_yari.kem` | `kabul` |
| `test/cg_korpus/cg_escape_bag_dongusu.kem` | `kabul` |
| `test/cg_korpus/cg_esles_referans_cesit.kem` | `kabul` |
| `test/cg_korpus/cg_esles_tamsayi.kem` | `kabul` |
| `test/cg_korpus/cg_f002_yapici_hedef.kem` | `kabul` |
| `test/cg_korpus/cg_f003_alan_bayt.kem` | `%19 = sub i8 0, %18` |
| `test/cg_korpus/cg_f004_sonuc_cesit.kem` | `kabul` |
| `test/cg_korpus/cg_float_cast.kem` | `%1 = alloca double` |
| `test/cg_korpus/cg_generic_bound_metot.kem` | `call void @llvm.trap()` |
| `test/cg_korpus/cg_generic_cesit.kem` | `kabul` |
| `test/cg_korpus/cg_generic_dizi_cikarsama.kem` | `al_ilk$i64(ptr %3, ptr %8, i32 0)` |
| `test/cg_korpus/cg_generic_mono.kem` | `%0 = alloca double` |
| `test/cg_korpus/cg_generic_sonuc_ptr.kem` | `kabul` |
| `test/cg_korpus/cg_generic_uygula_metot.kem` | `%Kutu$float = type {float}` |
| `test/cg_korpus/cg_generic_yapi.kem` | `%Kutu$float = type {float, i32}` |
| `test/cg_korpus/cg_generic_yapi_deger.kem` | `%Kutu$float = type {float}` |
| `test/cg_korpus/cg_gorece_yol.kem` | `kabul` |
| `test/cg_korpus/cg_gorev_bagli_kapanis.kem` | `%4 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_gorev_baslat.kem` | `%2 = call ptr @kdl_gorev_basla_kapanis(ptr @lambda_0, ptr @lambda_0, p` |
| `test/cg_korpus/cg_gorev_capture.kem` | `%3 = call ptr @malloc(i64 ptrtoint (ptr getelementptr ({ i32 }, ptr nu` |
| `test/cg_korpus/cg_gorev_desen_ic_tip.kem` | `%2 = call ptr @kdl_gorev_basla_kapanis(ptr @lambda_0, ptr @lambda_0, p` |
| `test/cg_korpus/cg_gorev_i64_daralt.kem` | `%3 = call ptr @kdl_gorev_basla_kapanis(ptr @lambda_0, ptr @lambda_0, p` |
| `test/cg_korpus/cg_gorev_kanal.kem` | `%3 = call ptr @kdl_kanal_olustur(i32 2)` |
| `test/cg_korpus/cg_gorev_lambda_blok.kem` | `%3 = call ptr @kdl_gorev_basla_kapanis(ptr @lambda_0, ptr @lambda_0, p` |
| `test/cg_korpus/cg_gorev_ver_ic_ice.kem` | `%3 = call ptr @malloc(i64 ptrtoint (ptr getelementptr ({ i32 }, ptr nu` |
| `test/cg_korpus/cg_guvensiz.kem` | `kabul` |
| `test/cg_korpus/cg_ham_isaretci_indeks.kem` | `%1 = alloca %kdl_yetki` |
| `test/cg_korpus/cg_ham_pointer.kem` | `%4 = inttoptr i32 42 to ptr` |
| `test/cg_korpus/cg_ic_ice_alan_dizi.kem` | `%20 = bitcast double 2.5 to i64` |
| `test/cg_korpus/cg_ic_ice_alan_dizi_eleman.kem` | `kabul` |
| `test/cg_korpus/cg_ic_ice_dizi_metin.kem` | `kabul` |
| `test/cg_korpus/cg_ic_ice_generic_yapi.kem` | `%Kutu$float = type {float}` |
| `test/cg_korpus/cg_ic_ice_kapanis_alan.kem` | `%6 = insertvalue { ptr, ptr } undef, ptr @iki, 0` |
| `test/cg_korpus/cg_icin_dongu.kem` | `kabul` |
| `test/cg_korpus/cg_icin_koleksiyon.kem` | `%114 = icmp eq ptr %112, %113` |
| `test/cg_korpus/cg_ifsa_isaretsiz.kem` | `call void asm sideeffect "lfence", "~{memory}"()` |
| `test/cg_korpus/cg_indeks_atama_dizi_literal.kem` | `kabul` |
| `test/cg_korpus/cg_ipa_param_tutmaz.kem` | `kabul` |
| `test/cg_korpus/cg_isaretci_alan_yaz.kem` | `%36 = load volatile %Konum, ptr %35` |
| `test/cg_korpus/cg_isaretsiz_alan.kem` | `%5 = udiv i8 %4, 4` |
| `test/cg_korpus/cg_isaretsiz_kaydir_kars.kem` | `%5 = icmp uge i8 %4, 8` |
| `test/cg_korpus/cg_isaretsiz_temel.kem` | `%13 = udiv i8 %10, %11` |
| `test/cg_korpus/cg_islev_deger_ic_ice.kem` | `%6 = icmp eq ptr %4, null` |
| `test/cg_korpus/cg_kanal_kacan_uc.kem` | `%2 = call ptr @kdl_kanal_olustur(i32 2)` |
| `test/cg_korpus/cg_kanal_metin.kem` | `%4 = call ptr @kdl_kanal_olustur(i32 2)` |
| `test/cg_korpus/cg_kanal_omru.kem` | `%3 = call ptr @kdl_kanal_olustur(i32 2)` |
| `test/cg_korpus/cg_kanal_param.kem` | `%3 = call ptr @kdl_kanal_olustur(i32 2)` |
| `test/cg_korpus/cg_kanal_tam64.kem` | `%4 = call ptr @kdl_kanal_olustur(i32 2)` |
| `test/cg_korpus/cg_kanal_temel.kem` | `%3 = call ptr @kdl_kanal_olustur(i32 4)` |
| `test/cg_korpus/cg_kanal_yon.kem` | `%5 = call ptr @kdl_kanal_olustur(i32 2)` |
| `test/cg_korpus/cg_kapanis_annotsuz.kem` | `%3 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_kapanis_dizi.kem` | `%7 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_kapanis_env_bolge.kem` | `%3 = call ptr @kdl_bolge_ayir(ptr %1, i64 ptrtoint (ptr getelementptr` |
| `test/cg_korpus/cg_kapanis_golge.kem` | `%6 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_kapanis_lineer.kem` | `%3 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_kapanis_metin.kem` | `%5 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_kapanis_temel.kem` | `%7 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_kapanis_tip_kaybi.kem` | `%12 = call ptr @kdl_bolge_ayir(ptr %10, i64 ptrtoint (ptr getelementpt` |
| `test/cg_korpus/cg_kapanis_yakalanan_dizi.kem` | `%6 = call ptr @kdl_bolge_ayir(ptr %3, i64 ptrtoint (ptr getelementptr` |
| `test/cg_korpus/cg_kapanis_yapi_alani.kem` | `%4 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_kapsam_shadow.kem` | `kabul` |
| `test/cg_korpus/cg_kapsam_shadow_dongu.kem` | `kabul` |
| `test/cg_korpus/cg_kapsayici_esles_donus.kem` | `define double @kesirli_ver(ptr %rho, i32 %a0) noredzone {` |
| `test/cg_korpus/cg_karakter_literal.kem` | `call void @kdl_yaz_karakter(i32 52)` |
| `test/cg_korpus/cg_kesirli32_negatif_literal.kem` | `%0 = alloca float` |
| `test/cg_korpus/cg_kesirli32_sabit.kem` | `%Nokta = type { float, float }` |
| `test/cg_korpus/cg_kesirli_dizi.kem` | `define double @topla_indeks(ptr %rho, ptr %a0) noredzone {` |
| `test/cg_korpus/cg_kesirli_double.kem` | `%0 = alloca double` |
| `test/cg_korpus/cg_kesirli_metin.kem` | `%3 = call ptr @kdl_kesirli_metin(double 0.1)` |
| `test/cg_korpus/cg_kesirli_ustel.kem` | `%0 = alloca double` |
| `test/cg_korpus/cg_kod_metin.kem` | `%40 = call i1 @kdl_kod_gecerli(i32 0)` |
| `test/cg_korpus/cg_kuresel.kem` | `@g_val = internal global i32 0` |
| `test/cg_korpus/cg_kuresel_adres.kem` | `@olcek = internal global i64 349` |
| `test/cg_korpus/cg_kuresel_atama_genislik.kem` | `@g64 = internal global i64 0` |
| `test/cg_korpus/cg_kuresel_yerel_golge.kem` | `@x = internal global i32 1` |
| `test/cg_korpus/cg_lineer_ic_ice.kem` | `kabul` |
| `test/cg_korpus/cg_lineer_intrinsic.kem` | `kabul` |
| `test/cg_korpus/cg_literal_yukseltme.kem` | `kabul` |
| `test/cg_korpus/cg_metin_esitlik.kem` | `%24 = xor i1 %23, true` |
| `test/cg_korpus/cg_metin_esitlik_generic.kem` | `kabul` |
| `test/cg_korpus/cg_metin_kesirli.kem` | `%4 = call double @kdl_metin_kesirli(ptr %3)` |
| `test/cg_korpus/cg_metin_literal_konumlar.kem` | `kabul` |
| `test/cg_korpus/cg_metot_arg_genislik.kem` | `kabul` |
| `test/cg_korpus/cg_metot_ozgen.kem` | `kabul` |
| `test/cg_korpus/cg_modul.kem` | `kabul` |
| `test/cg_korpus/cg_modul_alias.kem` | `kabul` |
| `test/cg_korpus/cg_modul_capraz.kem` | `kabul` |
| `test/cg_korpus/cg_modul_generic.kem` | `%0 = alloca double` |
| `test/cg_korpus/cg_modul_mangle.kem` | `kabul` |
| `test/cg_korpus/cg_modul_transitif.kem` | `kabul` |
| `test/cg_korpus/cg_mono_cesit_metin.kem` | `kabul` |
| `test/cg_korpus/cg_mono_cesit_payload_yapi.kem` | `%Ic$float = type {float}` |
| `test/cg_korpus/cg_mono_coklu.kem` | `%Kutu$float = type {float}` |
| `test/cg_korpus/cg_mono_nested_yapi.kem` | `%Ic$float = type {float}` |
| `test/cg_korpus/cg_mono_ref.kem` | `%Kutu$float = type {float, i32}` |
| `test/cg_korpus/cg_mono_ver_ctx.kem` | `%Kutu$float = type {float}` |
| `test/cg_korpus/cg_mono_yapi_field_cesit.kem` | `%Kap$float = type {{i8, float}}` |
| `test/cg_korpus/cg_mono_yapi_metin.kem` | `%Kutu$float = type {float}` |
| `test/cg_korpus/cg_negatif_sabit.kem` | `kabul` |
| `test/cg_korpus/cg_nitelikli_cesit_deger.kem` | `kabul` |
| `test/cg_korpus/cg_pointee_isaret.kem` | `%9 = load volatile i8, ptr %8` |
| `test/cg_korpus/cg_red_dizi_eleman_cagri.kem` | `ön uç codegen` |
| `test/cg_korpus/cg_red_icin_koleksiyon.kem` | `ön uç T027` |
| `test/cg_korpus/cg_ref_alici.kem` | `kabul` |
| `test/cg_korpus/cg_ref_yerel_alan.kem` | `kabul` |
| `test/cg_korpus/cg_rho_sahip_confined.kem` | `%3 = call ptr @kdl_gorev_basla_kapanis(ptr @lambda_0, ptr @lambda_0, p` |
| `test/cg_korpus/cg_rho_sahip_kacis.kem` | `%6 = ptrtoint ptr %5 to i64` |
| `test/cg_korpus/cg_sabitsure.kem` | `call void asm sideeffect "lfence", "~{memory}"()` |
| `test/cg_korpus/cg_sabitsure_genislik.kem` | `call void asm sideeffect "lfence", "~{memory}"()` |
| `test/cg_korpus/cg_sabitsure_kaydirma_dtam8.kem` | `%19 = and i32 %18, 255` |
| `test/cg_korpus/cg_sabitsure_mantiksal_donus.kem` | `call void asm sideeffect "lfence", "~{memory}"()` |
| `test/cg_korpus/cg_sabitsure_yukseltme.kem` | `%3 = add i8 %2, 1` |
| `test/cg_korpus/cg_satirici_asm.kem` | `%5 = call { i32, i32 } asm sideeffect "mov $2, $0\0Aadd $$2, $0\0Amov` |
| `test/cg_korpus/cg_satirici_asm_alan.kem` | `%15 = call { i64, i32, i32 } asm sideeffect "mov $$8589934592, $0\0Amo` |
| `test/cg_korpus/cg_satirici_asm_alan_arm64.kem` | `ön uç AS001` |
| `test/cg_korpus/cg_satirici_asm_arm64.kem` | `ön uç AS001` |
| `test/cg_korpus/cg_secimlik.kem` | `kabul` |
| `test/cg_korpus/cg_secimlik_dizi_icin.kem` | `kabul` |
| `test/cg_korpus/cg_semafor_bariyer.kem` | `%4 = call ptr @kdl_semafor_olustur(i32 2)` |
| `test/cg_korpus/cg_simd_vektor.kem` | `%0 = alloca <4 x float>` |
| `test/cg_korpus/cg_skaler_deref.kem` | `%10 = load volatile i8, ptr %9` |
| `test/cg_korpus/cg_skaler_ref.kem` | `kabul` |
| `test/cg_korpus/cg_sonuc.kem` | `kabul` |
| `test/cg_korpus/cg_sonuc_dizi_isaretsiz.kem` | `kabul` |
| `test/cg_korpus/cg_sonuc_mantiksal_yuva.kem` | `kabul` |
| `test/cg_korpus/cg_tam_metin.kem` | `kdl_metin_tam(ptr %33)` |
| `test/cg_korpus/cg_turbofish.kem` | `kabul` |
| `test/cg_korpus/cg_turkce_tip_adi.kem` | `kabul` |
| `test/cg_korpus/cg_uaf_kacis_matrisi.kem` | `kabul` |
| `test/cg_korpus/cg_ust_duzey_sabit.kem` | `%3 = and i32 %2, 32` |
| `test/cg_korpus/cg_uygula_metot_cozum.kem` | `kabul` |
| `test/cg_korpus/cg_uzun_kesirli_literal.kem` | `%0 = alloca double` |
| `test/cg_korpus/cg_uzun_metin_parca.kem` | `kabul` |
| `test/cg_korpus/cg_yapi_dizi.kem` | `kabul` |
| `test/cg_korpus/cg_yapici_baglam.kem` | `kabul` |
| `test/cg_korpus/cg_yapici_literal_genislik.kem` | `kabul` |
| `test/cg_korpus/cg_yazdir_hata.kem` | `kabul` |
| `test/cg_korpus/cg_yerlesik_ad_eslemesi.kem` | `%7 = call ptr @malloc(i32 64)` |
| `test/cg_korpus/cg_yerlesik_golge.kem` | `define void @kilit_al(i64 %a0) noredzone {` |
| `test/cg_korpus/cg_yetki.kem` | `define i32 @kullan_yetki(ptr %rho, %kdl_yetki %a0) noredzone {` |
| `test/cg_korpus/cgmodul_mat.kem` | `main yok` |
| `test/cg_korpus/cgmodul_zincir.kem` | `main yok` |
| `test/cg_korpus/d3_yetki_odunc.kem` | `%2 = alloca %kdl_yetki` |
| `test/ornekler/01_merhaba.kem` | `kabul` |
| `test/ornekler/02_degisken_tip.kem` | `kabul` |
| `test/ornekler/03_kontrol.kem` | `kabul` |
| `test/ornekler/04_islev.kem` | `%9 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/ornekler/05_yapi.kem` | `%Kutu$float = type {float, i32}` |
| `test/ornekler/06_secimlik.kem` | `kabul` |
| `test/ornekler/07_linear.kem` | `kabul` |
| `test/ornekler/08_bolge.kem` | `kabul` |
| `test/ornekler/09_arm64.kem` | `%6 = and i64 %5, 4095` |
| `test/ornekler/10_cesit_ast.kem` | `kabul` |
| `test/ornekler/11_yorumlayici.kem` | `kabul` |
| `test/ornekler/12_metin_tokenizer.kem` | `kabul` |
| `test/ornekler/13_token_akisi.kem` | `kabul` |
| `test/ornekler/14_oncelikli_ayristirici.kem` | `kabul` |
| `test/ornekler/15_agac_insa.kem` | `kabul` |
| `test/ornekler/16_degiskenli_dil.kem` | `kabul` |
| `test/ornekler/17_kontrol_dili.kem` | `kabul` |
| `test/ornekler/18_fonksiyon_dili.kem` | `IR > 64 KiB` |
| `test/ornekler/bignum_selfhost.kem` | `call void @kdl_yazdir_isaretsiz_tam64(i64 %22)` |
| `test/ornekler/cesit_ic_secimlik.kem` | `kabul` |
| `test/ornekler/codegen_kullanici_dizi_oncelik.kem` | `kabul` |
| `test/ornekler/diag_heap_yaz_linkli.kem` | `kabul` |
| `test/ornekler/dizi_atama.kem` | `kabul` |
| `test/ornekler/dizi_literal_genislik.kem` | `kabul` |
| `test/ornekler/dizi_referans_param.kem` | `%1 = load ptr, ptr %a0` |
| `test/ornekler/dizi_toplam.kem` | `kabul` |
| `test/ornekler/dizi_turetilmis_taban.kem` | `kabul` |
| `test/ornekler/dizi_yapi_eleman.kem` | `kabul` |
| `test/ornekler/dongu_toplam.kem` | `kabul` |
| `test/ornekler/drone_kontrol.kem` | `%PIDDurum = type { float, float }` |
| `test/ornekler/eslesme.kem` | `main yok` |
| `test/ornekler/f002_yapici_hedef.kem` | `define i32 @test.cg_korpus.cg_f002_yapici_hedef.main() noredzone {` |
| `test/ornekler/f004_sonuc_cesit.kem` | `define i32 @test.cg_korpus.cg_f004_sonuc_cesit.main() noredzone {` |
| `test/ornekler/f005_modul_cakisma.kem` | `kabul` |
| `test/ornekler/fib_recursive.kem` | `kabul` |
| `test/ornekler/fibonacci.kem` | `main yok` |
| `test/ornekler/fizzbuzz_toplam.kem` | `kabul` |
| `test/ornekler/gorev_temel.kem` | `%2 = call ptr @kdl_gorev_basla_kapanis(ptr @lambda_0, ptr @lambda_0, p` |
| `test/ornekler/hasta.kem` | `main yok` |
| `test/ornekler/hello.kem` | `puts(ptr %2)` |
| `test/ornekler/icice_dizi.kem` | `kabul` |
| `test/ornekler/icin_yigin_dizi.kem` | `%37 = icmp eq ptr %35, %36` |
| `test/ornekler/istatistik_demo.kem` | `kabul` |
| `test/ornekler/kanal_mesaj.kem` | `%5 = call ptr @kdl_kanal_olustur(i32 2)` |
| `test/ornekler/kem_asm_kernel.kem` | `ön uç AS001` |
| `test/ornekler/kem_cekirdek_min.kem` | `kabul` |
| `test/ornekler/kem_dizi_kernel.kem` | `kabul` |
| `test/ornekler/kem_heap.kem` | `%1 = alloca %kdl_yetki` |
| `test/ornekler/kem_hesap_kernel.kem` | `kabul` |
| `test/ornekler/kem_kullanici.kem` | `ön uç AS001` |
| `test/ornekler/kem_malloc.kem` | `@kem_bump = internal global i64 0` |
| `test/ornekler/kem_mmio_ham.kem` | `%5 = inttoptr i64 %4 to ptr` |
| `test/ornekler/kem_mmio_kernel.kem` | `%0 = alloca %kdl_yetki` |
| `test/ornekler/kem_os.kem` | `ön uç T002` |
| `test/ornekler/kem_os_algoritma.kem` | `IR > 64 KiB` |
| `test/ornekler/kem_os_cekirdek_ortak.kem` | `ön uç T002` |
| `test/ornekler/kem_os_iz_adlari.kem` | `define i64 @iz_ad_tablo() noredzone {` |
| `test/ornekler/kem_os_kabuk_ikame.kem` | `main yok` |
| `test/ornekler/kem_os_kilavuz_indeks.kem` | `main yok` |
| `test/ornekler/kem_os_resim.kem` | `IR > 64 KiB` |
| `test/ornekler/kem_os_vfs_ortak.kem` | `ön uç T011` |
| `test/ornekler/kem_os_x86.kem` | `ön uç T002` |
| `test/ornekler/kem_os_x86_ahci.kem` | `ön uç T002` |
| `test/ornekler/kem_os_x86_blok.kem` | `ön uç T011` |
| `test/ornekler/kem_os_x86_blok_ortak.kem` | `ön uç T002` |
| `test/ornekler/kem_os_x86_ekran.kem` | `ön uç T002` |
| `test/ornekler/kem_os_x86_guc.kem` | `ön uç T002` |
| `test/ornekler/kem_os_x86_heap_uzat.kem` | `ön uç T002` |
| `test/ornekler/kem_os_x86_istisna.kem` | `ön uç T002` |
| `test/ornekler/kem_os_x86_kabuk.kem` | `ön uç T011` |
| `test/ornekler/kem_os_x86_nvme.kem` | `ön uç T002` |
| `test/ornekler/kem_os_x86_panik.kem` | `ön uç T002` |
| `test/ornekler/kem_os_x86_ps2.kem` | `ön uç T002` |
| `test/ornekler/kem_os_x86_surec_abi.kem` | `ön uç T002` |
| `test/ornekler/kem_os_x86_tahliye.kem` | `ön uç T002` |
| `test/ornekler/kem_os_x86_uefi.kem` | `ön uç T011` |
| `test/ornekler/kem_os_x86_usb.kem` | `ön uç T002` |
| `test/ornekler/kem_os_x86_vfs_ortak.kem` | `ön uç T011` |
| `test/ornekler/kem_pointer.kem` | `%4 = inttoptr i64 %3 to ptr` |
| `test/ornekler/kernel.kem` | `%6 = and i64 %5, 4095` |
| `test/ornekler/kernel_dizi.kem` | `kabul` |
| `test/ornekler/kisa_devre.kem` | `kabul` |
| `test/ornekler/kisitli_generic.kem` | `%Kutu$float = type {float}` |
| `test/ornekler/lineer_closure.kem` | `%3 = call ptr @kdl_bolge_ayir(ptr %1, i64 ptrtoint (ptr getelementptr` |
| `test/ornekler/lineer_hata.kem` | `ön uç LR002` |
| `test/ornekler/lineer_temel.kem` | `main yok` |
| `test/ornekler/matris_carpim.kem` | `define float @satir_carp(ptr %rho, <4 x float> %a0, <4 x float> %a1) nor` |
| `test/ornekler/metin_isleme_demo.kem` | `kabul` |
| `test/ornekler/mmio_smoke.kem` | `define %kdl_yetki @mmio_status_yaz(ptr %rho, %kdl_yetki %a0, i32 %a1) no` |
| `test/ornekler/mutlak.kem` | `kabul` |
| `test/ornekler/nokta_yapi.kem` | `kabul` |
| `test/ornekler/nonascii_ad.kem` | `kabul` |
| `test/ornekler/otp_cli.kem` | `%5 = call i32 @kdl_arg_sayi()` |
| `test/ornekler/sha256_selfhost.kem` | `%12 = or i32 %6, %11` |
| `test/ornekler/sifrele_dosya.kem` | `ön uç T002` |
| `test/ornekler/siralama_demo.kem` | `kabul` |
| `test/ornekler/toplama.kem` | `kabul` |
| `test/ornekler/uart_echo.kem` | `%3 = call i32 @kdl_oku_karakter()` |
| `test/ornekler/uart_merhaba.kem` | `kabul` |
| `test/ornekler/uygula_metod.kem` | `kabul` |
| `test/ornekler/virtio_blk_config_selfhost.kem` | `%0 = alloca %kdl_yetki` |
| `test/ornekler/virtio_net_mac_selfhost.kem` | `%0 = alloca %kdl_yetki` |
| `test/ornekler/virtio_net_selfhost.kem` | `%0 = alloca %kdl_yetki` |
| `test/ornekler/virtio_selfhost.kem` | `%0 = alloca %kdl_yetki` |
| `test/ornekler/virtio_selfhost_rw.kem` | `define %kdl_yetki @status_yaz(ptr %rho, %kdl_yetki %a0, i64 %a1, i32 %a2` |
| `test/ornekler/yapilar.kem` | `%Kutu$float = type {float, i32}` |
