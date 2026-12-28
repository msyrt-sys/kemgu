# Çalışma zamanı ve hedefler

157 çalışma zamanı simgesinde 277 bağlanamayan hücre var. Bunların 49 ayrı simgesi en az bir çekirdekte eksik.

V güçlü tanım, V* yalnız yardımcıyı yayan kipte tanım, B çağrılırsa bağlama hatası, R derleyici reddi, – bu tarifte üretilmeyen yardımcı. Hedefe özgü ret gözlenmedi. B, mevcut programın bu çağrıyı yaptığı anlamına gelmez.

ARM64 tahliyeli ana çekirdek, BIOS x86_64 PVH, UEFI varsayılan, blok ve tahliyeli kabuk. ELF sütunları olağan kullanıcı programını ve tahliyeli hizmeti kapsar. Özel derleyici ELF’inin ekleri başka programa tanım sağlamaz.

İmzalar derleyici bildirimleridir. Konakta V yalnız simgenin varlığını gösterir. C yetki ABI’si ve ELF bağlama sonrası izin listesi için [C131-001 ve C131-003](../../otomasyon/chatgpt/codex131_bulgular.md) geçerlidir.

## Çalışma zamanı

| Simge ve LLVM imzası | Konak | ARM64 | BIOS | UEFI | ELF-x86_64 | ELF-ARM64 |
| --- | --- | --- | --- | --- | --- | --- |
| `kdl_arg_al` `ptr(i32)` | V | B | B | B | B | B |
| `kdl_arg_sayi` `i32()` | V | B | B | B | B | B |
| `kdl_bariyer_bekle` `void(i64)` | V | B | B | B | B | B |
| `kdl_bariyer_olustur` `i64(i32)` | V | B | B | B | B | B |
| `kdl_bariyer_yok` `void(i64)` | V | B | B | B | B | B |
| `kdl_bolge_ayir` `ptr(ptr,i64)` | V | V | V | V | V | V |
| `kdl_bolge_ekle` `void(ptr,ptr)` | V | V | – | V* | V* | V* |
| `kdl_bolge_kullanim` `i64(ptr)` | V | V | – | V* | V* | V* |
| `kdl_bolge_olustur` `ptr()` | V | V | V | V | V | V |
| `kdl_bolge_serbest` `void(ptr)` | V | V | V | V | V | V |
| `kdl_dizi_al_ptr` `ptr(ptr,i32)` | V | V | V | V | V | V |
| `kdl_dizi_al_tam` `i32(ptr,i32)` | V | V | V | V | V | V |
| `kdl_dizi_al_tam64` `i64(ptr,i32)` | V | V | V | V | V | V |
| `kdl_dizi_al_yapi` `void(ptr,i32,ptr)` | V | V | V | V | V | V |
| `kdl_dizi_boyut` `i32(ptr)` | V | V | V | V | V | V |
| `kdl_dizi_ekle_ptr` `void(ptr,ptr,ptr)` | V | V | V | V | V | V |
| `kdl_dizi_ekle_tam` `void(ptr,ptr,i32)` | V | V | V | V | V | V |
| `kdl_dizi_ekle_tam64` `void(ptr,ptr,i64)` | V | V | V | V | V | V |
| `kdl_dizi_ekle_yapi` `void(ptr,ptr,ptr)` | V | V | V | V | V | V |
| `kdl_dizi_kapasite` `i32(ptr)` | V | V | V | V | V | V |
| `kdl_dizi_kapasite_ayarla` `void(ptr,ptr,i32)` | V | V | V | V | V | V |
| `kdl_dizi_olustur` `ptr(ptr,i32)` | V | V | V | V | V | V |
| `kdl_dizi_yaz_ptr` `void(ptr,i32,ptr)` | V | V | V | V | V | V |
| `kdl_dizi_yaz_tam` `void(ptr,i32,i32)` | V | V | V | V | V | V |
| `kdl_dizi_yaz_tam64` `void(ptr,i32,i64)` | V | V | V | V | V | V |
| `kdl_dizi_yaz_yapi` `void(ptr,i32,ptr)` | V | V | V | V | V | V |
| `kdl_dosya_ac` `i64(ptr,ptr)` | V | B | B | B | V | V |
| `kdl_dosya_bayt_oku` `i32(i64)` | V | B | B | B | V | V |
| `kdl_dosya_bayt_yaz` `i32(i64,i32)` | V | B | B | B | B | B |
| `kdl_dosya_boyut` `i64(ptr)` | V | B | B | B | V | V |
| `kdl_dosya_dizin_listele` `ptr(ptr)` | V | B | B | B | B | B |
| `kdl_dosya_dizin_listele_r` `ptr(ptr,ptr)` | V | B | – | B | B | B |
| `kdl_dosya_dizin_olustur` `i32(ptr)` | V | B | B | B | B | B |
| `kdl_dosya_dizin_sil` `i32(ptr)` | V | B | B | B | B | B |
| `kdl_dosya_dizin_var_mi` `i1(ptr)` | V | B | B | B | B | B |
| `kdl_dosya_gecerli` `i1(i64)` | V | B | B | B | V | V |
| `kdl_dosya_gecersiz` `i64()` | V | B | B | B | V | V |
| `kdl_dosya_kapat` `void(i64)` | V | B | B | B | V | V |
| `kdl_dosya_oku` `ptr(ptr)` | V | B | B | B | B | B |
| `kdl_dosya_oku_r` `ptr(ptr,ptr)` | V | B | – | B | B | B |
| `kdl_dosya_parca_oku` `i32(ptr,i64,ptr,i32,i32)` | V | B | B | B | V | V |
| `kdl_dosya_parca_yaz` `i32(i64,ptr,i32,i32)` | V | B | B | B | V | V |
| `kdl_dosya_sil` `i32(ptr)` | V | B | B | B | V | V |
| `kdl_dosya_var_mi` `i1(ptr)` | V | B | B | B | B | B |
| `kdl_dosya_yaz` `i32(i64,ptr)` | V | B | B | B | B | B |
| `kdl_dosya_yeniden_adlandir` `i32(ptr,ptr)` | V | B | B | B | B | B |
| `kdl_global_bolge_al` `ptr()` | V | V | V | V | V | V |
| `kdl_gorev_basla_kapanis` `ptr(ptr,ptr,ptr,i32)` | V | V | V | V | B | B |
| `kdl_gorev_birlestir` `i64(ptr)` | V | V | V | V | B | B |
| `kdl_kanal_al` `i64(ptr)` | V | V | V | V | V | V |
| `kdl_kanal_gonder` `void(ptr,i64)` | V | V | V | V | V | V |
| `kdl_kanal_olustur` `ptr(i32)` | V | V | V | V | V | V |
| `kdl_kanal_serbest` `void(ptr)` | V | V | V | V | V | V |
| `kdl_kesirli_metin` `ptr(double)` | V | B | B | B | B | B |
| `kdl_kesirli_metin_r` `ptr(ptr,double)` | V | B | – | B | B | B |
| `kdl_kilit_al` `void(i64)` | V | B | B | B | B | B |
| `kdl_kilit_birak` `void(i64)` | V | B | B | B | B | B |
| `kdl_kilit_olustur` `i64()` | V | B | B | B | B | B |
| `kdl_kilit_yok` `void(i64)` | V | B | B | B | B | B |
| `kdl_kod_gecerli` `i1(i32)` | V | V | V | V | V | V |
| `kdl_kod_metin` `ptr(i32)` | V | V | V | V | V | V |
| `kdl_kod_metin_r` `ptr(ptr,i32)` | V | V | V | V | V | V |
| `kdl_metin_baslar` `i1(ptr,ptr)` | V | V | V | V | B | B |
| `kdl_metin_bayt` `i8(ptr,i32)` | V | V | V | V | V | V |
| `kdl_metin_baytlardan` `ptr(ptr,i32,i32)` | V | V | V | V | V | V |
| `kdl_metin_baytlardan_r` `ptr(ptr,ptr,i32,i32)` | V | V | V | V | V | V |
| `kdl_metin_baytlari` `ptr(ptr)` | V | V | V | V | V | V |
| `kdl_metin_baytlari_r` `ptr(ptr,ptr)` | V | V | V | V | V | V |
| `kdl_metin_biriktir` `ptr(ptr,ptr,ptr,ptr)` | V | – | – | – | – | – |
| `kdl_metin_birlestir` `ptr(ptr,ptr)` | V | V | V | V | V | V |
| `kdl_metin_birlestir_r` `ptr(ptr,ptr,ptr)` | V | V | V | V | V | V |
| `kdl_metin_biter` `i1(ptr,ptr)` | V | V | V | V | V | V |
| `kdl_metin_buyuk` `ptr(ptr)` | V | V | V | V | V | V |
| `kdl_metin_buyuk_ascii` `ptr(ptr)` | V | V | V | V | V | V |
| `kdl_metin_buyuk_ascii_r` `ptr(ptr,ptr)` | V | V | V | V | V | V |
| `kdl_metin_buyuk_r` `ptr(ptr,ptr)` | V | V | V | V | V | V |
| `kdl_metin_buyuk_tr` `ptr(ptr)` | V | V | V | V | V | V |
| `kdl_metin_buyuk_tr_r` `ptr(ptr,ptr)` | V | V | V | V | V | V |
| `kdl_metin_esit` `i1(ptr,ptr)` | V | V | V | V | V | V |
| `kdl_metin_gecerli` `i1(ptr)` | V | V | V | V | V | V |
| `kdl_metin_icerir` `i1(ptr,ptr)` | V | V | V | V | B | B |
| `kdl_metin_kes` `ptr(ptr,i32,i32)` | V | V | V | V | V | V |
| `kdl_metin_kes_r` `ptr(ptr,ptr,i32,i32)` | V | V | V | V | V | V |
| `kdl_metin_kesirli` `double(ptr)` | V | B | B | B | B | B |
| `kdl_metin_kesirli_gecerli` `i1(ptr)` | V | B | B | B | B | B |
| `kdl_metin_kirp` `ptr(ptr)` | V | V | V | V | B | B |
| `kdl_metin_kirp_r` `ptr(ptr,ptr)` | V | V | V | V | B | B |
| `kdl_metin_kopya_r` `ptr(ptr,ptr)` | V | V | V | V | V | V |
| `kdl_metin_kucuk` `ptr(ptr)` | V | V | V | V | V | V |
| `kdl_metin_kucuk_ascii` `ptr(ptr)` | V | V | V | V | V | V |
| `kdl_metin_kucuk_ascii_r` `ptr(ptr,ptr)` | V | V | V | V | V | V |
| `kdl_metin_kucuk_r` `ptr(ptr,ptr)` | V | V | V | V | V | V |
| `kdl_metin_kucuk_tr` `ptr(ptr)` | V | V | V | V | V | V |
| `kdl_metin_kucuk_tr_r` `ptr(ptr,ptr)` | V | V | V | V | V | V |
| `kdl_metin_tam` `i64(ptr)` | V | V | V | V | B | B |
| `kdl_metin_tam_gecerli` `i1(ptr)` | V | V | V | V | V | V |
| `kdl_metin_uzunluk` `i32(ptr)` | V | V | V | V | V | V |
| `kdl_metin_yer_degistir` `ptr(ptr,ptr,ptr)` | V | V | V | V | B | B |
| `kdl_metin_yer_degistir_r` `ptr(ptr,ptr,ptr,ptr)` | V | V | V | V | V | V |
| `kdl_mmio_oku16` `i16(i64)` | V | V | V | V | B | B |
| `kdl_mmio_oku32` `i32(i64)` | V | V | V | V | V | V |
| `kdl_mmio_oku64` `i64(i64)` | V | V | V | V | B | B |
| `kdl_mmio_yaz16` `void(i64,i16)` | V | V | V | V | B | B |
| `kdl_mmio_yaz32` `void(i64,i32)` | V | V | V | V | V | V |
| `kdl_mmio_yaz64` `void(i64,i64)` | V | V | V | V | B | B |
| `kdl_oku_karakter` `i32()` | V | V | V | V | B | B |
| `kdl_ondalik_bicimle` `ptr(ptr)` | V | B | B | B | B | B |
| `kdl_os_rastgele` `i64()` | V | B | B | B | B | B |
| `kdl_otp_anahtar_uret` `i32(ptr,i32)` | V | B | B | B | B | B |
| `kdl_otp_xor_uygula` `i32(ptr,ptr,ptr)` | V | B | B | B | B | B |
| `kdl_panik` `void(ptr)` | V | V | V | V | V | V |
| `kdl_semafor_al` `void(i64)` | V | B | B | B | B | B |
| `kdl_semafor_birak` `void(i64)` | V | B | B | B | B | B |
| `kdl_semafor_olustur` `i64(i32)` | V | B | B | B | B | B |
| `kdl_semafor_yok` `void(i64)` | V | B | B | B | B | B |
| `kdl_soket_al` `ptr(i64,i32)` | V | B | B | B | B | B |
| `kdl_soket_al_r` `ptr(ptr,i64,i32)` | V | B | – | B | B | B |
| `kdl_soket_baglan` `i64(ptr,i32)` | V | B | B | B | B | B |
| `kdl_soket_gecerli` `i1(i64)` | V | B | B | B | B | B |
| `kdl_soket_gonder` `i32(i64,ptr)` | V | B | B | B | B | B |
| `kdl_soket_kapat` `i32(i64)` | V | B | B | B | B | B |
| `kdl_soket_zaman_asimi` `i32(i64,i32)` | V | B | B | B | B | B |
| `kdl_soket_zaman_asti` `i1()` | V | B | B | B | B | B |
| `kdl_tahliye_aktif_al` `ptr()` | V | V | – | V* | V* | V* |
| `kdl_tahliye_basla` `ptr(ptr,ptr)` | V | V | – | V* | V* | V* |
| `kdl_tahliye_bitir` `void(ptr)` | V | V | – | V* | V* | V* |
| `kdl_tahliye_dizi` `void(ptr,ptr,ptr)` | V | V | – | V* | V* | V* |
| `kdl_tahliye_dizi_eleman` `ptr(ptr,i32)` | V | V | – | V* | V* | V* |
| `kdl_tahliye_dongu_gir` `void(ptr,ptr)` | V | V | – | V* | V* | V* |
| `kdl_tahliye_esik_ilk` `i64()` | V | V | – | V* | V* | V* |
| `kdl_tahliye_esik_sonra` `i64(ptr)` | V | V | – | V* | V* | V* |
| `kdl_tahliye_etkinlestir` `void()` | V | V | – | V* | V* | V* |
| `kdl_tahliye_is_al` `i32(ptr,ptr,ptr)` | V | V | – | V* | V* | V* |
| `kdl_tahliye_metin` `void(ptr,ptr)` | V | V | – | V* | V* | V* |
| `kdl_tahliye_ust_al` `ptr()` | V | V | – | V* | V* | V* |
| `kdl_tahliye_yukselt_basla` `ptr(ptr,ptr)` | V | V | – | V* | V* | V* |
| `kdl_tahliye_yukselt_bitir` `void(ptr)` | V | V | – | V* | V* | V* |
| `kdl_tam_metin` `ptr(i64)` | V | V | V | V | V | V |
| `kdl_tam_metin_r` `ptr(ptr,i64)` | V | V | V | V | V | V |
| `kdl_yaz_bayt` `void(i32)` | V | V | V | V | B | B |
| `kdl_yaz_karakter` `void(i32)` | V | V | V | V | B | B |
| `kdl_yaz_onaltilik` `void(i64)` | V | V | V | V | B | B |
| `kdl_yaz_tam` `void(i32)` | V | V | V | V | B | B |
| `kdl_yaz_tam64` `void(i64)` | V | V | V | V | B | B |
| `kdl_yazdir_hata` `void(ptr)` | V | V | V | V | B | B |
| `kdl_yazdir_isaretsiz_tam` `void(i32)` | V | V | V | V | B | B |
| `kdl_yazdir_isaretsiz_tam64` `void(i64)` | V | V | V | V | B | B |
| `kdl_yazdir_karakter` `void(i32)` | V | V | V | V | B | B |
| `kdl_yazdir_metin` `void(ptr)` | V | V | V | V | B | B |
| `kdl_yazdir_onaltilik` `void(i64)` | V | V | V | V | B | B |
| `kdl_yazdir_puts` `i32(ptr)` | V | – | – | – | – | – |
| `kdl_yazdir_satir` `void()` | V | V | V | V | B | B |
| `kdl_yazdir_tam` `void(i32)` | V | V | V | V | B | B |
| `kdl_yazdir_tam64` `void(i64)` | V | V | V | V | B | B |
| `kdl_yetki_delege` `void(ptr,ptr,i16)` | V | V | V | V | V | V |
| `kdl_yetki_geri_al` `void(ptr)` | V | V | V | V | V | V |
| `kdl_yetki_olustur` `void(ptr,i16,i16)` | V | V | V | V | V | V |

Yalnız hatalı kod üretiminin tanı işaretleri (altı hedefte de tanımsız, bildirimsiz çağrı oluşursa kapı kırmızı) `kdl_cg_hata_alan`, `kdl_cg_hata_icin_koleksiyon`, `kdl_cg_hata_kapanis_bekleniyor`.

## Dil işlevleri

137 adın 88 normal imzası için otomatik çağrı derlendi. Öteki adlar için kod üreticisinin özel indirmeleri kullanıldı. İ doğrudan IR veya değer işlemi. Bir tip ya da kipte eksik olması B için yeterli.

Belgede “yalnız konak” etiketi yok. Konak kaynağı olarak anlatılan `os_rastgele` çıplak hedefte de derleniyor, çağrıya tanım yok.

| Dil adı | Konak | ARM64 | BIOS | UEFI | ELF-x86_64 | ELF-ARM64 |
| --- | --- | --- | --- | --- | --- | --- |
| `alan` | İ | İ | İ | İ | İ | İ |
| `arg_al` | V | B | B | B | B | B |
| `arg_sayi` | V | B | B | B | B | B |
| `bariyer_bekle` | V | B | B | B | B | B |
| `bariyer_olustur` | V | B | B | B | B | B |
| `bariyer_yok` | V | B | B | B | B | B |
| `bellek_al` | V | V | V | V | V | V |
| `bellek_kopyala` | V | V | V | V | V | V |
| `bellek_serbest` | V | V | V | V | V | V |
| `bir` | İ | İ | İ | İ | İ | İ |
| `bölge_al` | V | V | V | V | V | V |
| `bölge_bu` | İ | İ | İ | İ | İ | İ |
| `delege` | V | V | V | V | V | V |
| `değer` | İ | İ | İ | İ | İ | İ |
| `dizi_al` | V | V | V | V | V | V |
| `dizi_boyut` | V | V | V | V | V | V |
| `dizi_ekle` | V | V | V | V | V | V |
| `dizi_kapasite` | V | V | V | V | V | V |
| `dizi_kapasite_ayarla` | V | V | V | V | V | V |
| `dizi_olustur` | V | V | V | V | V | V |
| `dizi_yaz` | V | V | V | V | V | V |
| `dondur` | İ | İ | İ | İ | İ | İ |
| `dosya_ac` | V | B | B | B | V | V |
| `dosya_bayt_oku` | V | B | B | B | V | V |
| `dosya_bayt_yaz` | V | B | B | B | B | B |
| `dosya_boyut` | V | B | B | B | V | V |
| `dosya_dizin_listele` | V | B | B | B | B | B |
| `dosya_dizin_olustur` | V | B | B | B | B | B |
| `dosya_dizin_sil` | V | B | B | B | B | B |
| `dosya_dizin_var_mi` | V | B | B | B | B | B |
| `dosya_gecerli` | V | B | B | B | V | V |
| `dosya_gecersiz` | V | B | B | B | V | V |
| `dosya_kapat` | V | B | B | B | V | V |
| `dosya_oku` | V | B | B | B | B | B |
| `dosya_parca_oku` | V | B | B | B | V | V |
| `dosya_parca_yaz` | V | B | B | B | V | V |
| `dosya_sil` | V | B | B | B | V | V |
| `dosya_var_mi` | V | B | B | B | B | B |
| `dosya_yaz` | V | B | B | B | B | B |
| `dosya_yeniden_adlandir` | V | B | B | B | B | B |
| `geri_al` | V | V | V | V | V | V |
| `gönderen` | İ | İ | İ | İ | İ | İ |
| `görev_başlat` | V | V | V | V | B | B |
| `görev_birleştir` | V | V | V | V | B | B |
| `hata` | İ | İ | İ | İ | İ | İ |
| `hiç` | İ | İ | İ | İ | İ | İ |
| `ifşa` | İ | İ | İ | İ | İ | İ |
| `kanal_al` | V | V | V | V | V | V |
| `kanal_gönder` | V | V | V | V | V | V |
| `kanal_oluştur` | V | V | V | V | V | V |
| `kesirli_metin` | V | B | B | B | B | B |
| `kilit_al` | V | B | B | B | B | B |
| `kilit_birak` | V | B | B | B | B | B |
| `kilit_olustur` | V | B | B | B | B | B |
| `kilit_yok` | V | B | B | B | B | B |
| `kod_gecerli` | V | V | V | V | V | V |
| `kod_metin` | V | V | V | V | V | V |
| `metin_baslar` | V | V | V | V | B | B |
| `metin_bayt` | V | V | V | V | V | V |
| `metin_baytlardan` | V | V | V | V | V | V |
| `metin_baytlari` | V | V | V | V | V | V |
| `metin_birlestir` | V | V | V | V | V | V |
| `metin_biter` | V | V | V | V | V | V |
| `metin_buyuk` | V | V | V | V | V | V |
| `metin_buyuk_ascii` | V | V | V | V | V | V |
| `metin_buyuk_tr` | V | V | V | V | V | V |
| `metin_esit` | İ | V | V | V | V | V |
| `metin_gecerli` | V | V | V | V | V | V |
| `metin_icerir` | V | V | V | V | B | B |
| `metin_kes` | V | V | V | V | V | V |
| `metin_kesirli` | V | B | B | B | B | B |
| `metin_kesirli_gecerli` | V | B | B | B | B | B |
| `metin_kirp` | V | V | V | V | B | B |
| `metin_kucuk` | V | V | V | V | V | V |
| `metin_kucuk_ascii` | V | V | V | V | V | V |
| `metin_kucuk_tr` | V | V | V | V | V | V |
| `metin_tam` | V | V | V | V | B | B |
| `metin_tam_gecerli` | V | V | V | V | V | V |
| `metin_uzunluk` | V | V | V | V | V | V |
| `metin_yer_degistir` | V | V | V | V | B | B |
| `mmio_oku16` | V | V | V | V | B | B |
| `mmio_oku32` | V | V | V | V | V | V |
| `mmio_oku64` | V | V | V | V | B | B |
| `mmio_yaz16` | V | V | V | V | B | B |
| `mmio_yaz32` | V | V | V | V | V | V |
| `mmio_yaz64` | V | V | V | V | B | B |
| `oku_karakter` | V | V | V | V | B | B |
| `ondalik_bicimle` | V | B | B | B | B | B |
| `os_rastgele` | V | B | B | B | B | B |
| `otp_anahtar_uret` | V | B | B | B | B | B |
| `otp_xor_uygula` | V | B | B | B | B | B |
| `sabitsüre_olustur` | İ | İ | İ | İ | İ | İ |
| `semafor_al` | V | B | B | B | B | B |
| `semafor_birak` | V | B | B | B | B | B |
| `semafor_olustur` | V | B | B | B | B | B |
| `semafor_yok` | V | B | B | B | B | B |
| `soket_al` | V | B | B | B | B | B |
| `soket_baglan` | V | B | B | B | B | B |
| `soket_gecerli` | V | B | B | B | B | B |
| `soket_gonder` | V | B | B | B | B | B |
| `soket_kapat` | V | B | B | B | B | B |
| `soket_zaman_asimi` | V | B | B | B | B | B |
| `soket_zaman_asti` | V | B | B | B | B | B |
| `sıfır` | İ | İ | İ | İ | İ | İ |
| `tam_metin` | V | V | V | V | V | V |
| `tamam` | İ | İ | İ | İ | İ | İ |
| `tekkez_olustur` | İ | İ | İ | İ | İ | İ |
| `vektor_buyuk` | İ | İ | İ | İ | İ | İ |
| `vektor_doldur` | İ | İ | İ | İ | İ | İ |
| `vektor_eleman` | V | V | V | V | V | V |
| `vektor_eleman_yerlestir` | V | V | V | V | V | V |
| `vektor_esit` | İ | İ | İ | İ | İ | İ |
| `vektor_kucuk` | İ | İ | İ | İ | İ | İ |
| `vektor_max` | İ | İ | İ | İ | İ | İ |
| `vektor_min` | İ | İ | İ | İ | İ | İ |
| `vektor_sakla` | V | V | V | V | V | V |
| `vektor_sec` | İ | İ | İ | İ | İ | İ |
| `vektor_topla` | İ | İ | İ | İ | İ | İ |
| `vektor_ve_azalt` | İ | İ | İ | İ | İ | İ |
| `vektor_veya_azalt` | İ | İ | İ | İ | İ | İ |
| `vektor_yukle` | V | V | V | V | V | V |
| `yaz_bayt` | V | V | V | V | B | B |
| `yaz_karakter` | V | V | V | V | B | B |
| `yaz_onaltilik` | V | V | V | V | B | B |
| `yaz_tam` | V | V | V | V | B | B |
| `yaz_tam64` | V | V | V | V | B | B |
| `yazdir` | V | B | B | B | B | B |
| `yazdir_hata` | V | V | V | V | B | B |
| `yazdir_isaretsiz_tam` | V | V | V | V | B | B |
| `yazdir_isaretsiz_tam64` | V | V | V | V | B | B |
| `yazdir_karakter` | V | V | V | V | B | B |
| `yazdir_metin` | V | V | V | V | B | B |
| `yazdir_onaltilik` | V | V | V | V | B | B |
| `yazdir_satir` | V | V | V | V | B | B |
| `yazdir_tam` | V | V | V | V | B | B |
| `yazdir_tam64` | V | V | V | V | B | B |
| `yetki_olustur` | V | V | V | V | V | V |

## Modüller

Var, üretilen gövdelerde istenen çalışma zamanı simgelerinin hepsinin bulunduğunu belirtir. Jeneriklerde yalnız somutlaştırılan gövdeler ölçülür. Kullanılmayan işlevler ayıklanırsa bir modülün alt kümesi de bağlanabilir. Bu ölçüm donanım ve çalışma davranışını sınamaz.

| Kaynak | ARM64 | BIOS | UEFI | Kapsam |
|---|---|---|---|---|
| `kütüphane/dizi.kem` | Var | Var | Var | tam32 örneği |
| `stdlib/ag.kem` | Eksik `kdl_soket_al_r`, `kdl_soket_baglan`, `kdl_soket_gecerli`, `kdl_soket_gonder`, `kdl_soket_kapat`, `kdl_soket_zaman_asimi`, `kdl_soket_zaman_asti` | Eksik `kdl_soket_al`, `kdl_soket_baglan`, `kdl_soket_gecerli`, `kdl_soket_gonder`, `kdl_soket_kapat`, `kdl_soket_zaman_asimi`, `kdl_soket_zaman_asti` | Eksik `kdl_soket_al`, `kdl_soket_al_r`, `kdl_soket_baglan`, `kdl_soket_gecerli`, `kdl_soket_gonder`, `kdl_soket_kapat`, `kdl_soket_zaman_asimi`, `kdl_soket_zaman_asti` |  |
| `stdlib/arama.kem` | Var | Var | Var | tam32 örneği |
| `stdlib/bariyer.kem` | Eksik `kdl_bariyer_bekle`, `kdl_bariyer_olustur`, `kdl_bariyer_yok` | Eksik `kdl_bariyer_bekle`, `kdl_bariyer_olustur`, `kdl_bariyer_yok` | Eksik `kdl_bariyer_bekle`, `kdl_bariyer_olustur`, `kdl_bariyer_yok` |  |
| `stdlib/bit.kem` | Var | Var | Var |  |
| `stdlib/dizi.kem` | Var | Var | Var |  |
| `stdlib/dosya.kem` | Eksik `kdl_dosya_ac`, `kdl_dosya_bayt_yaz`, `kdl_dosya_boyut`, `kdl_dosya_dizin_listele_r`, `kdl_dosya_dizin_olustur`, `kdl_dosya_dizin_sil`, `kdl_dosya_dizin_var_mi`, `kdl_dosya_gecerli`, `kdl_dosya_gecersiz`, `kdl_dosya_kapat`, `kdl_dosya_oku_r`, `kdl_dosya_parca_oku`, `kdl_dosya_parca_yaz`, `kdl_dosya_sil`, `kdl_dosya_var_mi`, `kdl_dosya_yaz`, `kdl_dosya_yeniden_adlandir` | Eksik `kdl_dosya_ac`, `kdl_dosya_bayt_yaz`, `kdl_dosya_boyut`, `kdl_dosya_dizin_listele`, `kdl_dosya_dizin_olustur`, `kdl_dosya_dizin_sil`, `kdl_dosya_dizin_var_mi`, `kdl_dosya_gecerli`, `kdl_dosya_gecersiz`, `kdl_dosya_kapat`, `kdl_dosya_oku`, `kdl_dosya_parca_oku`, `kdl_dosya_parca_yaz`, `kdl_dosya_sil`, `kdl_dosya_var_mi`, `kdl_dosya_yaz`, `kdl_dosya_yeniden_adlandir` | Eksik `kdl_dosya_ac`, `kdl_dosya_bayt_yaz`, `kdl_dosya_boyut`, `kdl_dosya_dizin_listele`, `kdl_dosya_dizin_listele_r`, `kdl_dosya_dizin_olustur`, `kdl_dosya_dizin_sil`, `kdl_dosya_dizin_var_mi`, `kdl_dosya_gecerli`, `kdl_dosya_gecersiz`, `kdl_dosya_kapat`, `kdl_dosya_oku`, `kdl_dosya_oku_r`, `kdl_dosya_parca_oku`, `kdl_dosya_parca_yaz`, `kdl_dosya_sil`, `kdl_dosya_var_mi`, `kdl_dosya_yaz`, `kdl_dosya_yeniden_adlandir` |  |
| `stdlib/eslem.kem` | Var | Var | Var | tam32 örneği |
| `stdlib/geometri.kem` | Var | Var | Var |  |
| `stdlib/istatistik.kem` | Var | Var | Var |  |
| `stdlib/json.kem` | Eksik `kdl_kesirli_metin_r`, `kdl_metin_kesirli`, `kdl_metin_kesirli_gecerli` | Eksik `kdl_kesirli_metin`, `kdl_metin_kesirli`, `kdl_metin_kesirli_gecerli` | Eksik `kdl_kesirli_metin`, `kdl_kesirli_metin_r`, `kdl_metin_kesirli`, `kdl_metin_kesirli_gecerli` |  |
| `stdlib/karma.kem` | Var | Var | Var |  |
| `stdlib/kesir.kem` | Var | Var | Var |  |
| `stdlib/kilit.kem` | Eksik `kdl_kilit_al`, `kdl_kilit_birak`, `kdl_kilit_olustur`, `kdl_kilit_yok` | Eksik `kdl_kilit_al`, `kdl_kilit_birak`, `kdl_kilit_olustur`, `kdl_kilit_yok` | Eksik `kdl_kilit_al`, `kdl_kilit_birak`, `kdl_kilit_olustur`, `kdl_kilit_yok` |  |
| `stdlib/kripto.kem` | Var | Var | Var |  |
| `stdlib/kripto/anahtar.kem` | Var | Var | Var |  |
| `stdlib/kripto/blake3.kem` | Var | Var | Var | karma.kem ile |
| `stdlib/kripto/cekirdek/sifre_cekirdek.kem` | Var | Var | Var |  |
| `stdlib/kripto/drbg_chacha20.kem` | Var | Var | Var |  |
| `stdlib/kripto/egri25519.kem` | Var | Var | Var |  |
| `stdlib/kripto/hkdf_sha256.kem` | Var | Var | Var |  |
| `stdlib/kripto/karma.kem` | Var | Var | Var |  |
| `stdlib/kripto/rastgele.kem` | Eksik `kdl_os_rastgele` | Eksik `kdl_os_rastgele` | Eksik `kdl_os_rastgele` |  |
| `stdlib/kripto/sha384.kem` | Var | Var | Var |  |
| `stdlib/kripto/sha512.kem` | Var | Var | Var |  |
| `stdlib/kripto/sifre.kem` | Var | Var | Var |  |
| `stdlib/kuyruk.kem` | Var | Var | Var |  |
| `stdlib/matris.kem` | Var | Var | Var |  |
| `stdlib/metin.kem` | Var | Var | Var |  |
| `stdlib/obek.kem` | Var | Var | Var | tam32 örneği |
| `stdlib/opsiyonel.kem` | Var | Var | Var |  |
| `stdlib/rastgele.kem` | Var | Var | Var |  |
| `stdlib/regex.kem` | Var | Var | Var |  |
| `stdlib/semafor.kem` | Eksik `kdl_semafor_al`, `kdl_semafor_birak`, `kdl_semafor_olustur`, `kdl_semafor_yok` | Eksik `kdl_semafor_al`, `kdl_semafor_birak`, `kdl_semafor_olustur`, `kdl_semafor_yok` | Eksik `kdl_semafor_al`, `kdl_semafor_birak`, `kdl_semafor_olustur`, `kdl_semafor_yok` |  |
| `stdlib/sirali.kem` | Var | Var | Var | tam32 örneği |
| `stdlib/sonuc.kem` | Var | Var | Var |  |
| `stdlib/tablo.kem` | Var | Var | Var |  |
| `stdlib/temel/denetli.kem` | Var | Var | Var |  |
| `stdlib/temel/karsilastir.kem` | Var | Var | Var | tam32 örneği |
| `stdlib/temel/matematik.kem` | Var | Var | Var |  |
| `stdlib/temel/sayisal.kem` | Var | Var | Var |  |
| `stdlib/yigin.kem` | Var | Var | Var |  |
| `stdlib/zaman.kem` | Var | Var | Var |  |
