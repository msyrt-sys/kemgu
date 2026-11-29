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

## Bölüm 3 — ARM yürütücüsü

İki hızlandırıcı ölçümü aynı kaynakla ve altı paralel make işiyle yapıldı. Süreler hedef tariflerinin toplam saniyesidir. Alt hedeflerin süreleri satıra iki kez eklenmedi. OS hedefi TCG’de iki GIC’yi, KVM seçildiğinde ayrıca gerçek KVM/GICv3 açılışını denetliyor. Ağ hedefi C ve self-host imajlarını seçilen hızlandırıcıyla çalıştırıyor.

| Hedef | TCG tabanı | TCG son | KVM son | KVM sonucu |
|---|---:|---:|---:|---|
| `calistir_capstone_arm` | 8.206 | 0.953 | 0.821 | geçti |
| `calistir_crashfs_test_arm` | 15.353 | 1.059 | 1.368 | geçti |
| `calistir_dhcp_lease_test_arm` | 15.282 | 0.959 | 1.164 | geçti |
| `calistir_dhcp_test_arm` | 12.264 | 0.885 | 1.066 | geçti |
| `calistir_diag_heap_yaz_arm` | 10.260 | 0.588 | 0.548 | geçti |
| `calistir_dns_ptr_test_arm` | 12.253 | 0.927 | 1.092 | geçti |
| `calistir_dns_resolver_test_arm` | 12.231 | 0.894 | 1.093 | geçti |
| `calistir_dns_test_arm` | 12.258 | 0.997 | 1.064 | geçti |
| `calistir_dosya_test_arm` | 13.624 | 0.905 | 1.091 | geçti |
| `calistir_fs_journal_test_arm` | 12.263 | 0.993 | 1.141 | geçti |
| `calistir_geri_al_test_arm` | 12.722 | 1.062 | 1.264 | geçti |
| `calistir_guvenlik_bombardiman_test_arm` | 12.204 | 0.628 | 0.991 | geçti |
| `calistir_guvenlik_kalici_test_arm` | 12.205 | 0.704 | 1.076 | geçti |
| `calistir_guvenlik_oku_test_arm` | 12.214 | 0.870 | 0.959 | geçti |
| `calistir_guvenlik_spawn_test_arm` | 12.193 | 0.919 | 0.978 | geçti |
| `calistir_guvenlik_test_arm` | 12.209 | 0.945 | 0.884 | geçti |
| `calistir_http_get_test_arm` | 20.360 | 1.112 | 1.279 | geçti |
| `calistir_kalici_test_arm` | 24.240 | 1.418 | 1.560 | geçti |
| `calistir_kanal_ipc_test_arm` | 12.292 | 0.834 | 1.033 | geçti |
| `calistir_kanal_test_arm` | 10.256 | 1.121 | 1.059 | geçti |
| `calistir_kem_os_arm` | 18.410 | 11.336 | 16.403 | geçti |
| `calistir_kem_os_arm_ag` | 25.357 | 26.569 | 26.939 | geçti |
| `calistir_kem_os_dtb_arm` | 115.385 | 5.627 | 6.773 | geçti |
| `calistir_kernel_dizi_bare_metal` | 8.310 | 0.576 | 0.644 | geçti |
| `calistir_ls_test_arm` | 13.049 | 0.774 | 1.106 | geçti |
| `calistir_metin_test_arm` | 12.415 | 0.814 | 1.108 | geçti |
| `calistir_minifs_crud_test_arm` | 15.356 | 1.016 | 1.293 | geçti |
| `calistir_minifs_test_arm` | 15.315 | 0.991 | 1.234 | geçti |
| `calistir_ntp_test_arm` | 20.257 | 0.941 | 1.161 | geçti |
| `calistir_priority_test_arm` | 10.209 | 1.049 | 0.868 | geçti |
| `calistir_qemu_cekirdek` | 0.029 | 0.030 | 0.066 | geçti |
| `calistir_qemu_smoke` | 8.042 | 0.339 | 0.298 | geçti |
| `calistir_rtc_test_arm` | 8.222 | 0.879 | 1.061 | geçti |
| `calistir_sched_test_arm` | 8.199 | 0.781 | 0.817 | geçti |
| `calistir_shell_script_test_arm` | 40.250 | 3.838 | 24.828 | geçti |
| `calistir_sil_test_arm` | 12.385 | 0.937 | 1.124 | geçti |
| `calistir_sleep_test_arm` | 10.218 | 0.931 | 0.963 | geçti |
| `calistir_smp4_test_arm` | 20.356 | 0.504 | 0.693 | geçti |
| `calistir_smp_atomic_test_arm` | 21.206 | 0.476 | 0.536 | geçti |
| `calistir_smp_barrier_test_arm` | 20.211 | 0.470 | 0.574 | geçti |
| `calistir_smp_compute_test_arm` | 20.283 | 0.483 | 0.547 | geçti |
| `calistir_smp_mcs_test_arm` | 20.291 | 0.502 | 20.359 | kırmızı |
| `calistir_smp_prodcons_test_arm` | 20.340 | 0.490 | 0.608 | geçti |
| `calistir_smp_queue_test_arm` | 20.213 | 0.493 | 0.565 | geçti |
| `calistir_smp_rwlock_test_arm` | 20.703 | 0.479 | 0.611 | geçti |
| `calistir_smp_seqlock_test_arm` | 20.293 | 0.582 | 0.701 | geçti |
| `calistir_smp_sort_test_arm` | 21.025 | 0.632 | 0.793 | geçti |
| `calistir_smp_test_arm` | 15.216 | 0.527 | 0.547 | geçti |
| `calistir_smp_ticket_test_arm` | 20.411 | 0.546 | 0.608 | geçti |
| `calistir_tcp_close_test_arm` | 20.283 | 1.059 | 1.319 | geçti |
| `calistir_tcp_connect_test_arm` | 20.313 | 1.177 | 1.087 | geçti |
| `calistir_tcp_test_arm` | 12.243 | 0.981 | 1.090 | geçti |
| `calistir_traceroute_test_arm` | 20.259 | 0.874 | 0.995 | geçti |
| `calistir_udp_test_arm` | 12.244 | 0.920 | 0.977 | geçti |
| `calistir_userspace_dhcp_test_arm` | 20.213 | 0.896 | 0.980 | geçti |
| `calistir_userspace_dns_test_arm` | 20.199 | 0.895 | 1.100 | geçti |
| `calistir_userspace_fiber_test_arm` | 10.196 | 0.702 | 0.799 | geçti |
| `calistir_userspace_http_test_arm` | 20.299 | 1.189 | 1.422 | geçti |
| `calistir_userspace_jmp_test_arm` | 15.202 | 0.935 | 0.868 | geçti |
| `calistir_userspace_malloc_test_arm` | 10.213 | 0.822 | 0.994 | geçti |
| `calistir_userspace_net_test_arm` | 12.221 | 0.748 | 0.885 | geçti |
| `calistir_userspace_ping_test_arm` | 12.234 | 0.872 | 1.212 | geçti |
| `calistir_userspace_post_test_arm` | 20.303 | 1.167 | 1.328 | geçti |
| `calistir_userspace_sched_test_arm` | 15.211 | 0.847 | 0.947 | geçti |
| `calistir_userspace_shm_test_arm` | 15.227 | 0.843 | 0.875 | geçti |
| `calistir_userspace_tcp_test_arm` | 20.295 | 1.008 | 1.283 | geçti |
| `calistir_userspace_test_arm` | 10.190 | 0.906 | 0.803 | geçti |
| `calistir_userspace_tftp_test_arm` | 20.247 | 0.963 | 1.194 | geçti |

69 eski süreli çağrı merkezi yürütücüye, OS çağrısı QMP matrisine taşındı. Ağ kâhini de aynı hızlandırıcı seçimini kullanıyor. ARM ELF dumanında başlatıcının X0’dan kaydettiği DTB adresi iki makinede de sıfırdı. Kesme kullanan C örneklerine aynı GIC nesnesi bağlandı ve ham imaj girişinden firmware DTB’si verildi. C kaynakları değişmedi. TTBR güncellemesinden önce DSB ISHST, yazımdan sonra ISB, ardından TLBI VMALLE1IS + DSB ISH + ISB ile C shared-memory ve OS adres alanı kapıları geçti.

Yanlış bitiş ifadesi gerçek TCG dumanında, seri dosyası 42 içerdiği halde 0,8 saniyede rc=1 verdi. Ayrı Linux bağlama ad alanında /dev boşken zorunlu KVM açık hata ve rc=1 verdi. Üç görev denetimini etkileyen dört bitiş beklemesi fiziksel süreye bağlandı. KVM’de 12 ardışık OS açılışında bütün fazlar tamamlandı.

KVM MCS örneği aralıklı kırmızı. Bir koşumda her iki çekirdek 5.000 iş yaptı. Bir diğerinde QMP sayacı 1 ve 4 saniyede 9.875’te kaldı. Uzun tanı koşumunda konuk kendisi `SMP MCS FAIL sayac=9875`, çekirdek başına 5.000 ve 4.874 iş bildirdi. Yalnız zaman aşımı sınırını artırmak sonucu düzeltmiyor. Kilidin kendisi test/bare_metal/smp_mcs_arm.c içinde ve §4 düzenleme sınırının dışında.

Etkin ağ keşfi veya pentest kabuğu çalıştıran altı hedef eski TCG tarifinde kaldı (ARP taraması, port taraması, ping taraması, iki keşif kabuğu ve birleşik pentest kabuğu). Bu altı hedef için yeni KVM kabulü yok.

### İkinci taban tam takımı

Aynı taban kaynakları kullanıldı, ARM değişiklikleri koşumdan sonra çalışma ağacına alındı.

```text
=== ZAMAN RAPORU: duvar saati 32 dk 09 sn · 192 kapı · kapı toplamı 5 sa 05 dk 01 sn · derleme/diğer 00 dk 00 sn ===
       12 dk 09 sn  %37.8  calistir_bm_x86_ag_saglamlik_self_aktarim  ⚠ BÜTÇE (728.899 sn > 600 sn)
       10 dk 24 sn  %32.3  calistir_bm_x86_ekran_fare
       10 dk 12 sn  %31.7  calistir_bm_x86_dosyalar  🔴
       09 dk 24 sn  %29.2  calistir_bm_x86_ag_saglamlik_c_aktarim
       08 dk 33 sn  %26.6  calistir_bm_x86_kaynak_cocuk
       08 dk 06 sn  %25.2  calistir_bm_x86_ps2_irq_self
       07 dk 49 sn  %24.3  calistir_bm_x86_v1_tam
       07 dk 07 sn  %22.1  calistir_bm_x86_tftp_teshis
       06 dk 51 sn  %21.3  calistir_bm_x86_v1_kesinti
       06 dk 43 sn  %20.9  calistir_codegen_bootstrap
       06 dk 41 sn  %20.8  calistir_self_driver  ⚠ BÜTÇE (401.112 sn > 317 sn)
       06 dk 40 sn  %20.8  calistir_bm_x86_uefi_kabuk
       06 dk 36 sn  %20.5  calistir_bm_x86_kabuk14_1
       06 dk 30 sn  %20.2  calistir_bm_x86_ps2_irq_c
       06 dk 11 sn  %19.2  calistir_kem_os_pc_matris_gpt  🔴
       05 dk 17 sn  %16.5  calistir_cekirdek_onbellek  ⚠ BÜTÇE (317.356 sn > 138 sn)
       04 dk 06 sn  %12.8  calistir_bm_x86_kaynak_editor  🔴
       03 dk 05 sn  % 9.6  calistir_asan_denetim  ⚠ BÜTÇE (185.392 sn > 83 sn)
       02 dk 00 sn  % 6.2  calistir_codegen_diff  ⚠ BÜTÇE (120.325 sn > 60 sn)
       01 dk 54 sn  % 5.9  calistir_bm_x86_disk_hata  ⚠ BÜTÇE (113.867 sn > 102 sn)
       01 dk 36 sn  % 5.0  calistir_bm_x86_pci16  ⚠ BÜTÇE (96.268 sn > 84 sn)
       01 dk 33 sn  % 4.8  calistir_bm_x86_program15  ⚠ BÜTÇE (92.656 sn > 91 sn)
       01 dk 29 sn  % 4.6  calistir_bm_x86_acilis_suresi  ⚠ BÜTÇE (88.507 sn > 77 sn)
       01 dk 20 sn  % 4.2  calistir_llvm_test  ⚠ BÜTÇE (80.374 sn > 60 sn)
       01 dk 11 sn  % 3.7  calistir_bm_x86_uefi  ⚠ BÜTÇE (71.358 sn > 65 sn)
       00 dk 22 sn  % 1.2  calistir_gorev_rho  bütçe yok
  başarısız: calistir_bm_x86_dosyalar calistir_bm_x86_kaynak_editor calistir_kem_os_pc_matris_gpt
  disk: build 5.1G · boş 215 GiB
Disk build: önce 978624512 B, sonra 5446316032 B, büyüme +4467691520 B
Geçici dizin: önce 0, sonra 7, yeni 7
  yeni: build/surec.BIdJnR
  yeni: build/surec.ba3Evf
  yeni: build/surec.tYgtV4
  yeni: build/surec.vgu5AQ
  yeni: build/surec_gunluk.QV4nIz
  yeni: build/surec_gunluk.ZHSHo6
  yeni: build/surec_gunluk.lv3Zek
```

## Bölüm 4 — KVM kapıları ve tam takım

Tek çekirdek duman, KEM-OS ve ARM ağ kapıları gerçek KVM ile çalıştı. Seri ve QMP kullanan yürütücüler süreç kapanış kodunu ve geçen süreyi aynı yerden bildiriyor. Ayrı doğrulamada kendiliğinden rc=7 ile kapanan süreç hata olarak döndü. TCP/HTTP yükleri iki derleyicide host verisiyle eşleşti. Özel DTB kapısında kartın gerçek kesme denetleyicisi ile örneğin hücre ve ranges özellikleri birlikte kullanıldı.

Bölüm 3 tablosunda üç koşumun hepsinde geçen aynı 67 hedefin tarif toplamları eski TCG 1.134,15 sn, yeni TCG 99,69 sn ve KVM 135,16 sn. OS tarifinin KVM değeri, iki TCG denetimini de içeriyor. Bütçe hesabında geçen ölçümlerin en büyüğünün 1,5 katı yukarı yuvarlandı, 60 sn alt sınırı korundu. En az üç başarılı ölçüm arandı. MCS’nin KVM’de başarısız örneği açık kaldı.

Eski ve yeni koşumdaki SMP MCS ELF SHA256 değeri `1736220dd611b873aa7259c9b9f5658f0dbc36631423ef7e068a05a7b591de6d`. QMP’nin duraklama gözlemi ve konuğun döngü sonunda verdiği sayaç Bölüm 3’te. Normal test koşumu hata üretti. İzinli C düzeltmesi yalnız smp_queue_arm.c hazır bayrağına ait.

KVM sürüm seçimi sabotajı izole ölçüm kopyasında yalnız KVM imajında uygulandı. Tam takımın ARM kapısı gerçek v3 donanımı üzerinde `GIC v2` ve `[5] TIMER TIK HATA` verdi, kalem kırmızı oldu. Ön denemede aynı bozuk imaj tek başına da rc=1 verdi.

Tam takımda 20 bin satırlık C bootstrap derleme örneği 0,4012 sn ile mevcut 0,39 sn eşiğini aştı. Aynı kaynakla bağımsız hedef 0,2907 sn ölçtü ve rc=0 verdi. Derleyici, korpus ve eşik dosyaları iki koşumda da aynıydı.

KVM tam ölçümü `3f5aa9f9` üzerinde rc=2. İlk taban 30:35, ikinci taban 32:09. İkinci tabanda üretim dosyaları koşum süresince eski sürümdeyken Git dizini Bölüm 2 commit’ine ilerledi. Birincil karşılaştırma ilk tabanla yapıldı.

```text
=== ZAMAN RAPORU: duvar saati 28 dk 33 sn · 192 kapı · kapı toplamı 4 sa 25 dk 03 sn · derleme/diğer 00 dk 00 sn ===
       11 dk 16 sn  %39.5  calistir_bm_x86_acilis_suresi  ⚠ BÜTÇE (676.079 sn > 77 sn)
       08 dk 28 sn  %29.7  calistir_bm_x86_ekran_fare
       07 dk 52 sn  %27.5  calistir_bm_x86_dosyalar
       07 dk 35 sn  %26.6  calistir_bm_x86_ag_saglamlik_self_aktarim
       07 dk 08 sn  %25.0  calistir_bm_x86_ps2_irq_self
       06 dk 26 sn  %22.5  calistir_bm_x86_tftp_teshis
       06 dk 08 sn  %21.5  calistir_kem_os_pc_matris_gpt
       06 dk 03 sn  %21.2  calistir_kem_os_pc_matris_mbr
       05 dk 51 sn  %20.5  calistir_bm_x86_v1_tam
       05 dk 47 sn  %20.2  calistir_bm_x86_kaynak_editor
       05 dk 43 sn  %20.0  calistir_bm_x86_cok_surec_cocuk
       05 dk 37 sn  %19.6  calistir_bm_x86_kaynak_cocuk
       05 dk 26 sn  %19.0  calistir_bm_x86_ps2_irq_c
       05 dk 16 sn  %18.5  calistir_bm_x86_apic
       05 dk 11 sn  %18.1  calistir_bm_x86_tcp_kayip
       03 dk 01 sn  %10.6  calistir_cekirdek_onbellek  ⚠ BÜTÇE (181.117 sn > 138 sn)
       01 dk 44 sn  % 6.1  calistir_bm_x86_disk_hata  ⚠ BÜTÇE (104.473 sn > 102 sn)
       01 dk 42 sn  % 6.0  calistir_asan_denetim  ⚠ BÜTÇE (101.953 sn > 83 sn)
       01 dk 35 sn  % 5.5  calistir_bm_x86_pci16  ⚠ BÜTÇE (94.568 sn > 84 sn)
       01 dk 29 sn  % 5.2  calistir_codegen_diff  ⚠ BÜTÇE (89.073 sn > 60 sn)
       00 dk 20 sn  % 1.1  calistir_gorev_rho  bütçe yok
       00 dk 11 sn  % 0.6  calistir_derleme_olcum  🔴
  başarısız: calistir_derleme_olcum
  disk: build 5.5G · boş 214 GiB
Disk build: önce 5446688768 B, sonra 5804302336 B, büyüme +357613568 B
Geçici dizin: önce 0, sonra 1, yeni 1
  yeni: build/derleme-olcum.o3nMjc
```

## Bölüm 5 — Hazır bayrağı ve olayla bekleme

İlk işe sahip olma bayrağını iki çekirdek de kendi satırında release ile yayımlıyor. Diğer çekirdek bu yayını acquire ile gözleyene kadar ikinci iş alınmıyor. AP başlangıç ve ilk iş beklemelerinin üst sınırı sanal sayacın iki saniyesi. Her açılışta host iki ayrı seri sayacı, 40 işin tamamını ve karelerin toplamını (20540) kontrol etti.

| İki vCPU'lu QEMU | İmaj | Açılış | OK | KISMI | Yanlış hesap | Hata |
|---|---|---:|---:|---:|---:|---:|
| TCG v2 | hazır beklemeli | 100 | 100 | 0 | 0 | 0 |
| KVM v3 | hazır beklemeli | 100 | 100 | 0 | 0 | 0 |
| KVM v3 | iki bekleme çıkarıldı | 100 | 100 | 0 | 0 | 0 |
| KVM v3, QEMU için tek host CPU | hazır beklemeli | 100 | 100 | 0 | 0 | 0 |
| KVM v3, QEMU için tek host CPU | iki bekleme çıkarıldı | 100 | 23 | 77 | 0 | 0 |

İlk sabotaj serbest host yerleşiminde sessiz kaldı. Aynı iki ELF, aynı QEMU seçenekleri ve aynı 100 açılış, her iki vCPU'nun da host CPU 8'i paylaşacağı şekilde tekrarlandı (`taskset -c 8 python3 tests/qemu/arm_kuyruk_kahin.py ELF --hiz kvm --tur 100`). Sabotajlı imajda 77 açılışta tek çekirdek bütün işleri bitirdi, kâhin rc=1 verdi. Normal imajda serbest KVM yerleşiminde çekirdek başına gözlenen en küçük iş sayıları 17 ve 17, tek host CPU koşulunda 7 ve 1. Bu deney iş sayısındaki dengesizliği ölçüyor. Her yerleşimde iki imaj aynı derleme ve bağlama seçeneklerini kullandı. Her iki hazır bayrağının yayımlanması ve bütün `dc civac`, `dc ivac`, `dsb sy` komutları sabotajlı imajda da korundu.

ARM BSP görev ve sistem çağrısı deneyleri, gereken gözlemi alınca çıkıyor. Eksik olay için CNTVCT/CNTFRQ iki saniye sınırı getiriyor. EL0 join, çocuk sonlanana kadar mevcut 14 numaralı çağrıyı kullanıyor. BSP bu görevin tamamlanmasını aynı iki saniyelik süre sınırı ile denetliyor. Komut sayarak bekleyen ortak x86 testi kendi yolunda. Canlı ARM betik kapısı artık her komutu UART'ta gerçek `SCRIPT> ` istemini gördüğünde veriyor, iki ayrı `42` sonuç satırını sayıyor. Dört iş komutunun ardından sekiz boş satır, konuğun kendi 12 komutluk üst sınırına ulaşmasını sağlıyor.

Sabotajı yinelemek için `smp_queue_arm.c` kopyasında `main` içindeki `hazir_bekle(&cekirdek1_basladi)` koşullu beklemesini ve `kuyrugu_isle` içindeki `hazir_bekle(es_hazir)` beklemesini çıkar. `make -n calistir_smp_queue_test_arm` çıktısındaki derleyici ve bağlayıcı seçenekleriyle ayrı bir ELF üret. ELF'yi önce serbest yerleşimle, sonra aynı ana makine CPU'suna bağlı temiz ELF ile eş koşullarda karşılaştır. Tek CPU'lu deneyde de konuk `-smp 2` ile açıldı.

SMP örneğindeki altı önbellek/bariyer komut satırı önceki commit ile birebir karşılaştırıldı. UART betiği TCG’de 0,570 sn, KVM’de 0,599 sn sürdü. İlk tip kontrol ve üçlü bare-metal karşılaştırması geçti. ARM önkesme testi için çağrı adı da denetleniyordu. Denetimi yeni ARM girişine yönelttikten sonra çekirdek, ağ, kapı seçici, bütçe ve köprü birlikte rc=0 döndü.

Ara regresyonun ölçüm raporu

```text
=== ZAMAN RAPORU: duvar saati 25 dk 33 sn · 192 kapı · kapı toplamı 4 sa 00 dk 57 sn · derleme/diğer 00 dk 00 sn ===
       07 dk 50 sn  %30.7  calistir_bm_x86_ekran_fare
       07 dk 10 sn  %28.0  calistir_bm_x86_dosyalar
       06 dk 55 sn  %27.1  calistir_bm_x86_ps2_irq_self
       06 dk 31 sn  %25.5  calistir_bm_x86_ag_saglamlik_self_aktarim
       06 dk 26 sn  %25.2  calistir_bm_x86_tftp_teshis
       05 dk 48 sn  %22.7  calistir_kem_os_pc_matris_gpt
       05 dk 43 sn  %22.4  calistir_kem_os_pc_matris_mbr
       05 dk 39 sn  %22.1  calistir_bm_x86_v1_tam
       05 dk 26 sn  %21.3  calistir_bm_x86_kaynak_editor
       05 dk 24 sn  %21.1  calistir_bm_x86_cok_surec_cocuk
       05 dk 23 sn  %21.1  calistir_bm_x86_tcp_kayip
       05 dk 22 sn  %21.0  calistir_bm_x86_ps2_irq_c
       05 dk 19 sn  %20.8  calistir_bm_x86_kaynak_cocuk
       05 dk 00 sn  %19.6  calistir_bm_x86_apic
       04 dk 56 sn  %19.3  calistir_bm_x86_v1_kesinti
       03 dk 08 sn  %12.3  calistir_cekirdek_onbellek  ⚠ BÜTÇE (188.017 sn > 138 sn)
       01 dk 40 sn  % 6.5  calistir_asan_denetim  ⚠ BÜTÇE (99.779 sn > 83 sn)
       01 dk 27 sn  % 5.7  calistir_bm_x86_pci16  ⚠ BÜTÇE (87.230 sn > 84 sn)
       01 dk 26 sn  % 5.6  calistir_codegen_diff  ⚠ BÜTÇE (85.651 sn > 60 sn)
       01 dk 22 sn  % 5.4  calistir_bm_x86_acilis_suresi  ⚠ BÜTÇE (82.143 sn > 77 sn)
       00 dk 18 sn  % 1.2  calistir_gorev_rho  bütçe yok
       00 dk 10 sn  % 0.7  calistir_derleme_olcum  🔴
  başarısız: calistir_derleme_olcum
  disk: build 5.7G · boş 215 GiB
Disk build: önce 6040633344 B, sonra 6085947392 B, büyüme +45314048 B
Geçici dizin: önce 0, sonra 1, yeni 1
  yeni: build/derleme-olcum.SE8h4H
```
25 dk 33 sn ve 192 kapı. Tek kırmızı, aynı 20 bin satırlık girdi için derleyici süre sınırıydı (takımda 0,397 sn > 0,39 sn). Bağımsız tekrarda 0,2483 sn ve rc=0. ARM çekirdek ve ağ kapıları takım içinde de geçti.

## Bölüm 6 — Önyükleme seviyesi ve CNTV oranı

Aynı duman ELF’sinde QMP, CPU daha serbest bırakılmadan ve UART’tan 42 alındıktan sonra PSTATE seviyesini okudu. Standart TCG v2/v3 ve KVM v3 EL1h, sanallaştırma uzantısı açılan TCG v3 EL2h verdi. Birincil başlangıç kodunun iki dalı da çalıştı. Ek olarak tam OS imajı açık EL2 ile denendi. BOOT, heap, MMIO ve MMU FAULT işaretlerinden sonra istisna verdi (ESR 0x96000010). Olağan OS önyüklemesi ve EL0 görevleri EL1 için tasarlanmış; EL2 ile tam OS bu deneyde doğrulanamadı.

Ölçüm imajı üretim başlangıcını, GIC sürücüsünü, MMU ve IRQ yolunu kullanıyor. Elli kesmeyi CNTVCT ile ölçüp seri hatta frekans, geçen sayaç birimi ve kesme sayısını yazdırıyor. Host değerleri QMP belleğinden eşleştiriyor, ardından farklı 50 kesme boyunca host monotonik saatiyle yeniden ölçüyor. Başarı aralığı 100 Hz hedefinin %25 çevresi. Aşağıdaki ilk iki tekrar ve bölüm kapısı ile işletim sistemi yükünün etkisi de görülebilir.

```text
olc1
CNTV frekans=62500000 aralık=625000 seri/QMP=98.11 Hz host/QMP=99.31 Hz (50, 50 kesme)
CNTV frekans=62500000 aralık=625000 seri/QMP=98.80 Hz host/QMP=98.64 Hz (50, 50 kesme)
CNTV frekans=1000000000 aralık=10000000 seri/QMP=99.99 Hz host/QMP=99.78 Hz (50, 50 kesme)
olc2
CNTV frekans=62500000 aralık=625000 seri/QMP=98.55 Hz host/QMP=98.72 Hz (50, 50 kesme)
CNTV frekans=62500000 aralık=625000 seri/QMP=98.54 Hz host/QMP=99.29 Hz (50, 51 kesme)
CNTV frekans=1000000000 aralık=10000000 seri/QMP=99.99 Hz host/QMP=99.81 Hz (50, 50 kesme)
kapi
CNTV frekans=62500000 aralık=625000 seri/QMP=98.97 Hz host/QMP=97.76 Hz (50, 50 kesme)
CNTV frekans=62500000 aralık=625000 seri/QMP=98.99 Hz host/QMP=97.93 Hz (50, 50 kesme)
CNTV frekans=1000000000 aralık=10000000 seri/QMP=99.99 Hz host/QMP=101.47 Hz (50, 51 kesme)
sabotaj
CNTV frekans=62500000 aralık=625000 seri/QMP=98.07 Hz host/QMP=98.69 Hz (50, 50 kesme)
CNTV frekans=1000000000 aralık=625000 seri/QMP=1598.07 Hz host/QMP=1597.91 Hz (50, 56 kesme)
```

Sabit 62,5 MHz / 100 aralığı TCG’de geçerken KVM’de seri/QMP ve host/QMP yaklaşık 1598 Hz ölçtü, gerçek kapı rc=1. İlk tanı koşumunda optimize edilmiş bir iç sembolün ham genişliği aralığı yanlış gösteriyordu. Konuğun gerçek aralık değerini açık, sekiz baytlık bir gözlem yuvasına yazmasıyla her iki ölçüm tekrarlandı. Kırmızı kararı bağımsız iki hız hesabından geliyor. Çekirdek, ağ, bütçe, seçici ve köprü rc=0.

## Bölüm 7 — D-490, temiz ve NOP imajları

| KVM v3 | vCPU | Açılış | İki çekirdek iş aldı | Yanlış toplam |
|---|---:|---:|---:|---:|
| temiz | 2 | 100 | 100 | 0 |
| temiz | 4 | 100 | 100 | 0 |
| nop | 2 | 100 | 100 | 0 |
| nop | 4 | 100 | 100 | 0 |

Her açılışta 40 iş ve 20540 toplamı seri hat üzerinden bağımsız olarak doğrulandı. Örnek yalnız bir AP başlatıyor. Dört vCPU’lu hücrede de iki işçi çalıştı. Deneydeki tek kod farkı, temizleme ve geçersizleme yardımcılarındaki iki DC komutu ile onlara eşlik eden iki DSB yerine NOP bağlanmasıydı. Hazır bayrakları, atomik kilitler ve diğer DSB komutları aynı kaldı.

ID_AA64MMFR2_EL1, KVM konuğunda EL1’den `0x1221011110001011` (FWB=1), Cortex-A72 TCG konuğunda `0x0` verdi. Ana makinenin Linux EL0 arayüzünden okunan değer `0x0000000100000000`. Linux kullanıcı alanına seçilmiş alanları gösterir. FWB[43:40] donanım desteğini bildirir. Bu deneyde hipervizörün kullandığı HCR_EL2.FWB değeri ölçülmedi. [Arm yazmaç tanımı](https://support.arm.com/documentation/ddi0601/2021-06/AArch64-Registers/ID-AA64MMFR2-EL1--AArch64-Memory-Model-Feature-Register-2?lang=en) · [Linux kullanıcı alanı görünümü](https://www.kernel.org/doc/html/v5.4/arm64/cpu-feature-registers.html)

KVM’in ikinci aşama bellek nitelikleri, MMU’su açık ve kapalı çekirdekler arasındaki önbelleklenebilirlik farkını maskelemiş olabilir. 400 sanal açılışın sonucu bu olasılıkla tutarlı. Bariyerlerin fiziksel karttaki etkisi açık; D-490’ın kapanması için aşağıdaki kart ölçümü gerekiyor.

ELF SHA-256 değerleri

```text
temiz e1d483b10f7034c7f24617d748cdc82b8e38db0cb83bbb45ad83161ece25cacd
nop 325a07189ba32a1346ee9ba878f28a1e2e872e8f902063cb07ddb367295030ed
```

Üretim C dosyası bölüm 6 ile aynı. Yeni bir zayıf bellek kapısı eklenmedi.

## Bölüm 8 — PSCI ve çekirdek kayıtları

BSP doğrudan /cpus çocuklarının durumunu, reg hücrelerini, AP enable-method değerini, PSCI düğümünü ve çağrı yöntemini okuyor. İlk kaydı MPIDR ile seçiyor. Yığınlar ve kayıtlar ham heap’ten CPU sayısına göre tek tahsisle alınıyor. AP girişinde ilk yığın kullanımı öncesinde BSP yığınıyla çakışma denetleniyor. MAIR, TCR ve TTBR0 ile BSP öteleme düzeni etkinleştiriliyor. FP, VBAR ve TPIDR yerel. Başlangıç kayıtlarının ilk önbellek satırı, MMU’su henüz kapalı AP için PoC’ye temizleniyor. Kayıt yayınları STLR/LDAR kullanıyor. AP üzerinde bölge oluşturulmuyor.

QMP topolojisi, doğrudan konuk DTB’si, gözlenen yazmaç ve yığın değerleri ile seri kimlikleri her hücrede eşleşti. Aşağıdaki süre CPU_ON çağrısından çevrimiçi yayını BSP tarafından görülene kadardır.

```text
ARM SMP tcg v2 n=1 DTB/QMP/seri eşleşti, AP yığınları=[] CPU_ON µs=[]
ARM SMP tcg v2 n=2 DTB/QMP/seri eşleşti, AP yığınları=['0x400ef3c0'] CPU_ON µs=[1642]
ARM SMP tcg v2 n=4 DTB/QMP/seri eşleşti, AP yığınları=['0x400ef5c0', '0x400f35c0', '0x400f75c0'] CPU_ON µs=[1361, 211, 198]
ARM SMP tcg v2 n=8 DTB/QMP/seri eşleşti, AP yığınları=['0x401afd40', '0x401b3d40', '0x401b7d40', '0x401bbd40', '0x401bfd40', '0x401c3d40', '0x401c7d40'] CPU_ON µs=[1710, 573, 383, 267, 364, 645, 560]
ARM SMP tcg v3 n=1 DTB/QMP/seri eşleşti, AP yığınları=[] CPU_ON µs=[]
ARM SMP tcg v3 n=2 DTB/QMP/seri eşleşti, AP yığınları=['0x400ef3c0'] CPU_ON µs=[2258]
ARM SMP tcg v3 n=4 DTB/QMP/seri eşleşti, AP yığınları=['0x400ef5c0', '0x400f35c0', '0x400f75c0'] CPU_ON µs=[1627, 253, 373]
ARM SMP tcg v3 n=8 DTB/QMP/seri eşleşti, AP yığınları=['0x401afd40', '0x401b3d40', '0x401b7d40', '0x401bbd40', '0x401bfd40', '0x401c3d40', '0x401c7d40'] CPU_ON µs=[1654, 252, 148, 206, 105, 193, 205]
ARM SMP kvm v3 n=1 DTB/QMP/seri eşleşti, AP yığınları=[] CPU_ON µs=[]
ARM SMP kvm v3 n=2 DTB/QMP/seri eşleşti, AP yığınları=['0x400ef3c0'] CPU_ON µs=[212]
ARM SMP kvm v3 n=4 DTB/QMP/seri eşleşti, AP yığınları=['0x400ef5c0', '0x400f35c0', '0x400f75c0'] CPU_ON µs=[75, 197, 180]
ARM SMP kvm v3 n=8 DTB/QMP/seri eşleşti, AP yığınları=['0x401afd40', '0x401b3d40', '0x401b7d40', '0x401bbd40', '0x401bfd40', '0x401c3d40', '0x401c7d40'] CPU_ON µs=[141, 158, 142, 190, 125, 52, 164]
```

Yığın sabotajında AP için gerçekten BSP yığın adresi verildi. İkincil giriş aralık denetimi SP kurulmadan bu başlangıcı durdurdu. İkinci deneyde var olmayan bir CPU afinitesine CPU_ON gönderildi ve dönüş kodu atlandı. Çevrimiçi yayını gerçekleşmedi, süre sınırı ve host kâhini bunu yakaladı. İki ayrı ELF de gerçek KVM’de rc=1.

```text
AP için önerilen 0x400cb0c0 BSP tepesi 0x400cb0c0 online 0 CPU_ON 0
AP çevrimiçi= 0 CPU_ON ret= -2
```

Tek vCPU GICv2/TCG üç tekrarda bölüm 1 ile aynı heap’i verdi: bump 918624, henüz kullanılmayan 15858592 bayt, 24 serbest blokta 787392 bayt. ARM’de bu sürümde çerçeve serbest listesi bulunmuyor. Tek CPU’da yeni çevrimiçi satırı yok. Önceki bütün sıralı faz ve GIC satırları aynıdır. Tüm ham UART akışında çalışma hızına bağlı yinelenen boş satırların ve eski izolasyon tanısının sayısı değişti; bayt düzeyinde eşitlik iddiası yok.

## Bölüm 9 — Çekirdek başına PPI 27

BSP her MPIDR için DTB ve GICR_TYPER’dan yeniden dağıtıcıyı buluyor. İlgili AP kendi WAKER, IGROUPR, PPI ve sistem yazmaçlarını kuruyor. V2’de her çekirdek kendi bankalı GICC ve ISENABLER0 kayıtlarını kullanıyor. CNTV aralığı yerel CNTFRQ/100. Bir tık sayacının tek yazarı yerel IRQ. STLR/LDAR ile BSP bunu gözleyebiliyor. Tek CPU mevcut küresel sayacı kullanıyor. BSP dışındaki CPU’lar eski tek CPU önkesme tablosuna girmiyor.

BSP en az 25 yerel kesmeyi örnekliyor. Host seri sonuçlarını aynı anlık QMP RAM kayıtlarıyla karşılaştırıp sonraki 50 kesmeyi kendi monotonik saatiyle ölçüyor. Tek CPU’nun seri ve QMP oranı ayrıca Bölüm 6 kapısında ölçülüyor.

```text
ARM PPI tcg v2 n=1 seri/QMP=[] host/QMP=[97.2] Hz
ARM PPI tcg v2 n=2 seri/QMP=[99.1, 99.1] host/QMP=[97.9, 97.9] Hz
ARM PPI tcg v2 n=4 seri/QMP=[99.1, 99.1, 99.1, 99.1] host/QMP=[98.7, 98.7, 98.7, 98.7] Hz
ARM PPI tcg v2 n=8 seri/QMP=[99.6, 99.6, 99.6, 99.6, 99.6, 99.6, 99.6, 99.6] host/QMP=[97.9, 99.8, 99.8, 99.8, 99.8, 99.8, 99.8, 99.8] Hz
ARM PPI tcg v3 n=1 seri/QMP=[] host/QMP=[97.4] Hz
ARM PPI tcg v3 n=2 seri/QMP=[97.3, 97.3] host/QMP=[99.7, 97.8] Hz
ARM PPI tcg v3 n=4 seri/QMP=[98.3, 98.3, 98.3, 98.3] host/QMP=[99.4, 99.4, 99.4, 99.4] Hz
ARM PPI tcg v3 n=8 seri/QMP=[99.3, 99.3, 99.3, 99.3, 99.3, 99.3, 99.3, 99.3] host/QMP=[98.5, 98.5, 98.5, 98.5, 98.5, 98.5, 98.5, 98.5] Hz
ARM PPI kvm v3 n=1 seri/QMP=[] host/QMP=[100.6] Hz
ARM PPI kvm v3 n=2 seri/QMP=[100.0, 100.0] host/QMP=[100.7, 100.7] Hz
ARM PPI kvm v3 n=4 seri/QMP=[100.0, 100.0, 100.0, 100.0] host/QMP=[100.1, 100.1, 100.1, 100.1] Hz
ARM PPI kvm v3 n=8 seri/QMP=[100.0, 100.0, 100.0, 100.0, 100.0, 100.0, 100.0, 100.0] host/QMP=[100.3, 100.3, 100.3, 100.3, 100.3, 100.3, 100.3, 100.3] Hz
```

İlk KVM denemesinde QMP pmemsave çekirdek içi VGIC ISENABLER durumundan sıfır döndürdü; aynı konukta gerçek PPI kesmeleri ilerliyordu. AP artık kendi TYPER/WAKER/ISENABLER donanım okumalarını RAM’e kaydediyor. TCG’de bu kayıtlar ayrıca QMP MMIO okumalarıyla eşleşiyor. KVM’de QMP RAM ve gözlenen bağımsız kesme hızları kullanılıyor.

Yalnız BSP, GICR_WAKER.ProcessorSleep bitini temizlesin değişikliği gerçek çekirdeğe derlendi.

```text
tcg b'ARM SMP BASLATMA HATA' BSP/AP tık [197, 0] AP çevrimiçi 0
kvm b'KEMGU KEM-OS OK' BSP/AP tık [25, 25] AP çevrimiçi 1
TCG kapı rc=1; KVM kapı rc=0.
```

KVM’de WAKER adımı çıkarıldığında AP’nin gerçek kesmeleri devam etti. Sabotaj bu arka uçta sessiz. TCG aynı imajda AP’nin sıfır kesmede kaldığını ve çevrimiçi olamadığını gösterdi.

Aynı birleşik kaynağı self-host derleyici de üretti. KVM v3 n=4 bağımsız SMP kâhini rc=0; dört çekirdeğin her birinde seri/QMP 100,0 Hz ve host/QMP 99,9 Hz.

## Bölüm 10 — ARM bilet kilidi, sıra ve IRQ maskesi

Kilit kurulurken konuk ID_AA64ISAR0_EL1.Atomic okunuyor. Alan 2/3 ise LDADDAL, diğer durumda LDAXR/STLXR ile bilet alınıyor. Sıranın kendisine gelmesini WFE/LDAR ile bekleyen çekirdek, sahibin STLR, DSB ISHST ve SEV dizisiyle uyanıyor. Boş bırakılan kilit seviyesi önceki değere dönüyor. Ters sıra bilet alınmadan reddediliyor. IRQ kapalı kullanımda eski DAIF geri yükleniyor. Ana makinenin EL0 kimlik okuması 0021111110212120 Atomic=2.

Çekirdek başına 2048 kritik bölgenin her biri bir artış ve bilet kaydı bırakıyor. Host biletlerin eksiksiz sırasını, her çekirdeğin ilerlemesini ve ortak sayacı QMP ile bağımsız sayıyor. İkinci evrede BSP kilidi tutuyor, tüm AP’leri ters CPU sırasıyla bilet kuyruğuna alıyor, sonra bırakıyor. Girişlerin tamamının istek sırasını izlediği ayrıca doğrulanıyor. Ters sıra ve IRQ maskesinin alınıp geri verilmesi aynı konukta kontrol edildi. Yeni AP iş kutusu salt çekirdek işlevi ve ham veri taşır.

```text
ARM KILIT tcg v2 n=2 sayaç=4096 yerel yazım=4096 kayıp=0 Atomic=0 biten=[2048, 2048] süre=0.026 sn
ARM KILIT tcg v2 n=4 sayaç=8192 yerel yazım=8192 kayıp=0 Atomic=0 biten=[2048, 2048, 2048, 2048] süre=0.074 sn
ARM KILIT tcg v2 n=8 sayaç=16384 yerel yazım=16384 kayıp=0 Atomic=0 biten=[2048, 2048, 2048, 2048, 2048, 2048, 2048, 2048] süre=0.303 sn
ARM KILIT kvm v3 n=2 sayaç=4096 yerel yazım=4096 kayıp=0 Atomic=2 biten=[2048, 2048] süre=0.029 sn
ARM KILIT kvm v3 n=4 sayaç=8192 yerel yazım=8192 kayıp=0 Atomic=2 biten=[2048, 2048, 2048, 2048] süre=0.016 sn
ARM KILIT kvm v3 n=8 sayaç=16384 yerel yazım=16384 kayıp=0 Atomic=2 biten=[2048, 2048, 2048, 2048, 2048, 2048, 2048, 2048] süre=0.547 sn
```

Sadece sayısal deney imajında LDADDAL ve LDAXR/STLXR ile edinme/bırakma erişimleri olağan LDR/STR ile değiştirildi. Konuk takılsa bile host QMP ile tüm CPU’ları durdurup o ana kadarki ayrı yazım sayılarını ortak sayaçla karşılaştırıyor.

```text
ARM KILIT kvm v3 n=8 sayaç=2048 yerel yazım=2048 kayıp=0 Atomic=2 biten=[2048, 0, 0, 0, 0, 0, 0, 0] süre=12.011 sn
kvm rc=1
ARM KILIT tcg v2 n=8 sayaç=560 yerel yazım=564 kayıp=4 Atomic=0 biten=[2, 1, 1, 1, 515, 1, 1, 41] süre=20.007 sn
tcg rc=1 ARM bilet kilidinin son sayacı: 20 sn sınırı, süreç rc=None, son durum=b''
```

Serbest host yerleşimindeki son KVM koşumunda kilit ilerlemeyi kesti, tamamlanan ortak yazımlar arasındaki sayısal fark sıfırdı. Üç temiz, ardından üç sabotajlı sekiz-vCPU QEMU aynı sekiz ana makine CPU’sunu (0–7) paylaştığında aşağıdaki sonuçlar ölçüldü. Her üç sabotajlı imaj kırmızı; kayıp sıfır olan örnekte de işçilerin hepsi tamamlamadı.

```text
temiz ARM KILIT kvm v3 n=8 sayaç=16384 yerel yazım=16384 kayıp=0 Atomic=2 biten=[2048, 2048, 2048, 2048, 2048, 2048, 2048, 2048] süre=0.235 sn
temiz ARM KILIT kvm v3 n=8 sayaç=16384 yerel yazım=16384 kayıp=0 Atomic=2 biten=[2048, 2048, 2048, 2048, 2048, 2048, 2048, 2048] süre=0.229 sn
temiz ARM KILIT kvm v3 n=8 sayaç=16384 yerel yazım=16384 kayıp=0 Atomic=2 biten=[2048, 2048, 2048, 2048, 2048, 2048, 2048, 2048] süre=0.233 sn
eksi ARM KILIT kvm v3 n=8 sayaç=1062 yerel yazım=1064 kayıp=2 Atomic=2 biten=[3, 1020, 0, 0, 0, 0, 0, 41] süre=20.017 sn
eksi ARM KILIT kvm v3 n=8 sayaç=6144 yerel yazım=6144 kayıp=0 Atomic=2 biten=[2048, 0, 0, 0, 0, 0, 2048, 2048] süre=12.026 sn
eksi ARM KILIT kvm v3 n=8 sayaç=4849 yerel yazım=4920 kayıp=71 Atomic=2 biten=[781, 0, 37, 2048, 2048, 0, 0, 6] süre=20.012 sn
```

Ara regresyon

```text
=== ZAMAN RAPORU: duvar saati 24 dk 46 sn · 195 kapı · kapı toplamı 3 sa 55 dk 31 sn · derleme/diğer 00 dk 00 sn ===
       07 dk 54 sn  %31.9  calistir_bm_x86_ekran_fare
       07 dk 12 sn  %29.1  calistir_bm_x86_dosyalar
       06 dk 50 sn  %27.6  calistir_bm_x86_ag_saglamlik_self_aktarim
       06 dk 44 sn  %27.2  calistir_bm_x86_ps2_irq_self
       06 dk 21 sn  %25.6  calistir_bm_x86_tftp_teshis
       05 dk 31 sn  %22.3  calistir_bm_x86_kaynak_cocuk
       05 dk 30 sn  %22.2  calistir_kem_os_pc_matris_gpt
       05 dk 22 sn  %21.7  calistir_kem_os_pc_matris_mbr
       05 dk 21 sn  %21.6  calistir_bm_x86_v1_tam
       05 dk 20 sn  %21.5  calistir_bm_x86_kaynak_editor
       05 dk 17 sn  %21.3  calistir_bm_x86_cok_surec_cocuk
       05 dk 14 sn  %21.1  calistir_bm_x86_tcp_kayip
       05 dk 06 sn  %20.6  calistir_bm_x86_ps2_irq_c
       05 dk 00 sn  %20.2  calistir_bm_x86_apic
       04 dk 41 sn  %18.9  calistir_bm_x86_v1_kesinti
       02 dk 43 sn  %11.0  calistir_cekirdek_onbellek  ⚠ BÜTÇE (163.118 sn > 138 sn)
       01 dk 25 sn  % 5.7  calistir_asan_denetim  ⚠ BÜTÇE (84.984 sn > 83 sn)
       01 dk 10 sn  % 4.7  calistir_codegen_diff  ⚠ BÜTÇE (69.700 sn > 60 sn)
       00 dk 16 sn  % 1.1  calistir_gorev_rho  bütçe yok
  disk: build 6.0G · boş 215 GiB
Disk build: önce 6385672192 B, sonra 6388006912 B, büyüme +2334720 B
Geçici dizin: önce 0, sonra 0, yeni 0
```

Tam takım yeşil.

## Bölüm 11 — ARM işlemciler arası kesmeler

GICv2 hedef biti çekirdeğin bankalı ITARGETSR0 kaydından okunuyor. GICv3 hedefi DTB’deki MPIDR afinitesinden oluşuyor. Çağrı ve yanıt ayrı SGI numaraları kullanır; her hedefin gelen kutusu bir bilet kilidiyle korunur. Sıra numarası, STLR/LDAR ve SGI öncesi DSB ISHST ile iletilir. Yanıt IRQ’su kilit almaz. Eksik yanıt zaman aşımına uğrarsa o isteğin kaynak ve hedef kutusu yeniden kullanılmaz. Duruş SGI’ı EOI, IRQ maskeleme ve duran bilgisinin yayınından sonra çekirdeği beklemeye alır. [Arm ICC_SGI1R_EL1 yazmacı](https://support.arm.com/documentation/ddi0595/2020-12/AArch64-Registers/ICC-SGI1R-EL1--Interrupt-Controller-Software-Generated-Interrupt-Group-1-Register)

Her kaynak/hedef için kendine gönderim dahil iki gerçek gidiş-dönüş. QMP her iki IRQ sayacını ve gecikmeleri RAM’den okudu. Duruş SGI’ı BSP dahil tüm CPU’lara ulaştı; host VM çalışır durumdayken on nominal tık dönemi boyunca her sayacın sabit kaldığını doğruladı.

```text
ARM SGI tcg v2 n=2 çift=4 gidiş-dönüş=8 µs min/medyan/maks=7.3/27.7/809.3 duran=2
ARM SGI tcg v2 n=4 çift=16 gidiş-dönüş=32 µs min/medyan/maks=9.0/23.9/887.7 duran=4
ARM SGI tcg v2 n=8 çift=64 gidiş-dönüş=128 µs min/medyan/maks=10.1/31.8/1373.6 duran=8
ARM SGI tcg v3 n=2 çift=4 gidiş-dönüş=8 µs min/medyan/maks=5.5/21.8/1303.6 duran=2
ARM SGI tcg v3 n=4 çift=16 gidiş-dönüş=32 µs min/medyan/maks=5.3/15.2/640.6 duran=4
ARM SGI tcg v3 n=8 çift=64 gidiş-dönüş=128 µs min/medyan/maks=5.3/19.6/1858.5 duran=8
ARM SGI kvm v3 n=2 çift=4 gidiş-dönüş=8 µs min/medyan/maks=1.3/3.2/14.4 duran=2
ARM SGI kvm v3 n=4 çift=16 gidiş-dönüş=32 µs min/medyan/maks=2.0/5.3/19.6 duran=4
ARM SGI kvm v3 n=8 çift=64 gidiş-dönüş=128 µs min/medyan/maks=1.3/6.0/22.2 duran=8
```

Çağrı SGI’ının EOI yazımı atlandığında ilk uzak çağrı ve yanıt tamamlandı. İkinci çağrı gelmedi. TCG v2, TCG v3, KVM v3 sırasıyla

```text
SGI hata: b'ARM SGI HATA\n', çağrı/yanıt=[(0, 1), (1, 0)]
SGI hata: b'ARM SGI HATA\n', çağrı/yanıt=[(0, 1), (1, 0)]
SGI hata: b'ARM SGI HATA\n', çağrı/yanıt=[(0, 1), (1, 0)]
```

Üç bağımsız kapı da rc=1.

## Bölüm 12 — Kilitli heap ve fiziksel çerçeveler

Birleşik ARM kaynağında malloc/free, aynı heap algoritmasının IRQ kapalı kilit sarmalına bağlandı. Kaynak heap dosyası değişmedi. SMP açılınca BSP kimlik eşlemeli RAM’den 256 × 4 KiB’lik bitişik, sayfa hizalı bir rezerv alıyor. Fiziksel çerçeve kilit seviyesi 20, heap seviyesi 30. Tek CPU’da yeni rezerv veya aktif kilit yok. Eski x86 bağlayıcı yolunun calistir_bm_x86_smp_bellek kapısı da geçti.

Her turda bütün CPU’lar hem bir heap bloğu hem bir çerçeve tutuyor. Host 64 turdaki eşzamanlı aralıkların tümünü ve sahip imzalarını denetledi. Tükenme, iade sonrası yeniden kullanım, çift iade ve hizasız iade reddi de kontrol edildi. Önce/sonra heap hesabı henüz ayrılmamış bayt + serbest blok boyutlarıdır.

```text
AP çağrı ağında 47 işlev, bölge tahsis çağrısı 0
ARM BELLEK tcg v2 n=4 durum=b'ARM BELLEK OK' hata=0 heap=15531168/15531168 çerçeve=256/256 CPU ham tahsis=[64, 64, 64, 64]
ARM BELLEK tcg v2 n=8 durum=b'ARM BELLEK OK' hata=0 heap=15457440/15457440 çerçeve=256/256 CPU ham tahsis=[64, 64, 64, 64, 64, 64, 64, 64]
ARM BELLEK kvm v3 n=4 durum=b'ARM BELLEK OK' hata=0 heap=15531168/15531168 çerçeve=256/256 CPU ham tahsis=[64, 64, 64, 64]
ARM BELLEK kvm v3 n=8 durum=b'ARM BELLEK OK' hata=0 heap=15457440/15457440 çerçeve=256/256 CPU ham tahsis=[64, 64, 64, 64, 64, 64, 64, 64]
```

AP girişinin ve gerçek BLR hedefinin özyinelemeli LLVM çağrı denetiminde bölge tahsis çağrısı sıfır. AP başına dinamik ham heap tahsis ve iade sayısı da tam 64; her kayıt deneyin beklediği işçi tahsisidir. Tek vCPU’da ilk bölümdeki heap değerleri üç kez aynen ölçüldü.

Sabotajda AP’nin heap tahsis ve iade girişlerindeki bilet kilidi kaldırıldı. Sahiplik denetimi serbest listeye ilk yazımdan önce tahsisi reddetti. KVM’de 4 ve 8 CPU kapıları rc=1 verdi. Bütün çerçeveler ve heap baytları geri geldi. Sahiplik denetimini de atlayıp canlı allocator üzerinde çift sahiplik ya da bellek bozulması üretme deneyi uygulanmadı.

```text
ARM BELLEK kvm v3 n=4 durum=b'ARM BELLEK HATA' hata=1 heap=15531168/15531168 çerçeve=256/256 CPU ham tahsis=[1, 0, 0, 0]
ARM BELLEK kvm v3 n=8 durum=b'ARM BELLEK HATA' hata=1 heap=15457440/15457440 çerçeve=256/256 CPU ham tahsis=[1, 0, 0, 0, 0, 0, 0, 0]
```

## Bölüm 13 — Yayınlı TLB bakımı

Eşlenen çerçeve için yaprak adresi, TTBR/ASID ve VA kilit altında kaydedilir. Ham iade ve farklı ASID ile kaldırma reddedilir. Yaprağı temizleyen CPU, DSB ISHST, TLBI VAE1IS, DSB ISH, ISB tamamlandıktan sonra çerçeveyi serbest listesine koyar. Üst tablo kaldırılırken ASIDE1IS kullanıldı. AP önce kendi çevirisini ve tanı sayfasının imzasını okudu. Kaldırma sonrası iki çekirdek ayrı AT S1E1R ile düzey 3 çeviri hatası gördü (PAR 0x80f). 256 çerçeve geri geldi.

```text
ARM TLB tcg v2 AP=1 PA=0x400b3000 PAR=0xff000000400b3b80/0x80f BSP=0x80f imza=190013 boş=256
ARM TLB tcg v3 AP=1 PA=0x400b3000 PAR=0xff000000400b3b80/0x80f BSP=0x80f imza=190013 boş=256
ARM TLB kvm v3 AP=1 PA=0x400b3000 PAR=0xff000000400b3b80/0x80f BSP=0x80f imza=190013 boş=256
```

Geçici ikilide VAE1IS gerçekten VAE1 ile değiştirildi. Makine kodu denetimi rc=1 verdi (yayın kapsamı: tlbi vae1, x10). Bu ikiliyle diğer CPU üzerinde eski veriyi okuma ya da KVM’de kalan çeviriyi gözleme deneyi uygulanmadı. İlk parite koşumu tek başına derlenen TLB modülünün çerçeve yöneticisine bağımlılığını buldu. Eşleme yaşam döngüsü çerçeve modülüne taşındı; tekrarında parite, iki derleyicinin tip denetimi, SMP bellek ve üç TLB hücresi geçti.

## Bölüm 14 — ARM kullanıcı süreçleri

Gerçek EL0 süreçlerinde başlangıç kuyruğu BSP’ye ait. Her CPU’nun hazır maskesi var; boş CPU başka kuyruktan çalıyor. Bir süreç, sıra kilidi altında tek sahibine geçiyor. PPI önalımı tüm x/q yazmaçları, FPCR/FPSR, ELR, SPSR ve SP_EL0 ile başka çekirdekte sürdürülebiliyor. Ayrı TTBR0/ASID ve 16 özel veri/yığın sayfası, ortak salt okunur kullanıcı kodu. Her bitişte ilk çekirdek vektörleri ve adres alanı geri yükleniyor. Çekirdek normal çok CPU açılışında getpid/exit yapan süreçleri çalıştırıp topluyor. Tek CPU normal açılışına ek tahsis yok.

SVC sırasında gözlenen MPIDR/PID/TTBR0 ile dört hazır kuyruk, QMP durdurulmuşken aynı anda okundu. Dört farklı özel fiziksel sayfadaki imzalar korundu. Her sürecin gerçek 17/18 dosya çağrısı BSP’de çalıştı (iki servis); host sanal diskte MFS1, test inode’u ve ARM içeriğini doğruladı. Yeni syscall numarası yok.

```text
ARM SÜREÇ tcg v2 eşzamanlı=[(0, 2, '0x20000400d0000'), (1, 4, '0x40000400f6000'), (2, 3, '0x30000400e3000'), (3, 1, '0x10000400bd000')] maskeler=[10, 11, 6, 6] çıkış=[0, 0, 0, 0] BSP servis=[2, 2, 2, 2]
ARM SÜREÇ tcg v3 eşzamanlı=[(0, 2, '0x20000400d0000'), (1, 4, '0x40000400f6000'), (2, 1, '0x10000400bd000'), (3, 3, '0x30000400e3000')] maskeler=[6, 13, 8, 10] çıkış=[0, 0, 0, 0] BSP servis=[2, 2, 2, 2]
ARM SÜREÇ kvm v3 eşzamanlı=[(0, 4, '0x40000400f6000'), (1, 3, '0x30000400e3000'), (2, 1, '0x10000400bd000'), (3, 2, '0x20000400d0000')] maskeler=[12, 14, 2, 3] çıkış=[0, 0, 0, 0] BSP servis=[2, 2, 2, 2]
```

Self-host çekirdeği de dört vCPU KVM’de aynı kapıdan geçti. Çalma adımı konukta kaldırılınca her hızlandırıcıda dört çocuk da CPU0’da kaldı. Hesap ve dosya sonuçları hâlâ doğruyken topoloji kapısı kırmızı oldu.

```text
ARM SÜREÇ tcg v2 eşzamanlı=[] maskeler=[1, 1, 1, 1] çıkış=[0, 0, 0, 0] BSP servis=[2, 2, 2, 2]
ARM SÜREÇ tcg v3 eşzamanlı=[] maskeler=[1, 1, 1, 1] çıkış=[0, 0, 0, 0] BSP servis=[2, 2, 2, 2]
ARM SÜREÇ kvm v3 eşzamanlı=[] maskeler=[1, 1, 1, 1] çıkış=[0, 0, 0, 0] BSP servis=[2, 2, 2, 2]
```

## Bölüm 15 — Paralel kullanıcı programı

Dalga 18 paralel.kem programındaki aynı bölütlü elek ve memset gövdesi kullanıcı metin bölümüne bağlandı. ARM kullanıcı süreci kendi özel sayfalarında hesaplayıp sayıyı exit ile döndürür. Bölütler [0, 33554432) aralığını tam böler. Python’un bağımsız tek eleği her PID sonucunu ayrı denetledi. Her hücrede toplam 2063689. Zaman, çekirdek kurulumundan sonra tüm işçilerin serbest bırakılması ile son işçinin dönüşü arasındaki CNTVCT farkı / CNTFRQ. KVM’de eşik kullanılan iki hücre üçer koşumun medyanı.

| Hızlandırıcı | vCPU | 1 süreç (sn) | 2 süreç | 4 süreç | 8 süreç |
|---|---:|---:|---:|---:|---:|
| tcg | 1 | 0.472655 | 0.473709 | 0.464563 | 0.465500 |
| tcg | 2 | 0.457757 | 0.236781 | 0.236782 | 0.235772 |
| tcg | 4 | 0.480179 | 0.259769 | 0.119853 | 0.141228 |
| tcg | 8 | 0.464375 | 0.235392 | 0.119590 | 0.063256 |
| kvm | 1 | 0.063976 | 0.048819 | 0.049107 | 0.048800 |
| kvm | 2 | 0.065027 | 0.034151 | 0.035030 | 0.030265 |
| kvm | 4 | 0.064644 | 0.031372 | 0.017727 | 0.016779 |
| kvm | 8 | 0.064332 | 0.030412 | 0.017796 | 0.008765 |

İlk ölçümde KVM 4 süreç hızlanması 2,768×; kabul eşiği 1,50× seçildi. Bölüm kapısında 2.770×. Gerçekten tek çekirdeğe bağlanmış konukta her PID maskesi 1 ve bütün sayılar doğru; hızlanma 1.018× ve kapı rc=1.

=== ZAMAN RAPORU: duvar saati 24 dk 06 sn · 200 kapı · kapı toplamı 3 sa 47 dk 37 sn · derleme/diğer 00 dk 00 sn ===

## Bölüm 16 — ARM SMP sağlamlığı

Normal bilet alma beş saniye ile sınırlıdır. Testte 50 ms seçildi. Bilet alındıktan sonraki zaman aşımı tüm çekirdekleri durdurur; kuyrukta sahipsiz bir bilet bırakılıp çalışmaya devam edilmez. SMP’de BSP kilidi gerçekten tutarken CPU1 zaman aşımına uğradı. Tek CPU hücresinde ayrılmış ve sunulmamış ilk bilet kontrollü olarak kuruldu. Her işlemcide gerçek EL1 BRK ile özel 16 KiB istisna alanına girildi. Aynı yığın fatal BRK ve uzaktaki duruş SGI’sinde tekrar ölçüldü. Normal açılış ve EL0 zamanlama vektörleriyle birlikte çalışıyor. Tek CPU yığını statik; tabandaki heap bump 918624, kalan 15858592, 24 serbest blok/787392 bayt üç defa korundu.

```text
ARM PANIK tcg v2 n=1 yığın=['0x4008d2c0'] aşım=50.12ms duran=1 tık=[4]
ARM PANIK tcg v2 n=2 yığın=['0x400b9780', '0x400bd780'] aşım=50.03ms duran=2 tık=[5, 5]
ARM PANIK tcg v2 n=4 yığın=['0x400c1b80', '0x400c5b80', '0x400c9b80', '0x400cdb80'] aşım=50.05ms duran=4 tık=[4, 3, 3, 3]
ARM PANIK tcg v2 n=8 yığın=['0x400d2380', '0x400d6380', '0x400da380', '0x400de380', '0x400e2380', '0x400e6380', '0x400ea380', '0x400ee380'] aşım=53.28ms duran=8 tık=[8, 7, 7, 6, 6, 5, 5, 5]
ARM PANIK tcg v3 n=1 yığın=['0x4008d2c0'] aşım=50.13ms duran=1 tık=[4]
ARM PANIK tcg v3 n=2 yığın=['0x400b9780', '0x400bd780'] aşım=50.53ms duran=2 tık=[5, 5]
ARM PANIK tcg v3 n=4 yığın=['0x400c1b80', '0x400c5b80', '0x400c9b80', '0x400cdb80'] aşım=50.07ms duran=4 tık=[5, 4, 4, 5]
ARM PANIK tcg v3 n=8 yığın=['0x400d2380', '0x400d6380', '0x400da380', '0x400de380', '0x400e2380', '0x400e6380', '0x400ea380', '0x400ee380'] aşım=63.28ms duran=8 tık=[7, 7, 6, 7, 7, 6, 5, 5]
ARM PANIK kvm v3 n=1 yığın=['0x4008d2c0'] aşım=50.00ms duran=1 tık=[5]
ARM PANIK kvm v3 n=2 yığın=['0x400b9780', '0x400bd780'] aşım=50.00ms duran=2 tık=[5, 5]
ARM PANIK kvm v3 n=4 yığın=['0x400c1b80', '0x400c5b80', '0x400c9b80', '0x400cdb80'] aşım=50.00ms duran=4 tık=[5, 5, 5, 5]
ARM PANIK kvm v3 n=8 yığın=['0x400d2380', '0x400d6380', '0x400da380', '0x400de380', '0x400e2380', '0x400e6380', '0x400ea380', '0x400ee380'] aşım=50.00ms duran=8 tık=[5, 5, 4, 5, 5, 5, 5, 5]
```

4 vCPU’da göndericiden duruş SGI’sini çıkarınca yalnız zaman aşımına uğrayan CPU1 durdu; öteki üçünün 100 Hz tıkları ilerledi, üç hücre de kırmızı.

```text
ARM PANIK EKSİ tcg n=4 duruş=[0, 1, 0, 0] tık=[151, 4, 151, 151]/[152, 4, 152, 152]
ARM PANIK EKSİ tcg n=4 duruş=[0, 1, 0, 0] tık=[152, 4, 151, 151]/[155, 4, 153, 154]
ARM PANIK EKSİ kvm n=4 duruş=[0, 1, 0, 0] tık=[153, 5, 153, 153]/[155, 5, 155, 155]
```

calistir_os_kernels içinde Bölüm 3 yürütücüsüne alınmış 65 ARM hedefinin 65’i TCG’de ve KVM’de bu koşumda geçti. Eski MCS hedefinin bu koşumu geçti; Bölüm 3’te kaydedilmiş aralıklı KVM kaybı açık. Altı etkin ağ keşif/hedef tarama örneği bu regresyonda koşturulmadı. İlgili SMP bellek, IPI, TLB, süreç, kilit, topoloji ve asal kapıları geçti.

## Bölüm 17 — FAT32 dizin ayrıştırma önbelleği

Bir FatSektor yaşamı boyunca küme anahtarlı kayıt hem liste girdilerini hem yazma planının kısa ad ve yuva konumlarını tutuyor. Yalnız başarılı iki görünüm yayımlanıyor. Genel liste API’si değiştirilebilir sonucu kopyalıyor; plan kaynak sektörlerini değiştirmiyor. Birlikte okuma/yazma, eksik sektör ve başarısız ayrıştırmanın yeniden denenmesi iki derleyicide sınandı.

| İşlem | Önce, gerçek dizin_coz girişi | Sonra, gerçek giriş |
|---|---:|---:|
| mkdir /alt | 3 | 1 |
| cp /a.txt /alt/b.txt | 9 | 3 |
| mv /alt/b.txt /c.txt | 15 | 5 |

70000 sektörlü imaj ve sans-I/O yeniden denemeleri kullanıldı. Host, test için derlenen LLVM işlevinin ilk bloğunda çağrı saydı; aynı çağrı sırasıyla eski ve yeni üretim koduna uygulandı. Yeni FatSektor sayacının değeri bu ölçümle eşleşti. D-781’in kabuk komutları ve dizin düzeni farklıdır. Sabit ilk anahtar, gerçek iki dizinli kopyalama/taşıma senaryosunu bozdu (rc=11). Önbellek kapalıyken 3/9/15 ölçüldü ve sayı kapısı rc=11 oldu. Plan ilk kaynak sektörü kopyalamadan düzenleyince «FAT kaynak sektörü değişti», rc=11. FAT/fsck, iki derleyicili disk, dosyalar, USB ve kabuk kapıları geçti.

D(1b) uygulanmadı. Gerçek x86 konuğunda QMP ile kd_icerik_surumu kabuk açılışında 0, başarılı «bagla --yazilabilir usb0p2» sonrasında 0, aynı bölüme yazdıktan sonra 1 ölçüldü. Mevcut kuşak bütün bağlama değişikliklerini temsil etmiyor.

### C19-001 — İçe aktarılan modülde özel küresel sayaç

Geçici sayac.kem içeriği:

```kem
küresel değişken say: tam32 = 0;
genel işlev artir() -> tam32 { güvensiz { say=say+1; ver say; } }
```

Aynı dizindeki ana.kem, `kullan sayac::{ artir };` ve `işlev main() -> tam32 { ver artir()-1; }` içerir. Beklenen dönüş 0. Gerçek sonuç: `build/kemgu --llvm ana.kem` rc=1 «tanimsiz tanimlayici»; `build/codegen --llvm ana.kem` rc=0 fakat çıkan IR, clang ile bağlanırken «integer constant must have integer type» (add { ptr, ptr }, 1) verdi. Derleyiciler değişmedi. Üretim sayacı her FatSektor örneğinde; bağımsız test ölçümü derlenmiş dizin_coz girişinde.

## Bölüm 18 — Süreç başına fd tablosu

x86 QEMU’da gerçek iki kullanıcı süreci aynı fd numarasını kullandı. A, /ram/d19a.txt dosyasında A baytını okuyup fd 3 açıkken B’yi başlattı. B kendi tablosunda fd 3 henüz kapalıyken gerçek okuma/yazma/kapama çağrılarını yaptı, üçü de −EBADF (−9) döndü. B ayrı BZ dosyasını fd 3 olarak açtı, B baytını okudu ve fd açıkken çıktı. A wait sonrası kendi fd 3’ünden X baytını okuyup kapattı. Host iki PID artışını ve her dosyanın tüm içeriğini ayrıca kontrol etti. Mevcut çocuk süreci kapısı artık bu senaryoyu da çalıştırıyor. Özel koşum dört vCPU ve iki derleyici ile geçti.

```text
FD YALITIM A=2 B=3 fd=3 EBADF=-9/-9/-9 A=AX B=BZ
FD YALITIM A=2 B=3 fd=3 EBADF=-9/-9/-9 A=AX B=BZ
```

Sabotajda ikinci bağlama birincinin gerçek, henüz boş fd tablosu verildi. Başlatma denetimi ham depoların aynı olduğunu buldu, gerçek FD kâhini «KABUK HATA surec fd tablosu ortak» ile rc=1 oldu. Açılmış canlı A dosyasını B’ye paylaşma deneyi uygulanmadı. İlk koşumda çocuk raporunun ayrı konsol yazıları bir kez farklı sırada göründü. Son sürüm üç dönüş kodunu ve B baytını wait sonucuyla ebeveyne aktarıyor; ebeveyn bir yazma ile 3, 65, 272793, 88 raporluyor. Kâhin 272793’ü üç 9 ve ASCII B’den bağımsız hesaplıyor. ARM’de dosya hizmetleri 17/18 yol ve tampon ile çalışıyor; süreç başına aç/kapat/read(fd) tablosu bulunmadığı için ARM fd testi uygulanmadı.

## Bölüm 19 — Ölçümlü tam takım

Her son koşum test_tumu_olcum üzerinden geçti. TCG -j10 CI hızlandırıcı ayarını aynı Spark üzerinde uygular. Süreler paralel make işlerinin duvar süresidir. ARM toplamı bütçe tablosunda qemu-arm sınıfındaki hedeflerin ayrı ayrı geçen sürelerinin toplamıdır. Karma mimari kapısı calistir_qemu_cekirdek ve derleme sınıfı bu toplama girmez. Bir kapı için birden çok zaman satırı olduğunda üretim raporlayıcısının kayitlari_oku sonucu kullanıldı. Başlangıçta bulunmayan ya da o turda süre satırı vermeyen hedefler çizgiyle gösterilmiştir.

| Koşum | Kapı | Duvar süresi | rc | ARM QEMU kapılarının toplamı (sn) |
|---|---:|---:|---:|---:|
| Başlangıç TCG -j10 | 193 | 30 dk 35 sn | 2 | 53.1 |
| Son KVM -j10 | 201 | 24 dk 43 sn | 0 | 125.3 |
| Son TCG -j10 | 201 | 24 dk 34 sn | 0 | 104.1 |
| Son KVM -j20 | 201 | 19 dk 02 sn | 0 | 123.4 |

| ARM QEMU kapısı | Başlangıç TCG -j10 (sn) | Son KVM -j10 | Son TCG -j10 | Son KVM -j20 |
|---|---:|---:|---:|---:|
| `calistir_arm_smp` | — | 21.02 | 14.10 | 20.58 |
| `calistir_arm_smp_bellek` | — | 5.22 | 4.02 | 3.62 |
| `calistir_arm_smp_ipi` | — | 8.33 | 5.99 | 7.48 |
| `calistir_arm_smp_kilit` | — | 6.21 | 4.96 | 7.27 |
| `calistir_arm_smp_paralel` | — | 22.51 | 15.15 | 15.57 |
| `calistir_arm_smp_saglamlik` | — | 10.33 | 8.07 | 6.32 |
| `calistir_arm_smp_surec` | — | 5.43 | 5.09 | 4.02 |
| `calistir_arm_smp_tlb` | — | 4.62 | 4.50 | 2.95 |
| `calistir_arm_zaman_orani` | — | 7.53 | 6.32 | 9.54 |
| `calistir_kem_os_arm` | 18.95 | 8.92 | 8.03 | 11.70 |
| `calistir_kem_os_arm_ag` | 26.07 | 24.90 | 27.67 | 34.04 |
| `calistir_qemu_smoke` | 8.04 | 0.23 | 0.20 | 0.33 |

kvm10 tam takım günlüğünde satır başında görünen ARM yürütücü açılışları: TCG 54, KVM 46.

tcg10 tam takım günlüğünde satır başında görünen ARM yürütücü açılışları: TCG 59, KVM 0.

kvm20 tam takım günlüğünde satır başında görünen ARM yürütücü açılışları: TCG 54, KVM 46.

Başlangıçtaki ikinci tam takım da 32 dk 09 sn sürdü ve rc=2 verdi. İlk tabanda x86 dosyalar kapısı başarısızdı. Dört karşılaştırma sütunu son durumda mevcut olan kapılarla ilk tabanda gerçekten koşmuş kapıları gösterir. Başlangıçta KVM -j20 tam takımı ölçülmedi. Bölüm 3 tablosunda tekil olarak çalıştırılan eski ARM hedefleri ayrıca karşılaştırılmıştır.

**kvm10**

```text
=== ZAMAN RAPORU: duvar saati 24 dk 43 sn · 201 kapı · kapı toplamı 3 sa 54 dk 13 sn · derleme/diğer 00 dk 00 sn ===
       07 dk 30 sn  %30.3  calistir_bm_x86_ekran_fare
       02 dk 44 sn  %11.1  calistir_cekirdek_onbellek  ⚠ BÜTÇE (164.199 sn > 138 sn)
       01 dk 25 sn  % 5.8  calistir_asan_denetim  ⚠ BÜTÇE (85.384 sn > 83 sn)
       01 dk 10 sn  % 4.7  calistir_codegen_diff  ⚠ BÜTÇE (70.168 sn > 60 sn)
       00 dk 15 sn  % 1.0  calistir_gorev_rho  bütçe yok
Geçici dizin: önce 0, sonra 0, yeni 0
```

**tcg10**

```text
=== ZAMAN RAPORU: duvar saati 24 dk 34 sn · 201 kapı · kapı toplamı 3 sa 51 dk 05 sn · derleme/diğer 00 dk 00 sn ===
       07 dk 29 sn  %30.4  calistir_bm_x86_ekran_fare
       02 dk 41 sn  %10.9  calistir_cekirdek_onbellek  ⚠ BÜTÇE (161.308 sn > 138 sn)
       01 dk 25 sn  % 5.7  calistir_asan_denetim  ⚠ BÜTÇE (84.611 sn > 83 sn)
       01 dk 10 sn  % 4.8  calistir_codegen_diff  ⚠ BÜTÇE (70.199 sn > 60 sn)
       00 dk 16 sn  % 1.1  calistir_gorev_rho  bütçe yok
Geçici dizin: önce 0, sonra 0, yeni 0
```

**kvm20**

```text
=== ZAMAN RAPORU: duvar saati 19 dk 02 sn · 201 kapı · kapı toplamı 5 sa 54 dk 32 sn · derleme/diğer 00 dk 00 sn ===
       15 dk 49 sn  %83.1  calistir_bm_x86_ekran_fare  ⚠ BÜTÇE (949.021 sn > 667 sn)
       14 dk 24 sn  %75.7  calistir_bm_x86_dosyalar  ⚠ BÜTÇE (864.232 sn > 674 sn)
       11 dk 07 sn  %58.5  calistir_bm_x86_v1_tam  ⚠ BÜTÇE (667.419 sn > 566 sn)
       10 dk 55 sn  %57.4  calistir_bm_x86_kaynak_cocuk  ⚠ BÜTÇE (655.118 sn > 533 sn)
       10 dk 40 sn  %56.0  calistir_bm_x86_cok_surec_cocuk  ⚠ BÜTÇE (639.560 sn > 408 sn)
       10 dk 13 sn  %53.7  calistir_bm_x86_kaynak_editor  ⚠ BÜTÇE (612.793 sn > 600 sn)
       10 dk 02 sn  %52.8  calistir_kem_os_pc_matris_gpt  ⚠ BÜTÇE (602.250 sn > 449 sn)
       09 dk 56 sn  %52.2  calistir_kem_os_pc_matris_mbr  ⚠ BÜTÇE (595.796 sn > 452 sn)
       09 dk 31 sn  %50.0  calistir_bm_x86_v1_kesinti  ⚠ BÜTÇE (571.069 sn > 439 sn)
       08 dk 32 sn  %44.8  calistir_bm_x86_duzenle  ⚠ BÜTÇE (511.643 sn > 440 sn)
       07 dk 47 sn  %40.9  calistir_bm_x86_klavye16  ⚠ BÜTÇE (466.695 sn > 404 sn)
       05 dk 38 sn  %29.6  calistir_bm_x86_cok_surec_hesap  ⚠ BÜTÇE (337.649 sn > 262 sn)
       05 dk 28 sn  %28.7  calistir_bm_x86_buyuk_elf  ⚠ BÜTÇE (327.670 sn > 299 sn)
       05 dk 27 sn  %28.6  calistir_bm_x86_cok_surec_arka  ⚠ BÜTÇE (326.667 sn > 302 sn)
       03 dk 40 sn  %19.3  calistir_cekirdek_onbellek  ⚠ BÜTÇE (220.406 sn > 138 sn)
       03 dk 35 sn  %18.9  calistir_bm_x86_nic_matris  ⚠ BÜTÇE (215.280 sn > 215 sn)
       03 dk 02 sn  %16.0  calistir_bm_x86_disk_hata  ⚠ BÜTÇE (182.486 sn > 102 sn)
       03 dk 01 sn  %15.9  calistir_bm_x86_belge15  ⚠ BÜTÇE (181.085 sn > 142 sn)
       02 dk 49 sn  %14.8  calistir_bm_x86_boru  ⚠ BÜTÇE (169.032 sn > 107 sn)
       02 dk 36 sn  %13.6  calistir_bm_x86_usb_hub  ⚠ BÜTÇE (155.596 sn > 122 sn)
       02 dk 31 sn  %13.2  calistir_bm_x86_pci16  ⚠ BÜTÇE (150.570 sn > 84 sn)
       02 dk 30 sn  %13.2  calistir_bm_x86_smp_paralel  ⚠ BÜTÇE (150.270 sn > 126 sn)
       02 dk 27 sn  %12.9  calistir_bm_x86_program15  ⚠ BÜTÇE (146.736 sn > 91 sn)
       02 dk 27 sn  %12.8  calistir_bm_x86_acilis_suresi  ⚠ BÜTÇE (146.573 sn > 77 sn)
       02 dk 22 sn  %12.5  calistir_bm_x86_arac16  ⚠ BÜTÇE (142.165 sn > 130 sn)
       02 dk 07 sn  %11.2  calistir_asan_denetim  ⚠ BÜTÇE (127.288 sn > 83 sn)
       02 dk 03 sn  %10.8  calistir_bm_x86_saglamlik  ⚠ BÜTÇE (123.151 sn > 104 sn)
       01 dk 57 sn  %10.2  calistir_bm_x86_girdi15  ⚠ BÜTÇE (116.682 sn > 103 sn)
       01 dk 46 sn  % 9.3  calistir_codegen_diff  ⚠ BÜTÇE (105.648 sn > 60 sn)
       01 dk 17 sn  % 6.7  calistir_bm_x86_kapat  ⚠ BÜTÇE (76.515 sn > 60 sn)
       01 dk 08 sn  % 6.0  calistir_bm_x86_donanim  ⚠ BÜTÇE (67.981 sn > 60 sn)
       01 dk 05 sn  % 5.7  calistir_bm_x86_uefi  ⚠ BÜTÇE (65.173 sn > 65 sn)
       01 dk 01 sn  % 5.3  calistir_llvm_test  ⚠ BÜTÇE (60.765 sn > 60 sn)
       01 dk 00 sn  % 5.3  calistir_bm_x86_log  ⚠ BÜTÇE (60.387 sn > 60 sn)
       00 dk 23 sn  % 2.0  calistir_gorev_rho  bütçe yok
Geçici dizin: önce 0, sonra 0, yeni 0
```

KVM tam takımındaki dört süreçlik asal kapısının kendi süre ölçümü (1→4 vCPU):

- kvm10: 3.612× (eşik 1.50×).
- kvm20: 1.822× (eşik 1.50×).

## Bölüm 20 — Belgeler ve teslim denetimi

H14’e ARM kapıları eklendi. H9j/E3f x86 bellek ve fd ölçümleri ile güncellendi. Test altyapısı yürütücünün seçim ve hata davranışını, sabotaj envanteri hızlandırıcıya göre sessiz kalan deneyleri kaydediyor. D-490 fiziksel kontrol listesi açık. [ARM SMP mimarisi](../../belgeler/KEMGU_OS_ARM_SMP.md) · [Yol haritası](../../belgeler/KEMGU_OS_Donanim_Yol_Haritasi.md) · [Test altyapısı](../../belgeler/KEMGU_Test_Altyapisi.md) · [Sabotaj envanteri](../../belgeler/KEMGU_OS_Sabotaj_Envanteri.md)

Belgeler çalışma ağacındayken KVM -j10 tam takım rc=0. Ortak GIC/ARM, x86/ARM çekirdek, ARM ağ, kapı seçici ve bütçe denetimleri bu takımda koştu. Belge bölümünde yeni sabotaj tanımlanmadı.

```text
=== ZAMAN RAPORU: duvar saati 24 dk 11 sn · 201 kapı · kapı toplamı 3 sa 48 dk 45 sn · derleme/diğer 00 dk 00 sn ===
Geçici dizin: önce 0, sonra 0, yeni 0
```

### Kalanlar ve varsayımlar

- Ölçüm platformu Spark ve QEMU virt. 1/2/4/8 vCPU DTB topolojisi ile doğrulandı. CPU_ON ve SGI süreleri ile hızlanma oranları bu konağın yüküne bağlıdır. KVM açılışları fiziksel kartta D-490 sonucunu belirlemez. FEAT_S2FWB olası açıklamadır.
- Birincil EL2 girişli duman imajı geçti. Tam OS’nin EL2 konfigürasyonu MMU fazında istisna aldı. Desteklenen tam OS ölçümü EL1 üzerindedir. KVM VGIC, WAKER sabotajında TCGv3 ile aynı duruşu göstermedi.
- Altı eski etkin ağ tarama örneği TCG tarifinde kaldı. Eski C MCS kilit örneğinde KVM altında aralıklı eksik sayım görüldü. ARM çekirdeğinin yeni bilet kilidi ayrı deneylerle ölçüldü.
- AP yığın çakışması, kilitsiz heap ve ortak fd tablosu için korumalar ilk kullanımdan önce ölçüldü. Yerel TLBI ikilisi statik komut denetiminde reddedildi. Bu deneylerden canlı veri bozulması veya uzak eski çeviri sonucu çıkarılamaz.
- D(1b) için bağlama işlemi sürüm sayacını artırmadı. Önbellek tek FatSektor ömrünü kapsar. ARM dosya işlemleri yol tabanlı olduğundan fd yalıtımının konuk kanıtı x86 içindir. C19-001, her iki derleyicide en küçük örnekle Bölüm 17’de kaydedildi.
