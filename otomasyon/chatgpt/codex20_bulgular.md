# Dalga 20 ölçümleri

## Bölüm 1 — Taban

Spark üzerinde kullanıcı hesabıyla QEMU KVM ve TCG kullanıldı. Çalışma dizini `../kemgu-codex20`. Önce istenen `make -j10` koştu. Bu commit’te varsayılan `all` yalnızca bootstrap derleyicisine bağlı olduğu için ardından `make -j10 selfhost/konak.kem` ile üretilen dosyanın dolu olduğu doğrulandı. Derleyici tariflerine değişiklik gerekmedi.

### ARM eski dosya çağrıları

| EL0 çağıranı | Sistem çağrıları | Üretim kapısı |
|---|---|---|
| `runtime/kem_gorev.kem`, `kul_fs_test` | x8=17 ile yaz, x8=18 ile 512 baytlık tampona oku | `calistir_kem_os_arm`, FS SYSCALL fazı |
| Aynı dosyada `kul_shell` | Aynı numaralarla yaz ve oku | `calistir_kem_os_arm`, EL0 kabuk fazı |
| `tests/qemu/arm_surec_konuk.kem`, `kul_kap_dosya` | Her PID için 17/18, dönüş değeri üç bayt | `calistir_arm_smp_surec`, QMP ve host disk denetimi |

Çok çekirdek yolunda `kem_surec_hw.kem` 17/18 isteklerini BSP’ye verir. 40–54’ün ARM karşılığı bu tabanda yoktur.

Ayrı C örneklerinin doğrudan 17/18 başvuruları aşağıdadır. Bu örnekler kendi ELF tariflerini kullanır. KEMGU-OS v2 geçişinin üretim kabulü üstteki üç EL0 yolunu kapsar.

- `guvenlik_arm.c` · `calistir_guvenlik_test_arm`
- `guvenlik_bombardiman_arm.c` · `calistir_guvenlik_bombardiman_test_arm`
- `guvenlik_kalici_arm.c` · `calistir_guvenlik_kalici_test_arm`
- `guvenlik_oku_arm.c` · `calistir_guvenlik_oku_test_arm`
- `kemgu_os_arm.c` · `calistir_kemgu_os_arm`
- `kemgu_shell_el0.c` · `calistir_kemgu_os_arm`
- `metin_arm.c` · `calistir_metin_test_arm`
- `recon_shell_arm.c` · `calistir_recon_shell_test_arm`
- `shell_script_arm.c` · `calistir_shell_script_test_arm`

Sabitlenmiş ek açılışta QMP, Linux KVM vCPU istatistiği `wfe_exit_stat` değerini de okudu. İki CPU hesaplamadayken örnekler (saniye, toplam, CPU 0/1 WFE çıkışı): (0.2582, 2999, [0, 0]), (0.5067, 3098, [0, 0]), (1.0072, 3599, [0, 0]), (2.0029, 4622, [0, 0]), (4.0085, 6598, [0, 0]), (4.4976, 10000, [396, 396]). Son örnekte işi bitiren işlemcinin park döngüsü de sayılır.

### MCS açılışları

İki vCPU ve aynı MCS ELF kullanıldı. QMP kâhini konuk RAM’ini ve her vCPU’nun PC’sini okudu. Yirmi saniyeyi aşan açılışlarda 2, 4, 8, 16 ve 20 saniyede, tamamlanan açılışlarda son satırda örnek aldı. İşlenen yuvaları eski imajda yalnız iş döngüsünden çıkarken yazılır. Ana takımın eşzamanlı host yükü vardı.

**serbest 19/20.** vCPU yerleşimini Linux seçti.

| Tur | Sonuç | Son süre (sn) | Toplam | CPU 0/1 iş sayısı | CPU 0/1 PC | Tail | Node 0 ve 1 (locked, next) |
|---:|---|---:|---:|---|---|---|---|
| 1 | OK | 0.145 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 2 | OK | 0.198 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (0, '0x4000a040') · (1, '0x0') |
| 3 | OK | 0.165 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 4 | OK | 0.144 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 5 | OK | 0.165 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 6 | OK | 0.164 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 7 | OK | 0.160 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 8 | OK | 0.173 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 9 | OK | 0.174 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 10 | OK | 0.160 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 11 | Eksik | 20.002 | 6048 | [0, 5000] | 0x40000260/0x40000100 | 0x4000a100 | (1, '0x0') · (0, '0x4000a100') |
| 12 | OK | 0.130 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 13 | OK | 0.141 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 14 | OK | 0.137 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (0, '0x4000a040') · (1, '0x0') |
| 15 | OK | 0.139 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 16 | OK | 0.144 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 17 | OK | 0.126 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (0, '0x4000a040') · (1, '0x0') |
| 18 | OK | 0.132 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 19 | OK | 0.146 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 20 | OK | 0.151 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |

Eksik bir açılışın zaman dizisi (sn, toplam, CPU 0/1 PC): (2.01, 6048, '0x40000260/0x40000100'), (4.0, 6048, '0x40000260/0x40000100'), (8.01, 6048, '0x40000260/0x40000100'), (16.0, 6048, '0x40000260/0x40000100'), (20.0, 6048, '0x40000260/0x40000100').

**sabit 5/20.** İki vCPU da host CPU 8 üzerinde.

| Tur | Sonuç | Son süre (sn) | Toplam | CPU 0/1 iş sayısı | CPU 0/1 PC | Tail | Node 0 ve 1 (locked, next) |
|---:|---|---:|---:|---|---|---|---|
| 1 | Eksik | 20.006 | 7629 | [0, 0] | 0x400001a0/0x400001a0 | 0x4000a100 | (1, '0x0') · (0, '0x4000a100') |
| 2 | Eksik | 20.002 | 8211 | [0, 5000] | 0x40000260/0x40000100 | 0x4000a100 | (1, '0x0') · (0, '0x4000a100') |
| 3 | Eksik | 20.003 | 7194 | [0, 0] | 0x400001a0/0x400001a0 | 0x4000a040 | (0, '0x4000a040') · (1, '0x0') |
| 4 | Eksik | 20.012 | 6984 | [0, 0] | 0x400001a0/0x400001a0 | 0x4000a040 | (0, '0x4000a040') · (1, '0x0') |
| 5 | Eksik | 20.008 | 7061 | [0, 0] | 0x400001a0/0x400001a0 | 0x4000a100 | (1, '0x0') · (0, '0x4000a100') |
| 6 | Eksik | 20.009 | 5726 | [0, 5000] | 0x40000260/0x40000100 | 0x4000a100 | (1, '0x0') · (0, '0x4000a100') |
| 7 | Eksik | 20.006 | 6687 | [0, 0] | 0x40000198/0x400001a0 | 0x4000a100 | (1, '0x0') · (0, '0x4000a100') |
| 8 | Eksik | 20.008 | 6925 | [0, 0] | 0x400001a0/0x400001a0 | 0x4000a100 | (1, '0x0') · (0, '0x4000a100') |
| 9 | Eksik | 20.009 | 8566 | [0, 5000] | 0x40000260/0x40000100 | 0x4000a100 | (1, '0x0') · (0, '0x4000a100') |
| 10 | Eksik | 20.003 | 7575 | [0, 0] | 0x40000198/0x400001a0 | 0x4000a100 | (1, '0x0') · (0, '0x4000a100') |
| 11 | OK | 17.112 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 12 | OK | 17.433 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 13 | Eksik | 20.005 | 7113 | [0, 0] | 0x40000198/0x400001a0 | 0x4000a040 | (0, '0x4000a040') · (1, '0x0') |
| 14 | OK | 19.603 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 15 | Eksik | 20.005 | 6782 | [0, 5000] | 0x40000260/0x40000100 | 0x4000a100 | (1, '0x0') · (0, '0x4000a100') |
| 16 | Eksik | 20.007 | 6927 | [0, 0] | 0x400001a0/0x400001a0 | 0x4000a040 | (0, '0x4000a040') · (1, '0x0') |
| 17 | Eksik | 20.004 | 6997 | [0, 0] | 0x400001a0/0x400001a0 | 0x4000a040 | (0, '0x4000a040') · (1, '0x0') |
| 18 | OK | 17.702 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 19 | OK | 18.864 | 10000 | [5000, 5000] | 0x40000500/0x40000100 | 0x0 | (1, '0x0') · (0, '0x4000a100') |
| 20 | Eksik | 20.005 | 8733 | [0, 5000] | 0x40000260/0x40000100 | 0x4000a100 | (1, '0x0') · (0, '0x4000a100') |

Eksik bir açılışın zaman dizisi (sn, toplam, CPU 0/1 PC): (2.0, 1623, '0x40000198/0x400001a0'), (4.01, 2288, '0x400001a0/0x400001a0'), (8.01, 3625, '0x400001a0/0x400001a0'), (16.01, 6291, '0x40000198/0x400001a0'), (20.01, 7629, '0x400001a0/0x400001a0').


### Ölçümlü tam takım

**kvm -j10, rc=0**

```text
=== ZAMAN RAPORU: duvar saati 26 dk 10 sn · 203 kapı · kapı toplamı 3 sa 58 dk 44 sn · derleme/diğer 01 dk 24 sn ===
       07 dk 29 sn  %28.6  calistir_bm_x86_ekran_fare
       06 dk 46 sn  %25.9  calistir_bm_x86_dosyalar
       06 dk 40 sn  %25.5  calistir_bm_x86_ag_saglamlik_self_aktarim
       06 dk 29 sn  %24.8  calistir_bm_x86_ps2_irq_self
       06 dk 21 sn  %24.2  calistir_bm_x86_tftp_teshis
       06 dk 19 sn  %24.2  calistir_bm_x86_cok_surec_cocuk
       05 dk 28 sn  %20.9  calistir_bm_x86_v1_tam
       05 dk 18 sn  %20.3  calistir_bm_x86_duzenle
       05 dk 18 sn  %20.3  calistir_bm_x86_kaynak_editor
       05 dk 12 sn  %19.9  calistir_bm_x86_tcp_kayip
       05 dk 12 sn  %19.8  calistir_bm_x86_kaynak_cocuk
       05 dk 05 sn  %19.4  calistir_kem_os_pc_matris_gpt
       05 dk 05 sn  %19.4  calistir_kem_os_pc_matris_mbr
       05 dk 01 sn  %19.2  calistir_bm_x86_ps2_irq_c
       04 dk 52 sn  %18.6  calistir_bm_x86_uefi_kabuk
       02 dk 42 sn  %10.3  calistir_cekirdek_onbellek  ⚠ BÜTÇE (162.349 sn > 138 sn)
       01 dk 29 sn  % 5.6  calistir_asan_denetim  ⚠ BÜTÇE (88.679 sn > 83 sn)
       01 dk 17 sn  % 4.9  calistir_codegen_diff  ⚠ BÜTÇE (77.026 sn > 60 sn)
       00 dk 19 sn  % 1.2  calistir_gorev_rho  bütçe yok
  disk: build 554M · boş 210 GiB
Disk build: önce 3481600 B, sonra 580685824 B, büyüme +577204224 B
Geçici dizin: önce 0, sonra 0, yeni 0
```

**tcg -j10, rc=0**

```text
=== ZAMAN RAPORU: duvar saati 24 dk 30 sn · 202 kapı · kapı toplamı 3 sa 51 dk 37 sn · derleme/diğer 00 dk 00 sn ===
       07 dk 28 sn  %30.5  calistir_bm_x86_ekran_fare
       06 dk 48 sn  %27.8  calistir_bm_x86_ps2_irq_self
       06 dk 47 sn  %27.7  calistir_bm_x86_dosyalar
       06 dk 45 sn  %27.5  calistir_bm_x86_ag_saglamlik_self_aktarim
       06 dk 21 sn  %25.9  calistir_bm_x86_tftp_teshis
       05 dk 57 sn  %24.3  calistir_bm_x86_cok_surec_cocuk
       05 dk 30 sn  %22.5  calistir_kem_os_pc_matris_gpt
       05 dk 26 sn  %22.1  calistir_kem_os_pc_matris_mbr
       05 dk 18 sn  %21.6  calistir_bm_x86_v1_tam
       05 dk 12 sn  %21.2  calistir_bm_x86_kaynak_editor
       05 dk 09 sn  %21.0  calistir_bm_x86_tcp_kayip
       05 dk 07 sn  %20.9  calistir_bm_x86_kaynak_cocuk
       05 dk 07 sn  %20.9  calistir_bm_x86_ps2_irq_c
       04 dk 58 sn  %20.3  calistir_bm_x86_apic
       04 dk 38 sn  %18.9  calistir_bm_x86_v1_kesinti
       02 dk 42 sn  %11.0  calistir_cekirdek_onbellek  ⚠ BÜTÇE (162.249 sn > 138 sn)
       01 dk 25 sn  % 5.8  calistir_asan_denetim  ⚠ BÜTÇE (84.959 sn > 83 sn)
       01 dk 08 sn  % 4.6  calistir_codegen_diff  ⚠ BÜTÇE (68.221 sn > 60 sn)
       00 dk 15 sn  % 1.0  calistir_gorev_rho  bütçe yok
  disk: build 556M · boş 210 GiB
Disk build: önce 580747264 B, sonra 581963776 B, büyüme +1216512 B
Geçici dizin: önce 0, sonra 0, yeni 0
```

| ARM QEMU kapısı | KVM koşumu (sn) | TCG koşumu (sn) |
|---|---:|---:|
| calistir_arm_smp | 21.33 | 13.99 |
| calistir_arm_smp_bellek | 6.01 | 4.16 |
| calistir_arm_smp_ipi | 8.79 | 5.87 |
| calistir_arm_smp_kilit | 6.43 | 5.20 |
| calistir_arm_smp_paralel | 25.89 | 14.70 |
| calistir_arm_smp_saglamlik | 10.62 | 7.65 |
| calistir_arm_smp_surec | 5.39 | 4.70 |
| calistir_arm_smp_tlb | 4.76 | 4.14 |
| calistir_arm_zaman_orani | 8.09 | 6.57 |
| calistir_kem_os_arm | 8.74 | 7.94 |
| calistir_kem_os_arm_ag | 33.91 | 28.18 |
| calistir_qemu_smoke | 0.23 | 0.19 |
