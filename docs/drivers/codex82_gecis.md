# C derleyicisinden çıkış · H1(e)

Linux ARM64, KEMGU_TEK=1, f8042473. Make veritabanındaki test_tumu
önkoşul ağacından 319 kapı. Bu bir geçiş planıdır. Bu dalgada eski
tarifler çalışmayı sürdürür. Önce build/tohum.ll üretimindeki C
bağımlılığını ve ortak başlangıç aşamasını kaldırmak gerekir.

- Sil (22) doğrudan src bağlayan test ikilisini kaldırır.
  [Envanter](codex82_c_testleri.tsv) her satırın dosya ve gerekçesini verir.
  Kök dışındaki `bench` de silinir, 12 C iç ölçümünün karşılığı yok.
- Değiştir (8) ortak altın kapıya devredilecek karşılaştırmadır.
  [Bağlantı notları](codex82_bulgular.md) eski betiklerden hangi veri
  ve ek denetimlerin tutulacağını açıklar.
- Uyarla (27) kapıyı tutar, C çağrısını veya kaynak
  bağımlılığını kaldırır. Referansı eksik olanlarda önce sonuçları sabitleyin.
- Kalır (262) amacı korur. Ortak KEMGU ikilisi ve tohum
  değişimi her satırda tekrarlanmıyor. QEMU alt hedeflerindeki c etiketi
  tek kipte farklı bir derleyiciyi kanıtlamaz. Süre ölçümüne kadar
  bu hedefler de listede.

## Kayıp hesabı

973 sınamadan 471 gömülü denetim, 21 LSP ve 292 miras satırıyla
784 dış davranış izlenir. 189 C iç sınaması (%19,4) birebir taşınmaz.
19 bağımsız test dosyası bu paydaya dahil değildir. İki kaçış işareti
yalnız son IR üzerinden gözlenebilir. Yedi miras farkı 24 açık tanının
alt kümesidir. 104 sözcük ve 105 AST beklentisi bağımsız lexer ve parser
korpuslarının yerine sayılmadı. 2.556 ortak altın satırı kip sayısıdır,
benzersiz kaynak sayısı değildir. Yeni programlarda canlı ikinci görüş
kaybolur. Bu yüzden yeni ve değişmiş girdiler otomatik kabul edilmez.

## Kök takım

| Hedef | Karar | Karşılık veya eksik |
|---|---|---|
| `calistir_acilis_karar` | Kalır | — |
| `calistir_ag_es` | Kalır | — |
| `calistir_ag_kosum` | Kalır | — |
| `calistir_alan_uyari` | Kalır | — |
| `calistir_altin_denetim` | Uyarla | Kayıtlı tanıları codegen ile denetle. |
| `calistir_altin_sonuc` | Kalır | — |
| `calistir_anahtar_kelime_kapisi` | Uyarla | src/anahtar_kelime.c yerine sabit sözcük listesi kullan. |
| `calistir_arayuz` | Uyarla | Arayüz ve bağımlılık beklentilerini sabitle. Çapraz okuma kaybolur. |
| `calistir_arena_test` | Sil | taşınmaz 19 |
| `calistir_arm64_test` | Kalır | — |
| `calistir_arm_ag_yalitim` | Kalır | — |
| `calistir_arm_bag_nesli` | Kalır | — |
| `calistir_arm_blok_bolum` | Kalır | — |
| `calistir_arm_fat32` | Kalır | — |
| `calistir_arm_fat_kabuk` | Kalır | — |
| `calistir_arm_fd` | Kalır | — |
| `calistir_arm_fd_yalitim` | Kalır | — |
| `calistir_arm_h5_bolum` | Kalır | — |
| `calistir_arm_kabul_prova` | Kalır | — |
| `calistir_arm_mcs_ilerleme` | Kalır | — |
| `calistir_arm_smp` | Kalır | — |
| `calistir_arm_smp_asiri` | Kalır | — |
| `calistir_arm_smp_bellek` | Kalır | — |
| `calistir_arm_smp_ipi` | Kalır | — |
| `calistir_arm_smp_kilit` | Kalır | — |
| `calistir_arm_smp_paralel` | Kalır | — |
| `calistir_arm_smp_saglamlik` | Kalır | — |
| `calistir_arm_smp_surec` | Kalır | — |
| `calistir_arm_smp_tlb` | Kalır | — |
| `calistir_arm_uart_mmio32` | Kalır | — |
| `calistir_arm_yigin` | Kalır | — |
| `calistir_arm_zaman_orani` | Kalır | — |
| `calistir_artimli` | Uyarla | Tek sürücüyle önbellek ve yeniden derleme sayıları kalır. |
| `calistir_asan_denetim` | Kalır | — |
| `calistir_asan_matris` | Kalır | — |
| `calistir_ast_test` | Sil | taşınmaz 31 |
| `calistir_baremetal_diff` | Değiştir | calistir_altin_sonuc · 16 birleşik birim. Parça sınıflandırmasını koru. C82-001 açık. |
| `calistir_belge_kapisi` | Kalır | — |
| `calistir_birim` | Uyarla | Ayrı ve birleşik derlemeyi karşılaştır. C ile çapraz bağlama kaybolur. |
| `calistir_bm_x86_acilis_suresi` | Kalır | — |
| `calistir_bm_x86_ag_arac` | Kalır | — |
| `calistir_bm_x86_ag_iki` | Kalır | — |
| `calistir_bm_x86_ag_l3` | Kalır | — |
| `calistir_bm_x86_ag_parca` | Kalır | — |
| `calistir_bm_x86_ag_pc` | Kalır | — |
| `calistir_bm_x86_ag_saglamlik` | Kalır | — |
| `calistir_bm_x86_ag_saglamlik_c_aktarim` | Kalır | — |
| `calistir_bm_x86_ag_saglamlik_c_cerceve` | Kalır | — |
| `calistir_bm_x86_ag_saglamlik_c_zaman` | Kalır | — |
| `calistir_bm_x86_ag_saglamlik_self_aktarim` | Kalır | — |
| `calistir_bm_x86_ag_saglamlik_self_cerceve` | Kalır | — |
| `calistir_bm_x86_ag_saglamlik_self_zaman` | Kalır | — |
| `calistir_bm_x86_ag_udp` | Kalır | — |
| `calistir_bm_x86_ahci` | Kalır | — |
| `calistir_bm_x86_apic` | Kalır | — |
| `calistir_bm_x86_apic_bolum_c` | Kalır | — |
| `calistir_bm_x86_apic_bolum_self` | Kalır | — |
| `calistir_bm_x86_arac16` | Kalır | — |
| `calistir_bm_x86_belge15` | Kalır | — |
| `calistir_bm_x86_blok` | Kalır | — |
| `calistir_bm_x86_boru` | Kalır | — |
| `calistir_bm_x86_buyuk_elf` | Kalır | — |
| `calistir_bm_x86_cok_surec` | Kalır | — |
| `calistir_bm_x86_cok_surec_arka` | Kalır | — |
| `calistir_bm_x86_cok_surec_cocuk` | Kalır | — |
| `calistir_bm_x86_cok_surec_cocuk_bolum_c_1` | Kalır | — |
| `calistir_bm_x86_cok_surec_cocuk_bolum_c_6` | Kalır | — |
| `calistir_bm_x86_cok_surec_cocuk_bolum_self_1` | Kalır | — |
| `calistir_bm_x86_cok_surec_cocuk_bolum_self_6` | Kalır | — |
| `calistir_bm_x86_cok_surec_hesap` | Kalır | — |
| `calistir_bm_x86_dayaniklilik` | Kalır | — |
| `calistir_bm_x86_disk` | Kalır | — |
| `calistir_bm_x86_disk_hata` | Kalır | — |
| `calistir_bm_x86_donanim` | Kalır | — |
| `calistir_bm_x86_dosyalar` | Kalır | — |
| `calistir_bm_x86_dosyalar_bolum_c_gezgin` | Kalır | — |
| `calistir_bm_x86_dosyalar_bolum_c_gezgin_salt` | Kalır | — |
| `calistir_bm_x86_dosyalar_bolum_self_gezgin` | Kalır | — |
| `calistir_bm_x86_dosyalar_bolum_self_gezgin_salt` | Kalır | — |
| `calistir_bm_x86_duzenle` | Kalır | — |
| `calistir_bm_x86_e1000` | Kalır | — |
| `calistir_bm_x86_ekran` | Kalır | — |
| `calistir_bm_x86_ekran_fare` | Kalır | — |
| `calistir_bm_x86_ekran_fare_bolum_c_ps2` | Kalır | — |
| `calistir_bm_x86_ekran_fare_bolum_c_usb` | Kalır | — |
| `calistir_bm_x86_ekran_fare_bolum_self_ps2` | Kalır | — |
| `calistir_bm_x86_ekran_fare_bolum_self_usb` | Kalır | — |
| `calistir_bm_x86_girdi15` | Kalır | — |
| `calistir_bm_x86_guc` | Kalır | — |
| `calistir_bm_x86_hda_acilis` | Kalır | — |
| `calistir_bm_x86_heap_uzat` | Kalır | — |
| `calistir_bm_x86_http` | Kalır | — |
| `calistir_bm_x86_istisna` | Kalır | — |
| `calistir_bm_x86_kabuk` | Kalır | — |
| `calistir_bm_x86_kabuk14` | Kalır | — |
| `calistir_bm_x86_kabuk14_1` | Kalır | — |
| `calistir_bm_x86_kabuk14_6` | Kalır | — |
| `calistir_bm_x86_kabuk_tahliye` | Kalır | — |
| `calistir_bm_x86_kapat` | Kalır | — |
| `calistir_bm_x86_kaynak` | Kalır | — |
| `calistir_bm_x86_kaynak_cocuk` | Kalır | — |
| `calistir_bm_x86_kaynak_cocuk_bolum_c_1` | Kalır | — |
| `calistir_bm_x86_kaynak_cocuk_bolum_c_6` | Kalır | — |
| `calistir_bm_x86_kaynak_cocuk_bolum_self_1` | Kalır | — |
| `calistir_bm_x86_kaynak_cocuk_bolum_self_6` | Kalır | — |
| `calistir_bm_x86_kaynak_editor` | Kalır | — |
| `calistir_bm_x86_kaynak_editor_bolum_c_1` | Kalır | — |
| `calistir_bm_x86_kaynak_editor_bolum_c_6` | Kalır | — |
| `calistir_bm_x86_kaynak_editor_bolum_self_1` | Kalır | — |
| `calistir_bm_x86_kaynak_editor_bolum_self_6` | Kalır | — |
| `calistir_bm_x86_klavye16` | Kalır | — |
| `calistir_bm_x86_log` | Kalır | — |
| `calistir_bm_x86_msi` | Kalır | — |
| `calistir_bm_x86_nic_matris` | Kalır | — |
| `calistir_bm_x86_ntp` | Kalır | — |
| `calistir_bm_x86_nvme` | Kalır | — |
| `calistir_bm_x86_paket` | Kalır | — |
| `calistir_bm_x86_panik` | Kalır | — |
| `calistir_bm_x86_pat` | Kalır | — |
| `calistir_bm_x86_pci16` | Kalır | — |
| `calistir_bm_x86_program15` | Kalır | — |
| `calistir_bm_x86_ps2` | Kalır | — |
| `calistir_bm_x86_ps2_irq` | Kalır | — |
| `calistir_bm_x86_ps2_irq_c` | Kalır | — |
| `calistir_bm_x86_ps2_irq_self` | Kalır | — |
| `calistir_bm_x86_ps2_karma` | Kalır | — |
| `calistir_bm_x86_ps2_karma_c` | Kalır | — |
| `calistir_bm_x86_ps2_karma_self` | Kalır | — |
| `calistir_bm_x86_ramdisk` | Kalır | — |
| `calistir_bm_x86_saglamlik` | Kalır | — |
| `calistir_bm_x86_smp_ap` | Kalır | — |
| `calistir_bm_x86_smp_bellek` | Kalır | — |
| `calistir_bm_x86_smp_ipi` | Kalır | — |
| `calistir_bm_x86_smp_kesif` | Kalır | — |
| `calistir_bm_x86_smp_kilit` | Kalır | — |
| `calistir_bm_x86_smp_paralel` | Kalır | — |
| `calistir_bm_x86_smp_saglamlik` | Kalır | — |
| `calistir_bm_x86_smp_surec` | Kalır | — |
| `calistir_bm_x86_smp_surec_boru` | Kalır | — |
| `calistir_bm_x86_smp_surec_dosyalar` | Kalır | — |
| `calistir_bm_x86_smp_surec_hesap` | Kalır | — |
| `calistir_bm_x86_smp_surec_kabuk14` | Kalır | — |
| `calistir_bm_x86_smp_tik` | Kalır | — |
| `calistir_bm_x86_smp_tlb` | Kalır | — |
| `calistir_bm_x86_soket` | Kalır | — |
| `calistir_bm_x86_surec` | Kalır | — |
| `calistir_bm_x86_surec_abi` | Kalır | — |
| `calistir_bm_x86_tahliye` | Kalır | — |
| `calistir_bm_x86_tcp_kayip` | Kalır | — |
| `calistir_bm_x86_tcp_secenek` | Kalır | — |
| `calistir_bm_x86_tcp_temel` | Kalır | — |
| `calistir_bm_x86_tcp_verim` | Kalır | — |
| `calistir_bm_x86_tcp_verim_c_olcekli` | Kalır | — |
| `calistir_bm_x86_tcp_verim_c_olceksiz` | Kalır | — |
| `calistir_bm_x86_tcp_verim_self_olcekli` | Kalır | — |
| `calistir_bm_x86_tcp_verim_self_olceksiz` | Kalır | — |
| `calistir_bm_x86_tftp_teshis` | Kalır | — |
| `calistir_bm_x86_uefi` | Kalır | — |
| `calistir_bm_x86_uefi_kabuk` | Kalır | — |
| `calistir_bm_x86_uefi_pc` | Kalır | — |
| `calistir_bm_x86_usb` | Kalır | — |
| `calistir_bm_x86_usb_ag` | Kalır | — |
| `calistir_bm_x86_usb_hub` | Kalır | — |
| `calistir_bm_x86_v1` | Kalır | — |
| `calistir_bm_x86_v1_kesinti` | Kalır | — |
| `calistir_bm_x86_v1_tam` | Kalır | — |
| `calistir_bm_x86_v1_tam_bolum_c_1` | Kalır | — |
| `calistir_bm_x86_v1_tam_bolum_c_6` | Kalır | — |
| `calistir_bm_x86_v1_tam_bolum_self_1` | Kalır | — |
| `calistir_bm_x86_v1_tam_bolum_self_6` | Kalır | — |
| `calistir_bolge_atama_test` | Sil | c_mirasi 3 · taşınmaz 12 |
| `calistir_bolge_kirpma_test` | Kalır | — |
| `calistir_bolge_operand` | Değiştir | calistir_altin_sonuc · 288 sıralı bölge ölçümü. |
| `calistir_bolge_sayac_yarisi` | Kalır | — |
| `calistir_bolge_tembel` | Kalır | — |
| `calistir_bolge_test` | Sil | taşınmaz 22 |
| `calistir_bolge_yonlendirme` | Kalır | — |
| `calistir_bozma_taramasi` | Uyarla | 4.000 girdide sonlanmayı koru. Sessiz ve fazla ret için referans gerekir. |
| `calistir_c_mirasi` | Uyarla | MIRAS_C= ile yalnız aday. Yedi açık fark ayrıca izlenir. |
| `calistir_capability_test` | Sil | altın tanı 59 · c_mirasi 1 |
| `calistir_cekirdek_onbellek` | Kalır | — |
| `calistir_chatgpt_kopru` | Kalır | — |
| `calistir_check_genis` | Uyarla | Geniş korpus tanılarını ayrıca sabitle. Üretim listesinin tamamı tanı altında değil. |
| `calistir_check_kapisi` | Kalır | — |
| `calistir_checker_diff` | Değiştir | calistir_altin_sonuc · Tanı ve modül altınları. İnsan çıktısını cli_kahin ile ayrıca koru. |
| `calistir_ciplak_region_free` | Uyarla | Tek sürücüde tahliye denetimini koru. |
| `calistir_cli_kahin` | Uyarla | Sabit CLI beklentilerini yalnız adayda çalıştır. |
| `calistir_codegen_bootstrap` | Uyarla | Dört alt tarifin ortak tohumunu değiştir. |
| `calistir_codegen_bootstrap_bolum_checker` | Uyarla | Arşiv tohumundan aşamaları üret. Sabit nokta denetimini koru. |
| `calistir_codegen_bootstrap_bolum_fixpoint` | Uyarla | Arşiv tohumundan aşamaları üret. Sabit nokta denetimini koru. |
| `calistir_codegen_bootstrap_bolum_lexer` | Uyarla | Arşiv tohumundan aşamaları üret. Sabit nokta denetimini koru. |
| `calistir_codegen_bootstrap_bolum_parser` | Uyarla | Arşiv tohumundan aşamaları üret. Sabit nokta denetimini koru. |
| `calistir_codegen_diff` | Değiştir | calistir_altin_sonuc · cg_korpus çalışma, modül ve ret satırları. |
| `calistir_codegen_genis` | Değiştir | calistir_altin_sonuc · 87 giriş. MMIO istisnalarını ve muafiyet süzgecini koru. |
| `calistir_ct_bariyer` | Değiştir | calistir_altin_sonuc · 71 satır, iki hedef ve nesne denetimi. |
| `calistir_derleme_olcum` | Uyarla | kemgu_o2 ile C süre karşılaştırması biter. KEMGU sürelerini izle. |
| `calistir_dil_tanimi` | Kalır | — |
| `calistir_dizi_perf_test` | Kalır | — |
| `calistir_dizi_sinir_test` | Kalır | — |
| `calistir_dizi_uzat_test` | Kalır | — |
| `calistir_drf_gorunurluk` | Kalır | — |
| `calistir_drf_test` | Sil | altın tanı 54 |
| `calistir_e4k_bellek` | Kalır | — |
| `calistir_editor_gramer` | Kalır | — |
| `calistir_escape_test` | Sil | c_mirasi 19 · taşınmaz 5 |
| `calistir_eszamanli_kosum` | Kalır | — |
| `calistir_fuzz_advanced` | Sil | taşınmaz 4 |
| `calistir_fuzz_test` | Sil | taşınmaz 1 |
| `calistir_g6_gunluk` | Kalır | — |
| `calistir_g6_kabul_prova` | Kalır | — |
| `calistir_gorev_msan` | Kalır | — |
| `calistir_gorev_rho` | Kalır | — |
| `calistir_gorev_rt_test` | Kalır | — |
| `calistir_json_test` | Sil | taşınmaz 21 |
| `calistir_kanal_omru` | Kalır | — |
| `calistir_kapi_butcesi` | Kalır | — |
| `calistir_kapi_kapsam` | Kalır | — |
| `calistir_kapi_kayit` | Kalır | — |
| `calistir_kapi_secici` | Kalır | — |
| `calistir_kapi_yuzey` | Kalır | — |
| `calistir_kdl_bolge_test` | Kalır | — |
| `calistir_kem_malloc_kompozisyon` | Kalır | — |
| `calistir_kem_os_arm` | Kalır | — |
| `calistir_kem_os_arm_ag` | Kalır | — |
| `calistir_kem_os_ayristirici` | Kalır | — |
| `calistir_kem_os_pc_matris` | Kalır | — |
| `calistir_kem_os_pc_matris_gpt` | Kalır | — |
| `calistir_kem_os_pc_matris_mbr` | Kalır | — |
| `calistir_kitap` | Kalır | — |
| `calistir_kripto_check` | Kalır | — |
| `calistir_kripto_kosum` | Kalır | — |
| `calistir_kullanici_metin` | Kalır | — |
| `calistir_kurulum` | Kalır | — |
| `calistir_kurulum_qemu` | Kalır | — |
| `calistir_lambda_test` | Kalır | — |
| `calistir_lean_sorry` | Kalır | — |
| `calistir_lean_tam` | Kalır | — |
| `calistir_lexer_diff` | Uyarla | Bağımsız lexer ile sürücü karşılaşır. 22 kaynağın C çıktısını ayrıca dondur. |
| `calistir_lexer_test` | Sil | c_mirasi 103 |
| `calistir_linear_test` | Sil | altın tanı 86 · c_mirasi 3 |
| `calistir_llvm_dogrula_test` | Sil | taşınmaz 10 |
| `calistir_llvm_test` | Uyarla | KEMGU sürücüsünü kullan. C başlık bağımlılığını ayır. |
| `calistir_lsp_kahin` | Uyarla | 58 oturumu --self ile tut. |
| `calistir_lsp_test` | Sil | lsp_kahin 21 · c_mirasi 5 |
| `calistir_mmio_bare_metal` | Kalır | — |
| `calistir_mmio_test` | Sil | altın tanı 23 |
| `calistir_mmio_volatile` | Kalır | — |
| `calistir_modul_codegen` | Değiştir | calistir_altin_sonuc · 100 ana program, önekler ve 78 ek kaynak tanısı. |
| `calistir_olu_bolge` | Kalır | — |
| `calistir_otp_cli_test` | Kalır | — |
| `calistir_panik_test` | Kalır | — |
| `calistir_parser_diff` | Uyarla | Bağımsız parser ile sürücü karşılaşır. 15 kaynağın C çıktısını ayrıca dondur. |
| `calistir_parser_test` | Sil | c_mirasi 107 |
| `calistir_paylasim_denetimi` | Kalır | — |
| `calistir_perf_bellek` | Kalır | — |
| `calistir_qemu_cekirdek` | Kalır | — |
| `calistir_qemu_smoke` | Kalır | — |
| `calistir_qtest` | Kalır | — |
| `calistir_ring3_page_test_x86` | Kalır | — |
| `calistir_rpi` | Kalır | — |
| `calistir_rt_kahin` | Uyarla | Aday tanıları kalır. C sondasının sekiz sayısal WCET ölçümü kaybolur. |
| `calistir_runtime_link_test` | Kalır | — |
| `calistir_sabitsure_test` | Sil | altın tanı 38 · c_mirasi 1 |
| `calistir_self_driver` | Uyarla | Sürücü kontrollerini KEMGU ile tut. konak.kem başlangıç derlemesini değiştir. |
| `calistir_sembol_test` | Sil | taşınmaz 18 |
| `calistir_sifir_bolme` | Kalır | — |
| `calistir_sifir_uyari` | Uyarla | Yalnız kalan C kaynaklarına uygula. |
| `calistir_simd_llvm_test` | Kalır | — |
| `calistir_simd_test` | Sil | altın tanı 29 · c_mirasi 1 |
| `calistir_smp_mcs_test_arm` | Kalır | — |
| `calistir_smp_queue_test_arm` | Kalır | — |
| `calistir_snapshot_test` | Uyarla | Sürücüyü değiştir, sabit anlık görüntüleri koru. |
| `calistir_spark_imaj_denetimi` | Kalır | — |
| `calistir_stdlib_check` | Kalır | — |
| `calistir_stdlib_ithal` | Kalır | — |
| `calistir_surucu_diff` | Uyarla | Sürücü tanıları ve işlev adları için ayrı sabit liste gerekir. |
| `calistir_surucu_kosum` | Kalır | — |
| `calistir_tahliye_dongu` | Uyarla | Tahliye ve ASan denetimini tek derleyicide tut. |
| `calistir_tahliye_uret` | Kalır | — |
| `calistir_tarif_tasinabilir` | Kalır | — |
| `calistir_tasma` | Kalır | — |
| `calistir_tip_kontrol_test` | Sil | altın tanı 154 · c_mirasi 48 |
| `calistir_tip_test` | Sil | taşınmaz 26 |
| `calistir_tohum_prova` | Uyarla | C olmadan doğrulanmış tohumdan yeniden üretimi sına. |
| `calistir_u045_tavan` | Kalır | — |
| `calistir_uart_16550_test` | Kalır | — |
| `calistir_uart_pl011_test` | Kalır | — |
| `calistir_uart_vtable_test` | Kalır | — |
| `calistir_uretilenler` | Kalır | — |
| `calistir_wcet_test` | Sil | altın tanı 28 · c_mirasi 1 · taşınmaz 8 |
| `calistir_x86_acilis_kaydi` | Kalır | — |
| `calistir_x86_ag_dayaniklilik` | Kalır | — |
| `calistir_x86_bolum_kesinti` | Kalır | — |
| `calistir_x86_dayanim_kisa` | Kalır | — |
| `calistir_x86_dsdt` | Kalır | — |
| `calistir_x86_e1000e_kopma` | Kalır | — |
| `calistir_x86_erken_gop` | Kalır | — |
| `calistir_x86_kabuk_gecmisi` | Kalır | — |
| `calistir_x86_kalici_ev` | Kalır | — |
| `calistir_x86_kok_guvenligi` | Kalır | — |
| `calistir_x86_masaustu_dayanim_kisa` | Kalır | — |
| `calistir_x86_masaustu_pxe` | Kalır | — |
| `calistir_x86_masaustu_temel` | Kalır | — |
| `calistir_x86_ortak_disk` | Kalır | — |
| `calistir_x86_pc_genis` | Kalır | — |
| `calistir_x86_ps_yigin` | Kalır | — |
| `calistir_x86_rtc_fat` | Kalır | — |
| `calistir_x86_surucu_ag` | Kalır | TCP, DHCP, HTTP ve rota alt hedefleri. |
| `calistir_x86_surucu_depolama` | Kalır | USB, disk doluluğu ve fsck alt hedefleri. |
| `calistir_x86_surucu_seri` | Kalır | Seri QMP alt hedefi. |
| `calistir_x86_tani_imaji` | Kalır | — |
| `calistir_x86_usb_cikar_tak` | Kalır | — |
| `calistir_x86_usb_cok_uc` | Kalır | — |
| `calistir_x86_usb_girdi` | Kalır | — |
| `calistir_x86_usb_matris` | Kalır | — |
| `calistir_yapi_diff` | Değiştir | calistir_altin_sonuc · 285 yapı satırı. K3 ve K4 listelerini veri olarak sakla. |
| `calistir_yazdir_bare_test` | Kalır | — |
| `calistir_yigin_geri` | Kalır | — |
| `calistir_yuk_arac` | Kalır | — |

## Kök dışındaki tarifler

121 komutlu isteğe bağlı hedef. Adları make veritabanından okundu.
Bu tablo çalıştırıldıklarını göstermez. Koşulsuz olarak takıma eklenmezler.


| Hedef | Karar | Karşılık veya eksik |
|---|---|---|
| `calistir_arm_kuyruk_hazir` | Kalır | — |
| `calistir_arp_scan_test_arm` | Kalır | — |
| `calistir_bm_x86_rtc_c_1` | Kalır | — |
| `calistir_bm_x86_rtc_c_10` | Kalır | — |
| `calistir_bm_x86_rtc_c_2` | Kalır | — |
| `calistir_bm_x86_rtc_c_3` | Kalır | — |
| `calistir_bm_x86_rtc_c_4` | Kalır | — |
| `calistir_bm_x86_rtc_c_5` | Kalır | — |
| `calistir_bm_x86_rtc_c_6` | Kalır | — |
| `calistir_bm_x86_rtc_c_7` | Kalır | — |
| `calistir_bm_x86_rtc_c_8` | Kalır | — |
| `calistir_bm_x86_rtc_c_9` | Kalır | — |
| `calistir_bm_x86_rtc_self_1` | Kalır | — |
| `calistir_bm_x86_rtc_self_10` | Kalır | — |
| `calistir_bm_x86_rtc_self_2` | Kalır | — |
| `calistir_bm_x86_rtc_self_3` | Kalır | — |
| `calistir_bm_x86_rtc_self_4` | Kalır | — |
| `calistir_bm_x86_rtc_self_5` | Kalır | — |
| `calistir_bm_x86_rtc_self_6` | Kalır | — |
| `calistir_bm_x86_rtc_self_7` | Kalır | — |
| `calistir_bm_x86_rtc_self_8` | Kalır | — |
| `calistir_bm_x86_rtc_self_9` | Kalır | — |
| `calistir_capstone_arm` | Kalır | — |
| `calistir_capstone_x86` | Kalır | — |
| `calistir_crashfs_test_arm` | Kalır | — |
| `calistir_dhcp_lease_test_arm` | Kalır | — |
| `calistir_dhcp_test_arm` | Kalır | — |
| `calistir_diag_heap_yaz_arm` | Kalır | — |
| `calistir_disk_denetimi` | Kalır | — |
| `calistir_dns_ptr_test_arm` | Kalır | — |
| `calistir_dns_resolver_test_arm` | Kalır | — |
| `calistir_dns_test_arm` | Kalır | — |
| `calistir_dosya_test_arm` | Kalır | — |
| `calistir_drf_lean_proof` | Kalır | — |
| `calistir_fs_journal_test_arm` | Kalır | — |
| `calistir_g6_kabul_uzun` | Kalır | — |
| `calistir_geri_al_test_arm` | Kalır | — |
| `calistir_guvenlik_bombardiman_test_arm` | Kalır | — |
| `calistir_guvenlik_kalici_test_arm` | Kalır | — |
| `calistir_guvenlik_oku_test_arm` | Kalır | — |
| `calistir_guvenlik_spawn_test_arm` | Kalır | — |
| `calistir_guvenlik_test_arm` | Kalır | — |
| `calistir_http_get_test_arm` | Kalır | — |
| `calistir_istisna_test_x86` | Kalır | — |
| `calistir_kalici_test_arm` | Kalır | — |
| `calistir_kanal_ipc_test_arm` | Kalır | — |
| `calistir_kanal_test_arm` | Kalır | — |
| `calistir_kem_os_dtb_arm` | Kalır | — |
| `calistir_kem_os_x86` | Kalır | — |
| `calistir_kemgu_os_arm` | Kalır | — |
| `calistir_kernel_dizi_bare_metal` | Kalır | — |
| `calistir_kernel_dizi_x86_bare_metal` | Kalır | — |
| `calistir_lean_aksiyom` | Kalır | — |
| `calistir_lexer_bootstrap` | Uyarla | İlk aşamayı KEMGU ile kur. |
| `calistir_ls_test_arm` | Kalır | — |
| `calistir_metin_test_arm` | Kalır | — |
| `calistir_minifs_crud_test_arm` | Kalır | — |
| `calistir_minifs_test_arm` | Kalır | — |
| `calistir_ntp_test_arm` | Kalır | — |
| `calistir_os_kernels` | Kalır | — |
| `calistir_panik_bare_metal` | Kalır | — |
| `calistir_parser_bootstrap` | Uyarla | İlk aşamayı KEMGU ile kur. |
| `calistir_pci_enum_test_x86` | Kalır | — |
| `calistir_ping_sweep_test_arm` | Kalır | — |
| `calistir_port_scan_test_arm` | Kalır | — |
| `calistir_preempt_test_x86` | Kalır | — |
| `calistir_priority_test_arm` | Kalır | — |
| `calistir_recon_shell2_test_arm` | Kalır | — |
| `calistir_recon_shell_test_arm` | Kalır | — |
| `calistir_ring3_proc_test_x86` | Kalır | — |
| `calistir_ring3_test_x86` | Kalır | — |
| `calistir_rtc_test_arm` | Kalır | — |
| `calistir_rtc_test_x86` | Kalır | — |
| `calistir_sched_test_arm` | Kalır | — |
| `calistir_sched_test_x86` | Kalır | — |
| `calistir_sched_x86_test` | Kalır | — |
| `calistir_shell_script_test_arm` | Kalır | — |
| `calistir_sil_test_arm` | Kalır | — |
| `calistir_sleep_test_arm` | Kalır | — |
| `calistir_smp4_test_arm` | Kalır | — |
| `calistir_smp4_test_x86` | Kalır | — |
| `calistir_smp_atomic_test_arm` | Kalır | — |
| `calistir_smp_barrier_test_arm` | Kalır | — |
| `calistir_smp_compute_test_arm` | Kalır | — |
| `calistir_smp_prodcons_test_arm` | Kalır | — |
| `calistir_smp_rwlock_test_arm` | Kalır | — |
| `calistir_smp_seqlock_test_arm` | Kalır | — |
| `calistir_smp_sort_test_arm` | Kalır | — |
| `calistir_smp_test_arm` | Kalır | — |
| `calistir_smp_test_x86` | Kalır | — |
| `calistir_smp_ticket_test_arm` | Kalır | — |
| `calistir_syscall_abi_test_x86` | Kalır | — |
| `calistir_syscall_test_x86` | Kalır | — |
| `calistir_tcp_close_test_arm` | Kalır | — |
| `calistir_tcp_connect_test_arm` | Kalır | — |
| `calistir_tcp_test_arm` | Kalır | — |
| `calistir_timer_test_x86` | Kalır | — |
| `calistir_traceroute_test_arm` | Kalır | — |
| `calistir_uart_16550_bare_metal` | Kalır | — |
| `calistir_uart_echo_bare_metal` | Kalır | — |
| `calistir_uart_merhaba_bare_metal` | Kalır | — |
| `calistir_uart_merhaba_x86_bare_metal` | Kalır | — |
| `calistir_uart_pl011_bare_metal` | Kalır | — |
| `calistir_udp_test_arm` | Kalır | — |
| `calistir_userspace_dhcp_test_arm` | Kalır | — |
| `calistir_userspace_dns_test_arm` | Kalır | — |
| `calistir_userspace_fiber_test_arm` | Kalır | — |
| `calistir_userspace_http_test_arm` | Kalır | — |
| `calistir_userspace_jmp_test_arm` | Kalır | — |
| `calistir_userspace_malloc_test_arm` | Kalır | — |
| `calistir_userspace_net_test_arm` | Kalır | — |
| `calistir_userspace_ping_test_arm` | Kalır | — |
| `calistir_userspace_post_test_arm` | Kalır | — |
| `calistir_userspace_sched_test_arm` | Kalır | — |
| `calistir_userspace_shm_test_arm` | Kalır | — |
| `calistir_userspace_tcp_test_arm` | Kalır | — |
| `calistir_userspace_test_arm` | Kalır | — |
| `calistir_userspace_tftp_test_arm` | Kalır | — |
| `calistir_x86_dayanim_uzun` | Kalır | — |
| `calistir_x86_masaustu_dayanim_uzun` | Kalır | — |
| `calistir_yazdir_bare_bare_metal` | Kalır | — |
