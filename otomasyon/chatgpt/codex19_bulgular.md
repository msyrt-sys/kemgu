# Dalga 19 ölçümleri

## Bölüm 1 — ölçüm tabanı (2026-11-28T23:11:21+03:00)

Başlangıç commit’i `86ce49b`. DGX Spark, 20 mantıksal CPU (Cortex-X925 ve Cortex-A725), 4096 bayt sayfa, glibc 2.39, QEMU 8.2.2. `/dev/kvm` ile konuk gerçekten açıldı. KVM/GICv2 açılışı QEMU çıkış 1 ve `KVM does not support GICv2 emulation` ile reddedildi.

### Aynı imajlarla hızlandırıcı karşılaştırması

Konuğun kendi UART’ına yazdığı `CNTFRQ_EL0`: TCG/cortex-a72 62.500.000 Hz, KVM/host 1.000.000.000 Hz. İki durumda da giriş EL1. Her hızlandırıcıda duman ELF’sinin seri çıktısı `Merhaba KEMGU - Bare Metal` ve `42`. Normal OS imajına ayrı sıfırlanmış disk, 8. sektörde aynı kullanıcı ELF’si, virtio-blk ve virtio-net bağlandı.

| Hızlandırıcı | GIC | Sonuç | İçinde OK olan seri satırı | Son satır / sınır (sn) |
|---|---:|---|---:|---:|
| TCG | 2 | Son başarı satırı | 146 | 1.138 |
| TCG | 3 | Son başarı satırı gelmedi | 8 | 15.079 |
| KVM | 3 | Son başarı satırı gelmedi | 34 | 15.079 |

TCG/v3 yanlış v2 CPU arayüzüne (`0x08010004`) erişirken istisna bildirdi. KVM/v3 `TIMER TIK HATA` ve `PREEMPT HATA` bildirdi, son başarılı etiket [41] KANAL oldu. Aynı imajla TCG/v2’de [42] GOREV ve son başarı satırı geldi.

| SMP iş kuyruğu, iki vCPU, 20 açılış | OK | KISMI | Diğer |
|---|---:|---:|---:|
| TCG | 18 | 1 | 1 |
| KVM | 9 | 3 | 8 |

Her koşumda konuk iki vCPU ile açıldı. KISMI, tek çekirdeğin kuyruktaki bütün işleri almasıdır. Kaynakta zaten birincil çekirdeğin ikincil çekirdeğin başlangıç bayrağını yokladığı sınırlı döngü var.

QEMU `virt,dumpdtb=…`, dört vCPU ve dtc 1.7.0 ile bellekten bağımsız okunan DTB:

| Alan | TCG / GICv2 | KVM / GICv3 |
|---|---|---|
| compatible | arm,cortex-a15-gic | arm,gic-v3 |
| GICD | 0x08000000 + 0x10000 | 0x08000000 + 0x10000 |
| İkinci reg | GICC 0x08010000 + 0x10000 | GICR 0x080a0000 + 0xf60000 |
| PSCI | HVC, CPU_ON 0xc4000003 | HVC, CPU_ON 0xc4000003 |
| Sanal zamanlayıcı | PPI 11 / INTID 27 | PPI 11 / INTID 27 |
| CPU reg, etkinleştirme | 0, 1, 2, 3 / PSCI | 0, 1, 2, 3 / PSCI |
| Alt denetleyici | v2m 0x08020000 | ITS 0x08080000 |

Üç ilave TCG/GICv2 tek vCPU açılışında konuk son başarı satırından sonra QMP ile durduruldu. Host ELF sembolleri ve fiziksel bellekten heap alanını okudu. Üçünde de bump ilerlemesi 918624 bayt, bump sonrası alan 15858592 bayt, serbest liste 24 blok ve başlıklar dahil 787392 bayt. Bu tabanda ARM çekirdeği sabit sayfa tabloları kullanıyor, x86 ayırıcısındaki gibi bir serbest çerçeve sayacı sunmuyor.

### İlk tam takım

`make -j10 --output-sync=target test_tumu_olcum` çıkışı 2.

```text
=== ZAMAN RAPORU: duvar saati 30 dk 35 sn · 193 kapı · kapı toplamı 4 sa 47 dk 30 sn · derleme/diğer 02 dk 21 sn ===
       08 dk 54 sn  %29.1  calistir_bm_x86_ekran_fare
       08 dk 54 sn  %29.1  calistir_bm_x86_ag_saglamlik_self_aktarim
       08 dk 31 sn  %27.9  calistir_bm_x86_ps2_irq_self
       08 dk 27 sn  %27.6  calistir_bm_x86_dosyalar  🔴
       06 dk 58 sn  %22.8  calistir_bm_x86_tftp_teshis
       06 dk 49 sn  %22.3  calistir_bm_x86_ps2_irq_c
       06 dk 34 sn  %21.5  calistir_bm_x86_v1_tam
       06 dk 33 sn  %21.4  calistir_bm_x86_kaynak_editor
       06 dk 21 sn  %20.8  calistir_bm_x86_cok_surec_cocuk
       06 dk 12 sn  %20.3  calistir_bm_x86_kaynak_cocuk
       06 dk 04 sn  %19.8  calistir_bm_x86_apic
       06 dk 02 sn  %19.7  calistir_kem_os_pc_matris_gpt
       06 dk 00 sn  %19.6  calistir_kem_os_pc_matris_mbr
       05 dk 57 sn  %19.4  calistir_bm_x86_surec
       05 dk 51 sn  %19.2  calistir_bm_x86_duzenle
       04 dk 06 sn  %13.4  calistir_cekirdek_onbellek  ⚠ BÜTÇE (246.393 sn > 138 sn)
       02 dk 42 sn  % 8.8  calistir_bm_x86_disk  ⚠ BÜTÇE (161.738 sn > 158 sn)
       02 dk 04 sn  % 6.8  calistir_asan_denetim  ⚠ BÜTÇE (124.325 sn > 83 sn)
       01 dk 46 sn  % 5.8  calistir_bm_x86_saglamlik  ⚠ BÜTÇE (105.832 sn > 104 sn)
       01 dk 36 sn  % 5.2  calistir_codegen_diff  ⚠ BÜTÇE (95.991 sn > 60 sn)
       01 dk 28 sn  % 4.8  calistir_bm_x86_pci16  ⚠ BÜTÇE (88.115 sn > 84 sn)
       01 dk 24 sn  % 4.6  calistir_bm_x86_acilis_suresi  ⚠ BÜTÇE (84.175 sn > 77 sn)
       00 dk 21 sn  % 1.2  calistir_gorev_rho  bütçe yok
  başarısız: calistir_bm_x86_dosyalar
  disk: build 928M · boş 225 GiB
Disk build: önce 6717440 B, sonra 972808192 B, büyüme +966090752 B
Geçici dizin: önce 0, sonra 2, yeni 2
  yeni: build/surec.WgZQK1
  yeni: build/surec_gunluk.wjDPYD
```

### Makefile ARM QEMU envanteri

150 eşleşmenin 74’ü araç varlığı kontrolü, 76’sı 72 hedefte QEMU başlatması. Tam takım bağımlılık ağında iki doğrudan çağrı (duman ve ARM OS) var. İkisi de `calistir_os_kernels` kapsamındadır. Yalnız `calistir_os_kernels` içinde 70 çağrı, her iki kümenin dışında DTB hedefinde dört çağrı vardır. Python ağ kapısı ayrıca QEMU başlatır ve son seri satırını bekler. `calistir_arm64_test` host derleyicisinin hedef çıktılarını denetler. TCG tabanında aşağıdaki doğrudan çağrıların tamamı sabit timeout kullanır. SMP seçeneği verilmediyse bir vCPU yazılmıştır.

| Makefile satırı | Hedef | Makine / CPU | vCPU | RAM | Sabit süre (sn) | Tam takım | OS takımı |
|---:|---|---|---:|---|---:|---|---|
| 1119 | `calistir_qemu_smoke` | virt / cortex-a72 | 1 | varsayılan | 8 | evet | evet |
| 1289 | `calistir_kernel_dizi_bare_metal` | virt / cortex-a72 | 1 | varsayılan | 8 | hayır | evet |
| 1352 | `calistir_kem_os_dtb_arm` | virt / cortex-a72 | 1 | $$MB | 20 | hayır | hayır |
| 1404 | `calistir_kem_os_dtb_arm` | virt / cortex-a72 | 1 | 128 | 20 | hayır | hayır |
| 1418 | `calistir_kem_os_dtb_arm` | virt / cortex-a72 | 1 | 2048 | 30 | hayır | hayır |
| 1434 | `calistir_kem_os_dtb_arm` | virt / cortex-a72 | 1 | 128 | 25 | hayır | hayır |
| 1799 | `calistir_kem_os_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | evet | evet |
| 1888 | `calistir_diag_heap_yaz_arm` | virt / cortex-a72 | 1 | varsayılan | 10 | hayır | evet |
| 1909 | `calistir_capstone_arm` | virt / cortex-a72 | 1 | varsayılan | 8 | hayır | evet |
| 2389 | `calistir_sched_test_arm` | virt / cortex-a72 | 1 | varsayılan | 8 | hayır | evet |
| 2432 | `calistir_sleep_test_arm` | virt / cortex-a72 | 1 | varsayılan | 10 | hayır | evet |
| 2455 | `calistir_priority_test_arm` | virt / cortex-a72 | 1 | varsayılan | 10 | hayır | evet |
| 2487 | `calistir_kanal_test_arm` | virt / cortex-a72 | 1 | varsayılan | 10 | hayır | evet |
| 2510 | `calistir_userspace_test_arm` | virt / cortex-a72 | 1 | varsayılan | 10 | hayır | evet |
| 2533 | `calistir_userspace_shm_test_arm` | virt / cortex-a72 | 1 | varsayılan | 15 | hayır | evet |
| 2557 | `calistir_smp_test_arm` | virt / cortex-a72 | 2 | varsayılan | 15 | hayır | evet |
| 2583 | `calistir_smp_compute_test_arm` | virt / cortex-a72 | 2 | varsayılan | 20 | hayır | evet |
| 2611 | `calistir_smp_queue_test_arm` | virt / cortex-a72 | 2 | varsayılan | 20 | hayır | evet |
| 2639 | `calistir_smp_barrier_test_arm` | virt / cortex-a72 | 2 | varsayılan | 20 | hayır | evet |
| 2663 | `calistir_smp_atomic_test_arm` | virt / cortex-a72 | 2 | varsayılan | 20 | hayır | evet |
| 2693 | `calistir_smp_ticket_test_arm` | virt / cortex-a72 | 2 | varsayılan | 20 | hayır | evet |
| 2728 | `calistir_smp_mcs_test_arm` | virt / cortex-a72 | 2 | varsayılan | 20 | hayır | evet |
| 2753 | `calistir_smp_prodcons_test_arm` | virt / cortex-a72 | 2 | varsayılan | 20 | hayır | evet |
| 2795 | `calistir_smp_rwlock_test_arm` | virt / cortex-a72 | 2 | varsayılan | 20 | hayır | evet |
| 2815 | `calistir_smp_seqlock_test_arm` | virt / cortex-a72 | 2 | varsayılan | 20 | hayır | evet |
| 2835 | `calistir_smp4_test_arm` | virt / cortex-a72 | 4 | varsayılan | 20 | hayır | evet |
| 2861 | `calistir_smp_sort_test_arm` | virt / cortex-a72 | 4 | varsayılan | 20 | hayır | evet |
| 2884 | `calistir_dosya_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 2907 | `calistir_metin_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 2929 | `calistir_ls_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 2951 | `calistir_sil_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 2973 | `calistir_geri_al_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 2995 | `calistir_kanal_ipc_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 3019 | `calistir_kalici_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 3023 | `calistir_kalici_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 3051 | `calistir_fs_journal_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 3078 | `calistir_minifs_test_arm` | virt / cortex-a72 | 1 | varsayılan | 15 | hayır | evet |
| 3106 | `calistir_minifs_crud_test_arm` | virt / cortex-a72 | 1 | varsayılan | 15 | hayır | evet |
| 3137 | `calistir_crashfs_test_arm` | virt / cortex-a72 | 1 | varsayılan | 15 | hayır | evet |
| 3162 | `calistir_udp_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 3187 | `calistir_dns_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 3214 | `calistir_dhcp_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 3241 | `calistir_dhcp_lease_test_arm` | virt / cortex-a72 | 1 | varsayılan | 15 | hayır | evet |
| 3267 | `calistir_arp_scan_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 3294 | `calistir_tcp_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 3326 | `calistir_tcp_connect_test_arm` | virt / cortex-a72 | 1 | varsayılan | 20 | hayır | evet |
| 3360 | `calistir_port_scan_test_arm` | virt / cortex-a72 | 1 | varsayılan | 20 | hayır | evet |
| 3391 | `calistir_http_get_test_arm` | virt / cortex-a72 | 1 | varsayılan | 20 | hayır | evet |
| 3424 | `calistir_tcp_close_test_arm` | virt / cortex-a72 | 1 | varsayılan | 20 | hayır | evet |
| 3456 | `calistir_ping_sweep_test_arm` | virt / cortex-a72 | 1 | varsayılan | 20 | hayır | evet |
| 3483 | `calistir_traceroute_test_arm` | virt / cortex-a72 | 1 | varsayılan | 20 | hayır | evet |
| 3512 | `calistir_dns_resolver_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 3541 | `calistir_ntp_test_arm` | virt / cortex-a72 | 1 | varsayılan | 20 | hayır | evet |
| 3572 | `calistir_rtc_test_arm` | virt / cortex-a72 | 1 | varsayılan | 8 | hayır | evet |
| 3607 | `calistir_shell_script_test_arm` | virt / cortex-a72 | 1 | varsayılan | 40 | hayır | evet |
| 3643 | `calistir_recon_shell_test_arm` | virt / cortex-a72 | 1 | varsayılan | 30 | hayır | evet |
| 3679 | `calistir_recon_shell2_test_arm` | virt / cortex-a72 | 1 | varsayılan | 30 | hayır | evet |
| 3715 | `calistir_kemgu_os_arm` | virt / cortex-a72 | 1 | varsayılan | 60 | hayır | evet |
| 4039 | `calistir_dns_ptr_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 4063 | `calistir_guvenlik_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 4083 | `calistir_guvenlik_oku_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 4103 | `calistir_guvenlik_spawn_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 4127 | `calistir_guvenlik_kalici_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 4149 | `calistir_guvenlik_bombardiman_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 4173 | `calistir_userspace_net_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 4202 | `calistir_userspace_fiber_test_arm` | virt / cortex-a72 | 1 | varsayılan | 10 | hayır | evet |
| 4231 | `calistir_userspace_jmp_test_arm` | virt / cortex-a72 | 1 | varsayılan | 15 | hayır | evet |
| 4260 | `calistir_userspace_sched_test_arm` | virt / cortex-a72 | 1 | varsayılan | 15 | hayır | evet |
| 4287 | `calistir_userspace_malloc_test_arm` | virt / cortex-a72 | 1 | varsayılan | 10 | hayır | evet |
| 4315 | `calistir_userspace_dns_test_arm` | virt / cortex-a72 | 1 | varsayılan | 20 | hayır | evet |
| 4352 | `calistir_userspace_tcp_test_arm` | virt / cortex-a72 | 1 | varsayılan | 20 | hayır | evet |
| 4389 | `calistir_userspace_dhcp_test_arm` | virt / cortex-a72 | 1 | varsayılan | 20 | hayır | evet |
| 4426 | `calistir_userspace_tftp_test_arm` | virt / cortex-a72 | 1 | varsayılan | 20 | hayır | evet |
| 4458 | `calistir_userspace_ping_test_arm` | virt / cortex-a72 | 1 | varsayılan | 12 | hayır | evet |
| 4494 | `calistir_userspace_http_test_arm` | virt / cortex-a72 | 1 | varsayılan | 20 | hayır | evet |
| 4533 | `calistir_userspace_post_test_arm` | virt / cortex-a72 | 1 | varsayılan | 20 | hayır | evet |

### ARM kapıları TCG süre tabanı

Altı eşzamanlı dış iş, gerçek QEMU ve `ZAMAN_KAYDI` ile tarif başına ölçüm. Tüm alt hedefleri çalıştırabilmek için `-k` kullanıldı. Toplu make çıkışı 0. Süre sütunu her hedefin kendi tarif toplamıdır.

| Hedef | Saniye | Sonuç |
|---|---:|---|
| `calistir_arp_scan_test_arm` | 12.243 | geçti |
| `calistir_capstone_arm` | 8.206 | geçti |
| `calistir_crashfs_test_arm` | 15.353 | geçti |
| `calistir_dhcp_lease_test_arm` | 15.282 | geçti |
| `calistir_dhcp_test_arm` | 12.264 | geçti |
| `calistir_diag_heap_yaz_arm` | 10.260 | geçti |
| `calistir_dns_ptr_test_arm` | 12.253 | geçti |
| `calistir_dns_resolver_test_arm` | 12.231 | geçti |
| `calistir_dns_test_arm` | 12.258 | geçti |
| `calistir_dosya_test_arm` | 13.624 | geçti |
| `calistir_fs_journal_test_arm` | 12.263 | geçti |
| `calistir_geri_al_test_arm` | 12.722 | geçti |
| `calistir_guvenlik_bombardiman_test_arm` | 12.204 | geçti |
| `calistir_guvenlik_kalici_test_arm` | 12.205 | geçti |
| `calistir_guvenlik_oku_test_arm` | 12.214 | geçti |
| `calistir_guvenlik_spawn_test_arm` | 12.193 | geçti |
| `calistir_guvenlik_test_arm` | 12.209 | geçti |
| `calistir_http_get_test_arm` | 20.360 | geçti |
| `calistir_kalici_test_arm` | 24.240 | geçti |
| `calistir_kanal_ipc_test_arm` | 12.292 | geçti |
| `calistir_kanal_test_arm` | 10.256 | geçti |
| `calistir_kapi_butcesi` | 0.403 | geçti |
| `calistir_kapi_secici` | 0.751 | geçti |
| `calistir_kem_os_arm` | 18.410 | geçti |
| `calistir_kem_os_arm_ag` | 25.357 | geçti |
| `calistir_kem_os_dtb_arm` | 115.385 | geçti |
| `calistir_kemgu_os_arm` | 60.577 | geçti |
| `calistir_kernel_dizi_bare_metal` | 8.310 | geçti |
| `calistir_ls_test_arm` | 13.049 | geçti |
| `calistir_metin_test_arm` | 12.415 | geçti |
| `calistir_minifs_crud_test_arm` | 15.356 | geçti |
| `calistir_minifs_test_arm` | 15.315 | geçti |
| `calistir_ntp_test_arm` | 20.257 | geçti |
| `calistir_ping_sweep_test_arm` | 20.284 | geçti |
| `calistir_port_scan_test_arm` | 20.295 | geçti |
| `calistir_priority_test_arm` | 10.209 | geçti |
| `calistir_qemu_cekirdek` | 0.029 | geçti |
| `calistir_qemu_smoke` | 8.042 | geçti |
| `calistir_recon_shell2_test_arm` | 30.297 | geçti |
| `calistir_recon_shell_test_arm` | 30.293 | geçti |
| `calistir_rtc_test_arm` | 8.222 | geçti |
| `calistir_sched_test_arm` | 8.199 | geçti |
| `calistir_shell_script_test_arm` | 40.250 | geçti |
| `calistir_sil_test_arm` | 12.385 | geçti |
| `calistir_sleep_test_arm` | 10.218 | geçti |
| `calistir_smp4_test_arm` | 20.356 | geçti |
| `calistir_smp_atomic_test_arm` | 21.206 | geçti |
| `calistir_smp_barrier_test_arm` | 20.211 | geçti |
| `calistir_smp_compute_test_arm` | 20.283 | geçti |
| `calistir_smp_mcs_test_arm` | 20.291 | geçti |
| `calistir_smp_prodcons_test_arm` | 20.340 | geçti |
| `calistir_smp_queue_test_arm` | 20.213 | geçti |
| `calistir_smp_rwlock_test_arm` | 20.703 | geçti |
| `calistir_smp_seqlock_test_arm` | 20.293 | geçti |
| `calistir_smp_sort_test_arm` | 21.025 | geçti |
| `calistir_smp_test_arm` | 15.216 | geçti |
| `calistir_smp_ticket_test_arm` | 20.411 | geçti |
| `calistir_tcp_close_test_arm` | 20.283 | geçti |
| `calistir_tcp_connect_test_arm` | 20.313 | geçti |
| `calistir_tcp_test_arm` | 12.243 | geçti |
| `calistir_traceroute_test_arm` | 20.259 | geçti |
| `calistir_udp_test_arm` | 12.244 | geçti |
| `calistir_userspace_dhcp_test_arm` | 20.213 | geçti |
| `calistir_userspace_dns_test_arm` | 20.199 | geçti |
| `calistir_userspace_fiber_test_arm` | 10.196 | geçti |
| `calistir_userspace_http_test_arm` | 20.299 | geçti |
| `calistir_userspace_jmp_test_arm` | 15.202 | geçti |
| `calistir_userspace_malloc_test_arm` | 10.213 | geçti |
| `calistir_userspace_net_test_arm` | 12.221 | geçti |
| `calistir_userspace_ping_test_arm` | 12.234 | geçti |
| `calistir_userspace_post_test_arm` | 20.303 | geçti |
| `calistir_userspace_sched_test_arm` | 15.211 | geçti |
| `calistir_userspace_shm_test_arm` | 15.227 | geçti |
| `calistir_userspace_tcp_test_arm` | 20.295 | geçti |
| `calistir_userspace_test_arm` | 10.190 | geçti |
| `calistir_userspace_tftp_test_arm` | 20.247 | geçti |

## Bölüm 2 — GICv3

| Aynı OS imajıyla koşum | Seri ve bağımsız QMP ölçümü |
|---|---|
| TCG GICv2 | Bütün eski faz koşulları geçti. Konuk DTB v2, tek vCPU, 79 tık. |
| TCG GICv3 | Bütün eski faz koşulları geçti. GICR 0x080a0000, MPIDR afinite 0, WAKER uyanık, iki uçta Device L1 tanımlayıcısı 0x401, 73 tık. |
| KVM GICv3 ön denemesi | Son satıra ve zamanlayıcı kesmesine ulaştı. UART RX, SHELL ve SPAWN fazları HATA verdi. KVM regresyonunun kabulü açık. |

Dağıtıcı ve yeniden dağıtıcı adresleri konuk DTB’sinden geldi. TYPER.Last, VLPIS ve varsa redistributor-stride tarama adımını belirliyor. ICC sistem yazmaçlarının adlarını clang kabul etti. Spark'ta adres geri yazmalı bir MMIO store, FAR 0x080b0080 ve ESR 0x96000010 ile durdu. Aygıt adresini önce hesaplayıp doğal genişlikte tek erişim kullanınca KVM’de kesmeler çalıştı.

Üç ayrı bozuk imaj gerçek TCG GICv3 makinesinde sınandı. Her satır ayrı derleme ve ayrı çalıştırmadır.

| Değişiklik | Seri | Kâhin rc |
|---|---|---:|
| WAKER uyanmasını kaldır | GIC HATA, [5] TIMER TIK HATA | 1 |
| Sürümü v2’ye zorla | GIC v2, [5] TIMER TIK HATA | 1 |
| ICC_EOIR1_EL1 yazmasını atla | GIC v3, [5] TIMER TIK HATA. QMP ile 500 ms arayla kem_tik 1 → 1. | 1 |

GIC kapısı her iki koşumda konuk DTB adresini ve içeriğini, CPU sayısını ve kesme sayacını QMP ile okudu. Ağ kapısında C ve self-host imajlarının ikisi de TCP 1 MiB ve HTTP 1.048.459 bayt aktardı. Birleşik bare-metal paritesi 26/26, tip kontrolü 0 RED.
