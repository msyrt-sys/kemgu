# Dalga 56 · x86-64 konuk kabul ölçümü

Her .kem ayrı bir derleme birimidir. Konakta `build/codegen --llvm --mimari x86_64-none` çalışır. Ön uç tanısı ve 64 KiB giriş sınırı ayrıca sayılır. Geri kalan her dosyayı Spark üzerinde iki ayrı QEMU konuğunda C ve self-host ile kurulan `ir.elf` okur. Kabul, ELF yazımının başarıyla tamamlanmasıdır. Yürütme doğrulaması ayrı korpustadır. Ret sütununda aracın durduğu ilk satırın başı veya bağlanamayan çağrı görünür.

Tekrar için `bash tests/drivers/dalga54.sh kapsam 56 > build/tarama.log` ve `python3 tools/codex/dalga56_kapsam.py build/tarama.log` kullanın. İkinci günlük verilirse aynı kaynak kümesini karşılaştırır.

## Önce

49/384 kabul (%12.76). 64 KiB sınırına uyan IR için 49/349 (%14.04). Ön uç reddi 32, boyut sınırı 3.

| İlk engel | Program |
|---|---:|
| `yapı tanımı` | 102 |
| `alloca ptr` | 43 |
| `define i32` | 29 |
| `define i1` | 12 |
| `define ptr` | 11 |
| `define {i8,` | 11 |
| `alloca %kdl_yetki` | 10 |
| `define i64` | 6 |
| `alloca double` | 6 |
| `alloca i8` | 5 |

## Sonra

192/384 kabul (%50.00). 64 KiB sınırına uyan IR için 192/349 (%55.01). Ön uç reddi 32, boyut sınırı 3.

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

## Değişim

143 yeni kabul, 0 kayıp. Tüm kaynaklarda fark +37.24 yüzde puan.

## Dosyalar

| Kaynak | Önce | Sonra |
|---|---|---|
| `test/cg_korpus/cg1_aritmetik.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg1_bolme.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg1_cikarma.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg1_mod.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg1_sabit.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg2_bool_lit.kem` | `define i1 @main() noredzone {` | `kabul` |
| `test/cg_korpus/cg2_buyuk.kem` | `define i1 @main() noredzone {` | `kabul` |
| `test/cg_korpus/cg2_degil.kem` | `define i1 @main() noredzone {` | `kabul` |
| `test/cg_korpus/cg2_esit.kem` | `define i1 @main() noredzone {` | `kabul` |
| `test/cg_korpus/cg2_farkli.kem` | `define i1 @main() noredzone {` | `kabul` |
| `test/cg_korpus/cg2_kucuk.kem` | `define i1 @main() noredzone {` | `kabul` |
| `test/cg_korpus/cg2_neg.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg2_ve.kem` | `define i1 @main() noredzone {` | `kabul` |
| `test/cg_korpus/cg2_veya.kem` | `define i1 @main() noredzone {` | `kabul` |
| `test/cg_korpus/cg3_atama.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg3_iki.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg3_oku_yaz.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg3_yerel.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg3_zincir.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg4_elseif.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg4_gcd.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg4_if.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg4_ifelse.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg4_iken_dogru.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg4_while.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg5_fakt.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg5_fib.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg5_gcd.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg5_kare.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg5_topla.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg6_i64param.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg6_tam16.kem` | `%0 = alloca i16` | `%6 = add i16 %4, %5` |
| `test/cg_korpus/cg6_tam64.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg6_tam8_sext.kem` | `%0 = alloca i8` | `kabul` |
| `test/cg_korpus/cg6_trunc.kem` | `ön uç E004` | `ön uç E004` |
| `test/cg_korpus/cg7a_birlestir.kem` | `%4 = call ptr @kdl_metin_birlestir(ptr %2, ptr %3)` | `kabul` |
| `test/cg_korpus/cg7a_esit.kem` | `define i1 @main() noredzone {` | `kabul` |
| `test/cg_korpus/cg7a_metin_donus.kem` | `define ptr @selam(ptr %rho) noredzone {` | `kabul` |
| `test/cg_korpus/cg7a_param_bayt.kem` | `define i32 @ilk(ptr %rho, ptr %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg7a_turkce.kem` | `%3 = call i32 @kdl_metin_uzunluk(ptr %2)` | `kabul` |
| `test/cg_korpus/cg7a_uzunluk.kem` | `%3 = call i32 @kdl_metin_uzunluk(ptr %2)` | `kabul` |
| `test/cg_korpus/cg7b_alan_sira.kem` | `%P = type { i32, i32 }` | `kabul` |
| `test/cg_korpus/cg7b_donus.kem` | `%N = type { i32 }` | `kabul` |
| `test/cg_korpus/cg7b_karisik.kem` | `%K = type { i64, i32 }` | `kabul` |
| `test/cg_korpus/cg7b_nokta.kem` | `%Nokta = type { i32, i32 }` | `kabul` |
| `test/cg_korpus/cg7b_uc_alan.kem` | `%Uc = type { i32, i32, i32 }` | `kabul` |
| `test/cg_korpus/cg7c_coklu.kem` | `%K = type { i32, i32 }` | `kabul` |
| `test/cg_korpus/cg7c_mutasyon.kem` | `%S = type { i32 }` | `kabul` |
| `test/cg_korpus/cg7c_nested.kem` | `%N = type { i32 }` | `kabul` |
| `test/cg_korpus/cg7c_ref_oku.kem` | `%Nokta = type { i32, i32 }` | `kabul` |
| `test/cg_korpus/cg8_boyut.kem` | `%0 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg8_indeks.kem` | `%0 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg8_indeks_yaz.kem` | `%0 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg8_literal.kem` | `%0 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg8_metin.kem` | `%0 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg8_struct_ref.kem` | `%Kutu = type { ptr }` | `kabul` |
| `test/cg_korpus/cg8_temel.kem` | `%0 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg_adres_ifade.kem` | `%N = type { i32, i32 }` | `kabul` |
| `test/cg_korpus/cg_alan_metin_esitlik.kem` | `%K = type { ptr, i32 }` | `%Dis = type { %Kutu$ptr }` |
| `test/cg_korpus/cg_annotasyonsuz_heap_dizi.kem` | `define ptr @yap(ptr %rho) noredzone {` | `kabul` |
| `test/cg_korpus/cg_arg_param_genisletme.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg_asm_cok_diyez.kem` | `call void asm sideeffect "nop", "~{memory}"()` | `call void asm sideeffect "nop", "~{memory}"()` |
| `test/cg_korpus/cg_asm_cok_diyez_arm64.kem` | `ön uç AS001` | `ön uç AS001` |
| `test/cg_korpus/cg_asm_sablon_yuzde.kem` | `%3 = call i32 asm sideeffect "movl $$(101%1), $0", "=r"()` | `%3 = call i32 asm sideeffect "movl $$(101%1), $0", "=r"()` |
| `test/cg_korpus/cg_asm_sablon_yuzde_arm64.kem` | `ön uç AS001` | `ön uç AS001` |
| `test/cg_korpus/cg_bellek_kopyala.kem` | `%0 = alloca %kdl_yetki` | `%0 = alloca %kdl_yetki` |
| `test/cg_korpus/cg_bilinmeyen_eleman.kem` | `define i32 @al(ptr %rho, ptr %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_birim_deger.kem` | `define i32 @carpim(ptr %rho, ptr %a0) noredzone {` | `%13 = call double @birim$double(ptr %3, double 2.5, i32 0)` |
| `test/cg_korpus/cg_bitop_kaydirma.kem` | `%12 = and i32 %10, %11` | `%12 = and i32 %10, %11` |
| `test/cg_korpus/cg_bolge_al.kem` | `%1 = alloca %kdl_yetki` | `%1 = alloca %kdl_yetki` |
| `test/cg_korpus/cg_bolge_al_hapsedilme.kem` | `%0 = alloca %kdl_yetki` | `%0 = alloca %kdl_yetki` |
| `test/cg_korpus/cg_bolge_bu.kem` | `define i64 @ciplak_bolge() noredzone {` | `define i64 @ciplak_bolge() noredzone {` |
| `test/cg_korpus/cg_bolge_kapali.kem` | `%Kutu = type { ptr }` | `%3 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_bolge_ozet.kem` | `%Kap = type { ptr }` | `kabul` |
| `test/cg_korpus/cg_bos_donus.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg_c002_yapi_kurucu.kem` | `%Nokta = type { i32, i64 }` | `kabul` |
| `test/cg_korpus/cg_c003_sonuc_dizi.kem` | `%Nokta = type { i32, i64 }` | `kabul` |
| `test/cg_korpus/cg_c004_bayt_kopya.kem` | `%0 = alloca ptr` | `%50 = sub i8 0, %49` |
| `test/cg_korpus/cg_c008_sonuc_donus.kem` | `%Nokta = type { i32, i64 }` | `kabul` |
| `test/cg_korpus/cg_c009_yerel.kem` | `%16 = call i32 @kdl_metin_uzunluk(ptr %15)` | `kabul` |
| `test/cg_korpus/cg_c011_tam32_alan.kem` | `%Sayac = type { i32, i64 }` | `kabul` |
| `test/cg_korpus/cg_c6_001_alan.kem` | `%Hucre = type { i64, i32 }` | `kabul` |
| `test/cg_korpus/cg_c6_001_ic_ice.kem` | `%Hucre = type { i64, i32 }` | `kabul` |
| `test/cg_korpus/cg_c6_001_iki_alan.kem` | `%Hucre = type { i64, i32 }` | `kabul` |
| `test/cg_korpus/cg_c6_001_jenerik.kem` | `%Hucre = type { i64 }` | `%Kutu$float = type {i64, float, i64}` |
| `test/cg_korpus/cg_c6_001_parametre.kem` | `%Hucre = type { i64, i32 }` | `kabul` |
| `test/cg_korpus/cg_c6_001_yerel.kem` | `%Hucre = type { i64, i32 }` | `kabul` |
| `test/cg_korpus/cg_c6_002_alan.kem` | `%S = type { ptr, i64 }` | `kabul` |
| `test/cg_korpus/cg_c6_002_ic_ice.kem` | `%S = type { ptr, i64 }` | `kabul` |
| `test/cg_korpus/cg_c6_002_parametre.kem` | `%S = type { ptr, i64 }` | `kabul` |
| `test/cg_korpus/cg_c6_002_yerel.kem` | `%S = type { ptr, i64 }` | `kabul` |
| `test/cg_korpus/cg_c6_003_alan.kem` | `%S = type { ptr }` | `kabul` |
| `test/cg_korpus/cg_c6_003_bos.kem` | `%S = type { ptr }` | `kabul` |
| `test/cg_korpus/cg_c6_003_ic_ice.kem` | `%S = type { ptr }` | `kabul` |
| `test/cg_korpus/cg_c6_003_isaretsiz.kem` | `%S = type { ptr }` | `kabul` |
| `test/cg_korpus/cg_c6_003_metin.kem` | `%S = type { ptr }` | `kabul` |
| `test/cg_korpus/cg_c6_003_parametre.kem` | `%S = type { ptr }` | `kabul` |
| `test/cg_korpus/cg_c6_003_yapi.kem` | `%R = type { i64, i32 }` | `kabul` |
| `test/cg_korpus/cg_c6_003_yerel.kem` | `%0 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg_c6_004_baglam.kem` | `%R = type { i64 }` | `%6 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_c6_004_bos.kem` | `%R = type { i32, i64, i64, i32, i64, i64, ptr }` | `kabul` |
| `test/cg_korpus/cg_c6_004_dogrudan.kem` | `%R = type { i32, i64, i64, i32, i64, i64, ptr }` | `kabul` |
| `test/cg_korpus/cg_c6_004_yerel.kem` | `%R = type { i32, i64, i64, i32, i64, i64, ptr }` | `kabul` |
| `test/cg_korpus/cg_cast_literal_genislik.kem` | `%1 = alloca i8` | `kabul` |
| `test/cg_korpus/cg_cesit_bos_yuk.kem` | `define {i8, i8, i32} @yap(ptr %rho, i32 %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_cesit_dizi_agregat.kem` | `define i32 @wal(ptr %rho, {i8, ptr, ptr, i64} %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_cesit_dizi_payload.kem` | `define i32 @oku_sayi(ptr %rho, {i8, ptr, ptr, ptr, i32} %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_cesit_enum.kem` | `define i32 @kod(ptr %rho, i8 %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_cesit_ic_ayirici.kem` | `define {i8, i8, i8} @blk_baslat(ptr %rho, i32 %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_cesit_mantiksal_yuk.kem` | `%Kap = type { {i8, i32, i1}, i32 }` | `kabul` |
| `test/cg_korpus/cg_cesit_payload.kem` | `define i32 @alan(ptr %rho, {i8, i32, i32, i32} %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_ciplak.kem` | `@g_next = internal global i64 0` | `@g_next = internal global i64 0` |
| `test/cg_korpus/cg_ciplak_islev_degeri.kem` | `%Tutucu = type { { ptr, ptr } }` | `define i64 @fark(i64 %a0, i64 %a1) noredzone {` |
| `test/cg_korpus/cg_dar_eleman_kapasite.kem` | `%0 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg_deref_donusturme.kem` | `%Kare = type { i64, i8 }` | `%12 = ptrtoint ptr %11 to i64` |
| `test/cg_korpus/cg_deref_donusum_pointee.kem` | `define ptr @dizi_oku(ptr %rho, i64 %a0) noredzone {` | `%3 = load volatile ptr, ptr %0` |
| `test/cg_korpus/cg_deref_genislik.kem` | `%2 = alloca ptr` | `%10 = load volatile i8, ptr %9` |
| `test/cg_korpus/cg_deref_pointer.kem` | `ön uç T001` | `ön uç T001` |
| `test/cg_korpus/cg_deref_volatile.kem` | `%Kayit = type { i64 }` | `define i32 @ham_oku(ptr %a0) noredzone {` |
| `test/cg_korpus/cg_deref_yaz_genislik.kem` | `%2 = alloca i8` | `store volatile i64 0, ptr %14` |
| `test/cg_korpus/cg_disa.kem` | `%Nokta = type { i32, i32 }` | `kabul` |
| `test/cg_korpus/cg_dizi_atama_eleman.kem` | `%1 = alloca ptr` | `%16 = bitcast double 0.0 to i64` |
| `test/cg_korpus/cg_dizi_dar_eleman.kem` | `%1 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg_dizi_eleman_isaretsiz.kem` | `%K = type { ptr }` | `call void asm sideeffect "lfence", "~{memory}"()` |
| `test/cg_korpus/cg_dizi_literal_cikarsama.kem` | `define i32 @ilk(ptr %rho, ptr %a0) noredzone {` | `%5 = alloca double` |
| `test/cg_korpus/cg_dizi_olustur_8bayt.kem` | `%0 = alloca ptr` | `%3 = alloca double` |
| `test/cg_korpus/cg_dizi_olustur_cagri.kem` | `%0 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg_dizi_olustur_sozlesmesi.kem` | `@sayac = internal global i32 0` | `@sayac = internal global i32 0` |
| `test/cg_korpus/cg_dizi_olustur_yapi_baglam.kem` | `%Olay = type { i32, i32, i32, i32 }` | `kabul` |
| `test/cg_korpus/cg_dizi_secimlik_yapici.kem` | `%S = type { i32 }` | `kabul` |
| `test/cg_korpus/cg_dizi_yaz_genislik.kem` | `%0 = alloca ptr` | `%41 = bitcast float 1.0 to i32` |
| `test/cg_korpus/cg_dondur.kem` | `%Kutu = type { i32 }` | `kabul` |
| `test/cg_korpus/cg_dongu_yapi_yigin.kem` | `%Hucre = type { i64, i64, i32 }` | `kabul` |
| `test/cg_korpus/cg_donustur_ref_sizinti.kem` | `%Ter = type { i64, i64 }` | `define i32 @literal(ptr %a0) noredzone {` |
| `test/cg_korpus/cg_dosya_bayt_dizin.kem` | `%2 = call ptr @kdl_dosya_gecersiz()` | `%2 = call ptr @kdl_dosya_gecersiz()` |
| `test/cg_korpus/cg_dtam64_ust_yari.kem` | `%8 = lshr i64 %7, 63` | `kabul` |
| `test/cg_korpus/cg_escape_bag_dongusu.kem` | `define ptr @f(ptr %rho, i32 %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_esles_referans_cesit.kem` | `define i64 @topla(ptr %rho, ptr %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_esles_tamsayi.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg_f002_yapici_hedef.kem` | `%Veri = type { {i8, i64}, {i8, i64, ptr} }` | `kabul` |
| `test/cg_korpus/cg_f003_alan_bayt.kem` | `%Baytlar = type { ptr, ptr }` | `%19 = sub i8 0, %18` |
| `test/cg_korpus/cg_f004_sonuc_cesit.kem` | `define {i8, ptr, ptr} @uret(ptr %rho, i32 %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_float_cast.kem` | `%1 = alloca double` | `%1 = alloca double` |
| `test/cg_korpus/cg_generic_bound_metot.kem` | `%Kare = type { i32 }` | `call void @llvm.trap()` |
| `test/cg_korpus/cg_generic_cesit.kem` | `define i32 @ac(ptr %rho, {i8, i32} %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_generic_dizi_cikarsama.kem` | `define i32 @ilk_tek(ptr %rho, ptr %a0) noredzone {` | `al_ilk$i64(ptr %3, ptr %8, i32 0)` |
| `test/cg_korpus/cg_generic_mono.kem` | `%0 = alloca double` | `%0 = alloca double` |
| `test/cg_korpus/cg_generic_sonuc_ptr.kem` | `define {i8, i32, i32} @hata_yap(ptr %rho, i32 %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_generic_uygula_metot.kem` | `%Kutu$i32 = type {i32}` | `%Kutu$float = type {float}` |
| `test/cg_korpus/cg_generic_yapi.kem` | `%Kutu$i32 = type {i32, i32}` | `%Kutu$float = type {float, i32}` |
| `test/cg_korpus/cg_generic_yapi_deger.kem` | `%Kutu$i32 = type {i32}` | `%Kutu$float = type {float}` |
| `test/cg_korpus/cg_gorece_yol.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg_gorev_bagli_kapanis.kem` | `%4 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` | `%4 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_gorev_baslat.kem` | `%2 = call ptr @kdl_gorev_basla_kapanis(ptr @lambda_0, ptr @lambda_0, p` | `%2 = call ptr @kdl_gorev_basla_kapanis(ptr @lambda_0, ptr @lambda_0, p` |
| `test/cg_korpus/cg_gorev_capture.kem` | `%3 = call ptr @malloc(i64 ptrtoint (ptr getelementptr ({ i32 }, ptr nu` | `%3 = call ptr @malloc(i64 ptrtoint (ptr getelementptr ({ i32 }, ptr nu` |
| `test/cg_korpus/cg_gorev_desen_ic_tip.kem` | `define ptr @selam_uret(ptr %rho) noredzone {` | `%2 = call ptr @kdl_gorev_basla_kapanis(ptr @lambda_0, ptr @lambda_0, p` |
| `test/cg_korpus/cg_gorev_i64_daralt.kem` | `%3 = call ptr @kdl_gorev_basla_kapanis(ptr @lambda_0, ptr @lambda_0, p` | `%3 = call ptr @kdl_gorev_basla_kapanis(ptr @lambda_0, ptr @lambda_0, p` |
| `test/cg_korpus/cg_gorev_kanal.kem` | `define i32 @uretici(ptr %rho, ptr %a0) noredzone {` | `%3 = call ptr @kdl_kanal_olustur(i32 2)` |
| `test/cg_korpus/cg_gorev_lambda_blok.kem` | `%3 = call ptr @kdl_gorev_basla_kapanis(ptr @lambda_0, ptr @lambda_0, p` | `%3 = call ptr @kdl_gorev_basla_kapanis(ptr @lambda_0, ptr @lambda_0, p` |
| `test/cg_korpus/cg_gorev_ver_ic_ice.kem` | `%3 = call ptr @malloc(i64 ptrtoint (ptr getelementptr ({ i32 }, ptr nu` | `%3 = call ptr @malloc(i64 ptrtoint (ptr getelementptr ({ i32 }, ptr nu` |
| `test/cg_korpus/cg_guvensiz.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg_ham_isaretci_indeks.kem` | `%1 = alloca %kdl_yetki` | `%1 = alloca %kdl_yetki` |
| `test/cg_korpus/cg_ham_pointer.kem` | `%0 = alloca ptr` | `%4 = inttoptr i32 42 to ptr` |
| `test/cg_korpus/cg_ic_ice_alan_dizi.kem` | `%Kutu = type { ptr, ptr, ptr }` | `%20 = bitcast double 2.5 to i64` |
| `test/cg_korpus/cg_ic_ice_alan_dizi_eleman.kem` | `%Kayit = type { i64, ptr }` | `kabul` |
| `test/cg_korpus/cg_ic_ice_dizi_metin.kem` | `%0 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg_ic_ice_generic_yapi.kem` | `%Kutu$i32 = type {i32}` | `%Kutu$float = type {float}` |
| `test/cg_korpus/cg_ic_ice_kapanis_alan.kem` | `%A = type { { ptr, ptr }, { ptr, ptr } }` | `%6 = insertvalue { ptr, ptr } undef, ptr @iki, 0` |
| `test/cg_korpus/cg_icin_dongu.kem` | `%0 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg_icin_koleksiyon.kem` | `%K = type { ptr }` | `%114 = icmp eq ptr %112, %113` |
| `test/cg_korpus/cg_ifsa_isaretsiz.kem` | `define i32 @g8(ptr %rho, i8 %a0) noredzone {` | `call void asm sideeffect "lfence", "~{memory}"()` |
| `test/cg_korpus/cg_indeks_atama_dizi_literal.kem` | `%K = type { ptr, i32 }` | `kabul` |
| `test/cg_korpus/cg_ipa_param_tutmaz.kem` | `define i32 @topla(ptr %rho, ptr %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_isaretci_alan_yaz.kem` | `%Ic = type { i32, i32 }` | `%36 = load volatile %Konum, ptr %35` |
| `test/cg_korpus/cg_isaretsiz_alan.kem` | `%Bayt = type { i8 }` | `%5 = udiv i8 %4, 4` |
| `test/cg_korpus/cg_isaretsiz_kaydir_kars.kem` | `define i8 @kaydir(ptr %rho, i8 %a0, i8 %a1) noredzone {` | `%5 = icmp uge i8 %4, 8` |
| `test/cg_korpus/cg_isaretsiz_temel.kem` | `%0 = alloca i8` | `%13 = udiv i8 %10, %11` |
| `test/cg_korpus/cg_islev_deger_ic_ice.kem` | `define i32 @cagir(ptr %rho, { ptr, ptr } %a0) noredzone {` | `%6 = icmp eq ptr %4, null` |
| `test/cg_korpus/cg_kanal_kacan_uc.kem` | `define ptr @"üret_uc"(ptr %rho) noredzone {` | `%2 = call ptr @kdl_kanal_olustur(i32 2)` |
| `test/cg_korpus/cg_kanal_metin.kem` | `%0 = alloca ptr` | `%4 = call ptr @kdl_kanal_olustur(i32 2)` |
| `test/cg_korpus/cg_kanal_omru.kem` | `define i32 @uret(ptr %rho, ptr %a0) noredzone {` | `%3 = call ptr @kdl_kanal_olustur(i32 2)` |
| `test/cg_korpus/cg_kanal_param.kem` | `define i32 @oku(ptr %rho, ptr %a0) noredzone {` | `%3 = call ptr @kdl_kanal_olustur(i32 2)` |
| `test/cg_korpus/cg_kanal_tam64.kem` | `%0 = alloca ptr` | `%4 = call ptr @kdl_kanal_olustur(i32 2)` |
| `test/cg_korpus/cg_kanal_temel.kem` | `%0 = alloca ptr` | `%3 = call ptr @kdl_kanal_olustur(i32 4)` |
| `test/cg_korpus/cg_kanal_yon.kem` | `%0 = alloca ptr` | `%5 = call ptr @kdl_kanal_olustur(i32 2)` |
| `test/cg_korpus/cg_kapanis_annotsuz.kem` | `%3 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` | `%3 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_kapanis_dizi.kem` | `%0 = alloca ptr` | `%7 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_kapanis_env_bolge.kem` | `%3 = call ptr @kdl_bolge_ayir(ptr %1, i64 ptrtoint (ptr getelementptr` | `%3 = call ptr @kdl_bolge_ayir(ptr %1, i64 ptrtoint (ptr getelementptr` |
| `test/cg_korpus/cg_kapanis_golge.kem` | `%0 = alloca { ptr, ptr }` | `%6 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_kapanis_lineer.kem` | `%0 = alloca { ptr, ptr }` | `%3 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_kapanis_metin.kem` | `%0 = alloca { ptr, ptr }` | `%5 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_kapanis_temel.kem` | `%0 = alloca { ptr, ptr }` | `%7 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_kapanis_tip_kaybi.kem` | `%7 = alloca { ptr, ptr }` | `%12 = call ptr @kdl_bolge_ayir(ptr %10, i64 ptrtoint (ptr getelementpt` |
| `test/cg_korpus/cg_kapanis_yakalanan_dizi.kem` | `%0 = alloca ptr` | `%6 = call ptr @kdl_bolge_ayir(ptr %3, i64 ptrtoint (ptr getelementptr` |
| `test/cg_korpus/cg_kapanis_yapi_alani.kem` | `%Kutu = type { { ptr, ptr } }` | `%4 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/cg_korpus/cg_kapsam_shadow.kem` | `%0 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg_kapsam_shadow_dongu.kem` | `%0 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg_kapsayici_esles_donus.kem` | `define ptr @metin_ver(ptr %rho, i32 %a0) noredzone {` | `define double @kesirli_ver(ptr %rho, i32 %a0) noredzone {` |
| `test/cg_korpus/cg_karakter_literal.kem` | `%1 = alloca ptr` | `call void @kdl_yaz_karakter(i32 52)` |
| `test/cg_korpus/cg_kesirli32_negatif_literal.kem` | `%0 = alloca float` | `%0 = alloca float` |
| `test/cg_korpus/cg_kesirli32_sabit.kem` | `%Nokta = type { float, float }` | `%Nokta = type { float, float }` |
| `test/cg_korpus/cg_kesirli_dizi.kem` | `define double @topla_indeks(ptr %rho, ptr %a0) noredzone {` | `define double @topla_indeks(ptr %rho, ptr %a0) noredzone {` |
| `test/cg_korpus/cg_kesirli_double.kem` | `%0 = alloca double` | `%0 = alloca double` |
| `test/cg_korpus/cg_kesirli_metin.kem` | `%3 = call ptr @kdl_kesirli_metin(double 0.1)` | `%3 = call ptr @kdl_kesirli_metin(double 0.1)` |
| `test/cg_korpus/cg_kesirli_ustel.kem` | `%0 = alloca double` | `%0 = alloca double` |
| `test/cg_korpus/cg_kod_metin.kem` | `%3 = call ptr @kdl_kod_metin(i32 65)` | `%40 = call i1 @kdl_kod_gecerli(i32 0)` |
| `test/cg_korpus/cg_kuresel.kem` | `@g_val = internal global i32 0` | `@g_val = internal global i32 0` |
| `test/cg_korpus/cg_kuresel_adres.kem` | `@olcek = internal global i64 349` | `@olcek = internal global i64 349` |
| `test/cg_korpus/cg_kuresel_atama_genislik.kem` | `@g64 = internal global i64 0` | `@g64 = internal global i64 0` |
| `test/cg_korpus/cg_kuresel_yerel_golge.kem` | `@x = internal global i32 1` | `@x = internal global i32 1` |
| `test/cg_korpus/cg_lineer_ic_ice.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg_lineer_intrinsic.kem` | `%1 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg_literal_yukseltme.kem` | `define ptr @ks(ptr %rho) noredzone {` | `kabul` |
| `test/cg_korpus/cg_metin_esitlik.kem` | `define i32 @es_param(ptr %rho, ptr %a0, ptr %a1) noredzone {` | `%24 = xor i1 %23, true` |
| `test/cg_korpus/cg_metin_esitlik_generic.kem` | `%1 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg_metin_kesirli.kem` | `%4 = call double @kdl_metin_kesirli(ptr %3)` | `%4 = call double @kdl_metin_kesirli(ptr %3)` |
| `test/cg_korpus/cg_metin_literal_konumlar.kem` | `%Sayi = type { i32 }` | `kabul` |
| `test/cg_korpus/cg_metot_arg_genislik.kem` | `%K = type { i64 }` | `kabul` |
| `test/cg_korpus/cg_metot_ozgen.kem` | `%K = type { i64, i32 }` | `kabul` |
| `test/cg_korpus/cg_modul.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg_modul_alias.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg_modul_capraz.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg_modul_generic.kem` | `%0 = alloca double` | `%0 = alloca double` |
| `test/cg_korpus/cg_modul_mangle.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg_modul_transitif.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg_mono_cesit_metin.kem` | `define i32 @ac(ptr %rho, {i8, ptr} %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_mono_cesit_payload_yapi.kem` | `%Ic$i32 = type {i32}` | `%Ic$float = type {float}` |
| `test/cg_korpus/cg_mono_coklu.kem` | `%Kutu$i32 = type {i32}` | `%Kutu$float = type {float}` |
| `test/cg_korpus/cg_mono_nested_yapi.kem` | `%Ic$i32 = type {i32}` | `%Ic$float = type {float}` |
| `test/cg_korpus/cg_mono_ref.kem` | `%Kutu$ptr = type {ptr, i32}` | `%Kutu$float = type {float, i32}` |
| `test/cg_korpus/cg_mono_ver_ctx.kem` | `%Kutu$ptr = type {ptr}` | `%Kutu$float = type {float}` |
| `test/cg_korpus/cg_mono_yapi_field_cesit.kem` | `%Kap$ptr = type {{i8, ptr}}` | `%Kap$float = type {{i8, float}}` |
| `test/cg_korpus/cg_mono_yapi_metin.kem` | `%Kutu$ptr = type {ptr}` | `%Kutu$float = type {float}` |
| `test/cg_korpus/cg_negatif_sabit.kem` | `define i8 @c(ptr %rho) noredzone {` | `kabul` |
| `test/cg_korpus/cg_nitelikli_cesit_deger.kem` | `define i32 @g.kod(ptr %rho, i8 %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_pointee_isaret.kem` | `%2 = alloca ptr` | `%9 = load volatile i8, ptr %8` |
| `test/cg_korpus/cg_red_dizi_eleman_cagri.kem` | `ön uç codegen` | `ön uç codegen` |
| `test/cg_korpus/cg_red_icin_koleksiyon.kem` | `ön uç T027` | `ön uç T027` |
| `test/cg_korpus/cg_ref_alici.kem` | `%Sayac = type { i32 }` | `kabul` |
| `test/cg_korpus/cg_ref_yerel_alan.kem` | `%H = type { i32 }` | `kabul` |
| `test/cg_korpus/cg_rho_sahip_confined.kem` | `%0 = alloca ptr` | `%3 = call ptr @kdl_gorev_basla_kapanis(ptr @lambda_0, ptr @lambda_0, p` |
| `test/cg_korpus/cg_rho_sahip_kacis.kem` | `define i32 @uret(ptr %rho, ptr %a0) noredzone {` | `%6 = ptrtoint ptr %5 to i64` |
| `test/cg_korpus/cg_sabitsure.kem` | `call void asm sideeffect "lfence", "~{memory}"()` | `call void asm sideeffect "lfence", "~{memory}"()` |
| `test/cg_korpus/cg_sabitsure_genislik.kem` | `%K = type { i8 }` | `call void asm sideeffect "lfence", "~{memory}"()` |
| `test/cg_korpus/cg_sabitsure_kaydirma_dtam8.kem` | `define ptr @kodla(ptr %rho, i32 %a0) noredzone {` | `%19 = and i32 %18, 255` |
| `test/cg_korpus/cg_sabitsure_mantiksal_donus.kem` | `call void asm sideeffect "lfence", "~{memory}"()` | `call void asm sideeffect "lfence", "~{memory}"()` |
| `test/cg_korpus/cg_sabitsure_yukseltme.kem` | `%K = type { i8 }` | `%3 = add i8 %2, 1` |
| `test/cg_korpus/cg_satirici_asm.kem` | `%5 = call { i32, i32 } asm sideeffect "mov $2, $0\0Aadd $$2, $0\0Amov` | `%5 = call { i32, i32 } asm sideeffect "mov $2, $0\0Aadd $$2, $0\0Amov` |
| `test/cg_korpus/cg_satirici_asm_alan.kem` | `%Ic = type { i32 }` | `%15 = call { i64, i32, i32 } asm sideeffect "mov $$8589934592, $0\0Amo` |
| `test/cg_korpus/cg_satirici_asm_alan_arm64.kem` | `ön uç AS001` | `ön uç AS001` |
| `test/cg_korpus/cg_satirici_asm_arm64.kem` | `ön uç AS001` | `ön uç AS001` |
| `test/cg_korpus/cg_secimlik.kem` | `define {i8, i32} @kutula(ptr %rho, i32 %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_secimlik_dizi_icin.kem` | `define {i8, ptr} @buyuk(ptr %rho) noredzone {` | `kabul` |
| `test/cg_korpus/cg_semafor_bariyer.kem` | `%0 = alloca ptr` | `%4 = call ptr @kdl_semafor_olustur(i32 2)` |
| `test/cg_korpus/cg_simd_vektor.kem` | `%0 = alloca <4 x float>` | `%0 = alloca <4 x float>` |
| `test/cg_korpus/cg_skaler_deref.kem` | `%2 = alloca ptr` | `%10 = load volatile i8, ptr %9` |
| `test/cg_korpus/cg_skaler_ref.kem` | `define i32 @oku(ptr %rho, ptr %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_sonuc.kem` | `define {i8, i32, i32} @bol(ptr %rho, i32 %a0, i32 %a1) noredzone {` | `kabul` |
| `test/cg_korpus/cg_sonuc_dizi_isaretsiz.kem` | `%R = type { i64, i64 }` | `kabul` |
| `test/cg_korpus/cg_sonuc_mantiksal_yuva.kem` | `define {i8, i1, ptr} @kucuk(ptr %rho, i32 %a0, i32 %a1) noredzone {` | `kabul` |
| `test/cg_korpus/cg_tam_metin.kem` | `%4 = call ptr @kdl_tam_metin(i64 %3)` | `kdl_metin_tam(ptr %33)` |
| `test/cg_korpus/cg_turbofish.kem` | `define i32 @ilk(ptr %rho, ptr %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_turkce_tip_adi.kem` | `%"Köşe" = type { i32, i32 }` | `kabul` |
| `test/cg_korpus/cg_uaf_kacis_matrisi.kem` | `%Kutu = type { ptr }` | `kabul` |
| `test/cg_korpus/cg_ust_duzey_sabit.kem` | `%3 = and i32 %2, 32` | `%3 = and i32 %2, 32` |
| `test/cg_korpus/cg_uygula_metot_cozum.kem` | `%Kare = type { i32 }` | `kabul` |
| `test/cg_korpus/cg_uzun_kesirli_literal.kem` | `%0 = alloca double` | `%0 = alloca double` |
| `test/cg_korpus/cg_uzun_metin_parca.kem` | `%40 = alloca ptr` | `kabul` |
| `test/cg_korpus/cg_yapi_dizi.kem` | `%Nokta = type { i32, i32 }` | `kabul` |
| `test/cg_korpus/cg_yapici_baglam.kem` | `define i32 @sec_topla(ptr %rho, {i8, i32} %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_yapici_literal_genislik.kem` | `define {i8, i64, ptr} @durum(ptr %rho, i32 %a0) noredzone {` | `kabul` |
| `test/cg_korpus/cg_yazdir_hata.kem` | `kabul` | `kabul` |
| `test/cg_korpus/cg_yerlesik_ad_eslemesi.kem` | `%0 = alloca ptr` | `%7 = call ptr @malloc(i32 64)` |
| `test/cg_korpus/cg_yerlesik_golge.kem` | `define void @kilit_al(i64 %a0) noredzone {` | `define void @kilit_al(i64 %a0) noredzone {` |
| `test/cg_korpus/cg_yetki.kem` | `define i32 @kullan_yetki(ptr %rho, %kdl_yetki %a0) noredzone {` | `define i32 @kullan_yetki(ptr %rho, %kdl_yetki %a0) noredzone {` |
| `test/cg_korpus/cgmodul_mat.kem` | `main yok` | `main yok` |
| `test/cg_korpus/cgmodul_zincir.kem` | `main yok` | `main yok` |
| `test/cg_korpus/d3_yetki_odunc.kem` | `define i64 @ic(ptr %rho, ptr %a0, i64 %a1) noredzone {` | `%2 = alloca %kdl_yetki` |
| `test/ornekler/01_merhaba.kem` | `kabul` | `kabul` |
| `test/ornekler/02_degisken_tip.kem` | `%0 = alloca i8` | `kabul` |
| `test/ornekler/03_kontrol.kem` | `define i32 @toplam_kareler(ptr %rho, ptr %a0) noredzone {` | `kabul` |
| `test/ornekler/04_islev.kem` | `%9 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` | `%9 = insertvalue { ptr, ptr } undef, ptr @lambda_0, 0` |
| `test/ornekler/05_yapi.kem` | `%Nokta = type { i32, i32 }` | `%Kutu$float = type {float, i32}` |
| `test/ornekler/06_secimlik.kem` | `define {i8, ptr} @ad_bul(ptr %rho, i32 %a0) noredzone {` | `kabul` |
| `test/ornekler/07_linear.kem` | `%0 = alloca ptr` | `kabul` |
| `test/ornekler/08_bolge.kem` | `%Kutu = type { i32, i32 }` | `kabul` |
| `test/ornekler/09_arm64.kem` | `%4 = shl i64 %3, 12` | `%6 = and i64 %5, 4095` |
| `test/ornekler/10_cesit_ast.kem` | `define i64 @hesapla(ptr %rho, ptr %a0) noredzone {` | `kabul` |
| `test/ornekler/11_yorumlayici.kem` | `define i64 @ara(ptr %rho, ptr %a0, i64 %a1) noredzone {` | `kabul` |
| `test/ornekler/12_metin_tokenizer.kem` | `define i1 @rakam_mi(ptr %rho, i8 %a0) noredzone {` | `kabul` |
| `test/ornekler/13_token_akisi.kem` | `define i1 @rakam_mi(ptr %rho, i8 %a0) noredzone {` | `kabul` |
| `test/ornekler/14_oncelikli_ayristirici.kem` | `define i1 @rakam_mi(ptr %rho, i8 %a0) noredzone {` | `kabul` |
| `test/ornekler/15_agac_insa.kem` | `%Agac = type { ptr, ptr, ptr, ptr }` | `kabul` |
| `test/ornekler/16_degiskenli_dil.kem` | `%Tokenler = type { ptr, ptr, ptr, ptr }` | `kabul` |
| `test/ornekler/17_kontrol_dili.kem` | `%Tokenler = type { ptr, ptr, ptr, ptr }` | `kabul` |
| `test/ornekler/18_fonksiyon_dili.kem` | `IR > 64 KiB` | `IR > 64 KiB` |
| `test/ornekler/bignum_selfhost.kem` | `%5 = icmp ult i64 %3, %4` | `call void @kdl_yazdir_isaretsiz_tam64(i64 %22)` |
| `test/ornekler/cesit_ic_secimlik.kem` | `%0 = alloca {i8, i32}` | `kabul` |
| `test/ornekler/codegen_kullanici_dizi_oncelik.kem` | `kabul` | `kabul` |
| `test/ornekler/diag_heap_yaz_linkli.kem` | `%0 = alloca ptr` | `kabul` |
| `test/ornekler/dizi_atama.kem` | `%Kap = type { ptr }` | `kabul` |
| `test/ornekler/dizi_literal_genislik.kem` | `%4 = call ptr @kdl_dizi_olustur(ptr %2, i32 8)` | `kabul` |
| `test/ornekler/dizi_referans_param.kem` | `define i32 @topla(ptr %rho, ptr %a0) noredzone {` | `%1 = load ptr, ptr %a0` |
| `test/ornekler/dizi_toplam.kem` | `%2 = call ptr @kdl_dizi_olustur(ptr %0, i32 4)` | `kabul` |
| `test/ornekler/dizi_turetilmis_taban.kem` | `%Sepet = type { ptr }` | `kabul` |
| `test/ornekler/dizi_yapi_eleman.kem` | `%Nokta = type { i32, i32 }` | `kabul` |
| `test/ornekler/dongu_toplam.kem` | `kabul` | `kabul` |
| `test/ornekler/drone_kontrol.kem` | `%PIDDurum = type { float, float }` | `%PIDDurum = type { float, float }` |
| `test/ornekler/eslesme.kem` | `define ptr @tani_yazdir(ptr %rho, {i8, ptr} %a0) noredzone {` | `main yok` |
| `test/ornekler/f002_yapici_hedef.kem` | `%Veri = type { {i8, i64}, {i8, i64, ptr} }` | `define i32 @test.cg_korpus.cg_f002_yapici_hedef.main() noredzone {` |
| `test/ornekler/f004_sonuc_cesit.kem` | `define {i8, ptr, ptr} @test.cg_korpus.cg_f004_sonuc_cesit.uret(ptr %rho,` | `define i32 @test.cg_korpus.cg_f004_sonuc_cesit.main() noredzone {` |
| `test/ornekler/f005_modul_cakisma.kem` | `kabul` | `kabul` |
| `test/ornekler/fib_recursive.kem` | `kabul` | `kabul` |
| `test/ornekler/fibonacci.kem` | `main yok` | `main yok` |
| `test/ornekler/fizzbuzz_toplam.kem` | `kabul` | `kabul` |
| `test/ornekler/gorev_temel.kem` | `%2 = call ptr @kdl_gorev_basla_kapanis(ptr @lambda_0, ptr @lambda_0, p` | `%2 = call ptr @kdl_gorev_basla_kapanis(ptr @lambda_0, ptr @lambda_0, p` |
| `test/ornekler/hasta.kem` | `%Hasta = type { ptr, i32, {i8, ptr} }` | `main yok` |
| `test/ornekler/hello.kem` | `%3 = call i32 @puts(ptr %2)` | `puts(ptr %2)` |
| `test/ornekler/icice_dizi.kem` | `%0 = alloca ptr` | `kabul` |
| `test/ornekler/icin_yigin_dizi.kem` | `%3 = call ptr @kdl_dizi_olustur(ptr %1, i32 4)` | `%37 = icmp eq ptr %35, %36` |
| `test/ornekler/istatistik_demo.kem` | `define i32 @uzunluk(ptr %rho, ptr %a0) noredzone {` | `kabul` |
| `test/ornekler/kanal_mesaj.kem` | `define i32 @uretici(ptr %rho, ptr %a0) noredzone {` | `%5 = call ptr @kdl_kanal_olustur(i32 2)` |
| `test/ornekler/kem_asm_kernel.kem` | `ön uç AS001` | `ön uç AS001` |
| `test/ornekler/kem_cekirdek_min.kem` | `kabul` | `kabul` |
| `test/ornekler/kem_dizi_kernel.kem` | `%0 = alloca ptr` | `kabul` |
| `test/ornekler/kem_heap.kem` | `%1 = alloca %kdl_yetki` | `%1 = alloca %kdl_yetki` |
| `test/ornekler/kem_hesap_kernel.kem` | `kabul` | `kabul` |
| `test/ornekler/kem_kullanici.kem` | `ön uç AS001` | `ön uç AS001` |
| `test/ornekler/kem_malloc.kem` | `@kem_bump = internal global i64 0` | `@kem_bump = internal global i64 0` |
| `test/ornekler/kem_mmio_ham.kem` | `%1 = alloca ptr` | `%5 = inttoptr i64 %4 to ptr` |
| `test/ornekler/kem_mmio_kernel.kem` | `%0 = alloca %kdl_yetki` | `%0 = alloca %kdl_yetki` |
| `test/ornekler/kem_os.kem` | `ön uç T002` | `ön uç T002` |
| `test/ornekler/kem_os_algoritma.kem` | `IR > 64 KiB` | `IR > 64 KiB` |
| `test/ornekler/kem_os_cekirdek_ortak.kem` | `ön uç T002` | `ön uç T002` |
| `test/ornekler/kem_os_iz_adlari.kem` | `define i64 @iz_ad_tablo() noredzone {` | `define i64 @iz_ad_tablo() noredzone {` |
| `test/ornekler/kem_os_kabuk_ikame.kem` | `%KbZincirUcu = type { ptr, i32 }` | `main yok` |
| `test/ornekler/kem_os_kilavuz_indeks.kem` | `main yok` | `main yok` |
| `test/ornekler/kem_os_resim.kem` | `IR > 64 KiB` | `IR > 64 KiB` |
| `test/ornekler/kem_os_vfs_ortak.kem` | `ön uç T011` | `ön uç T011` |
| `test/ornekler/kem_os_x86.kem` | `ön uç T002` | `ön uç T002` |
| `test/ornekler/kem_os_x86_ahci.kem` | `ön uç T002` | `ön uç T002` |
| `test/ornekler/kem_os_x86_blok.kem` | `ön uç T011` | `ön uç T011` |
| `test/ornekler/kem_os_x86_blok_ortak.kem` | `ön uç T002` | `ön uç T002` |
| `test/ornekler/kem_os_x86_ekran.kem` | `ön uç T002` | `ön uç T002` |
| `test/ornekler/kem_os_x86_guc.kem` | `ön uç T002` | `ön uç T002` |
| `test/ornekler/kem_os_x86_heap_uzat.kem` | `ön uç T002` | `ön uç T002` |
| `test/ornekler/kem_os_x86_istisna.kem` | `ön uç T002` | `ön uç T002` |
| `test/ornekler/kem_os_x86_kabuk.kem` | `ön uç T011` | `ön uç T011` |
| `test/ornekler/kem_os_x86_nvme.kem` | `ön uç T002` | `ön uç T002` |
| `test/ornekler/kem_os_x86_panik.kem` | `ön uç T002` | `ön uç T002` |
| `test/ornekler/kem_os_x86_ps2.kem` | `ön uç T002` | `ön uç T002` |
| `test/ornekler/kem_os_x86_surec_abi.kem` | `ön uç T002` | `ön uç T002` |
| `test/ornekler/kem_os_x86_tahliye.kem` | `ön uç T002` | `ön uç T002` |
| `test/ornekler/kem_os_x86_uefi.kem` | `ön uç T011` | `ön uç T011` |
| `test/ornekler/kem_os_x86_usb.kem` | `ön uç T002` | `ön uç T002` |
| `test/ornekler/kem_os_x86_vfs_ortak.kem` | `ön uç T011` | `ön uç T011` |
| `test/ornekler/kem_pointer.kem` | `%1 = alloca ptr` | `%4 = inttoptr i64 %3 to ptr` |
| `test/ornekler/kernel.kem` | `%4 = shl i64 %3, 12` | `%6 = and i64 %5, 4095` |
| `test/ornekler/kernel_dizi.kem` | `%0 = alloca ptr` | `kabul` |
| `test/ornekler/kisa_devre.kem` | `kabul` | `kabul` |
| `test/ornekler/kisitli_generic.kem` | `%Kutu$i1 = type {i1}` | `%Kutu$float = type {float}` |
| `test/ornekler/lineer_closure.kem` | `%3 = call ptr @kdl_bolge_ayir(ptr %1, i64 ptrtoint (ptr getelementptr` | `%3 = call ptr @kdl_bolge_ayir(ptr %1, i64 ptrtoint (ptr getelementptr` |
| `test/ornekler/lineer_hata.kem` | `ön uç LR002` | `ön uç LR002` |
| `test/ornekler/lineer_temel.kem` | `%0 = alloca ptr` | `main yok` |
| `test/ornekler/matris_carpim.kem` | `define float @satir_carp(ptr %rho, <4 x float> %a0, <4 x float> %a1) nor` | `define float @satir_carp(ptr %rho, <4 x float> %a0, <4 x float> %a1) nor` |
| `test/ornekler/metin_isleme_demo.kem` | `define i32 @sesli_say(ptr %rho, ptr %a0) noredzone {` | `kabul` |
| `test/ornekler/mmio_smoke.kem` | `define %kdl_yetki @mmio_status_yaz(ptr %rho, %kdl_yetki %a0, i32 %a1) no` | `define %kdl_yetki @mmio_status_yaz(ptr %rho, %kdl_yetki %a0, i32 %a1) no` |
| `test/ornekler/mutlak.kem` | `kabul` | `kabul` |
| `test/ornekler/nokta_yapi.kem` | `%Nokta = type { i32, i32 }` | `kabul` |
| `test/ornekler/nonascii_ad.kem` | `kabul` | `kabul` |
| `test/ornekler/otp_cli.kem` | `%2 = call i32 @puts(ptr %1)` | `%5 = call i32 @kdl_arg_sayi()` |
| `test/ornekler/sha256_selfhost.kem` | `%5 = icmp uge i32 %4, 32` | `%12 = or i32 %6, %11` |
| `test/ornekler/sifrele_dosya.kem` | `ön uç T002` | `ön uç T002` |
| `test/ornekler/siralama_demo.kem` | `define ptr @sirala_yerinde(ptr %rho, ptr %a0) noredzone {` | `kabul` |
| `test/ornekler/toplama.kem` | `kabul` | `kabul` |
| `test/ornekler/uart_echo.kem` | `%3 = call i32 @kdl_oku_karakter()` | `%3 = call i32 @kdl_oku_karakter()` |
| `test/ornekler/uart_merhaba.kem` | `kabul` | `kabul` |
| `test/ornekler/uygula_metod.kem` | `%Nokta = type { i32, i32 }` | `kabul` |
| `test/ornekler/virtio_blk_config_selfhost.kem` | `%0 = alloca %kdl_yetki` | `%0 = alloca %kdl_yetki` |
| `test/ornekler/virtio_net_mac_selfhost.kem` | `%0 = alloca %kdl_yetki` | `%0 = alloca %kdl_yetki` |
| `test/ornekler/virtio_net_selfhost.kem` | `%0 = alloca %kdl_yetki` | `%0 = alloca %kdl_yetki` |
| `test/ornekler/virtio_selfhost.kem` | `%0 = alloca %kdl_yetki` | `%0 = alloca %kdl_yetki` |
| `test/ornekler/virtio_selfhost_rw.kem` | `define %kdl_yetki @status_yaz(ptr %rho, %kdl_yetki %a0, i64 %a1, i32 %a2` | `define %kdl_yetki @status_yaz(ptr %rho, %kdl_yetki %a0, i64 %a1, i32 %a2` |
| `test/ornekler/yapilar.kem` | `%Nokta = type { i32, i32 }` | `%Kutu$float = type {float, i32}` |
