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

## Bölüm 2 — MCS devri ve ilerleme

Tabandaki 203 ve 202 hedef arasındaki tek kayıt farkı calistir_uart_merhaba_bare_metal oldu. İlk derlemede bu bağımlılık için zaman satırı vardı. İkinci koşuda yeniden ölçülmedi.

Serbest yerleşimdeki eksik açılışta son 18 saniye boyunca CPU1 5000 işi bitirmişti. CPU0 PC 0x40000260, sayac 6048, tail CPU0 düğümü, CPU0.next sıfırdı. Makine kodu bu PC’yi açma yolunda halef bağlantısını bekleyen döngüye yerleştiriyor. Eski CAS, STLXR rezervasyonu kaybettiğinde bunu yeni bir halefin kanıtı sayıyordu. Kuyruğun gerçek değeri aynıysa yeni CAS rezervasyonu yeniden alır. Tek CPU yerleşiminde ise eksik 15 turun 15’inde toplam ardışık QMP okumaları arasında ilerledi. Dolayısıyla burada çalışma diliminin beklemede tüketilmesi de ayrı bir etkendi.

İlerleyen sayacın bekleyen PC’lerle beraber görülmesi önalınan kilit tutucuyu ayırt eder. Yayınlanmış serbest bayrağa karşın aynı bekleyişin sürmesi kaçan uyandırma lehine olurdu. İş toplamından az ortak sayım iki eşzamanlı sahip için belirti olurdu. Taban örneğinde eksik ilerlemeyle bitmiş iş yuvaları arasında karşılaştırma, yuvalar yalnız CPU işi bitince yazıldığı için yapılamaz. Kalıcı bekleyişte görülen tail ve bitmiş halef yanlış CAS yorumunu destekledi.

Düğüm bağlantısı ve devir SEV yayımlar. Bekleyen CPU WFE’den sonra koşulu yeniden okur. CNTKCTL_EL1 sanal sayaç olay akışı sayesinde süre sınırı karşı taraf çalışmasa da tekrar kontrol edilir. Her işlemci hatayı ayrı yuvaya yazar, BSP edinme ve halef bekleme süre aşımlarını ayrı kodla bildirir. MMU düzeni ve D-490 kuyruk örneğindeki önbellek bakım komutları korundu. [Arm Generic Timer, olay akışı](https://developer.arm.com/-/media/Arm%20Developer%20Community/PDF/Learn%20the%20Architecture/Generic%20Timer.pdf)

| Hız | Yerleşim | OK | Min sn | Medyan sn | Maks sn |
|---|---|---:|---:|---:|---:|
| kvm | serbest | 100 | 0.096 | 0.124 | 0.154 |
| kvm | sabit | 100 | 0.101 | 0.126 | 0.157 |
| tcg | serbest | 100 | 0.064 | 0.093 | 0.134 |
| tcg | sabit | 100 | 0.081 | 0.095 | 7.025 |

Sabitlenmiş KVM profilinde (sn, toplam, CPU0/1 WFE çıkışları): (0.1213, 1264, [2928, 0]), (0.1758, 6307, [4371, 1444]), (0.2106, 10000, [9222, 3368]), (0.2423, 10000, [13081, 16949]). Nihai örnek park döngüsünü de içerir.


İki edinme DMB’si çıkarılan KVM imajında 100 turda 0 eksik sonuç. Bu imajda atomik SWAP’ın LDAXR edinmesi ve önbellek bakım DSB’leri ayrıca mevcuttur. Zaman aşımı deneyi iki imajda aynı yayımlanmayan bayrağı bir saniye bekletti. Tanı açıkken CPU0=1 ve CPU1=1 elde edildi. Yalnız bildirimi kaldırınca tanı kâhini rc=1 verdi. Her iki imajda genel sayım kapısı zaten kırmızıydı.

## Bölüm 3 — İki host CPU üzerinde sekiz vCPU

Her vCPU iş parçacığının Linux CPU kümesi QMP thread-id ve sched_getaffinity ile {8,9} olarak doğrulandı. İlk imajda iki tur geçti. Üçüncü tur 20,018 saniyede yalnız 4786/16384 işe ulaşmıştı. QMP yerel ilerlemeyi [1205,396,1205,396,396,396,396,396] okudu. Ortak sayım ve yerel yazımlar aynıydı. Son sayaç zaman sınırına yetişmedi.

İlk boş-makine 20/20 sonucunda tepe 0,945 sn idi. Altı saniyelik aday sınır eşzamanlı kapılarda 8097 artışta kesildi, kayıp yoktu. Yüklü kalibrasyonda LDAR/WFE ile en uzun tamamlanmış deneme 6,739 sn. Sonraki seride 12,071 sn içinde 15260 artış görüldü. Son sürüm sunulan bileti LDAXR ile dışlama gözlemcisine kaydeder. Deneyde BSP ve AP son bildirim için WFE kullanır. Aşağıdaki 20 tur bu sürümdendir. Kilit, bilet sunuluncaya kadar WFE ile bekliyor. Bırakma mevcut STLR/DSB/SEV yolunda. Bekleyen CPU geçici olarak sayaç olay akışını etkinleştirip kendi CNTKCTL_EL1 ayarını geri yüklüyor. Böylece IRQ maskeliyken bile kilidin ölümcül zaman aşımı kontrol edilebiliyor. BSP ve AP’lerin 2048’er işi, seri sayım ve ayrı QMP fiziksel bellek okumalarıyla karşılaştırıldı. Ayrıca host 16384 bileti sırasıyla okudu. TCG’de sayısal FIFO testi geçti. Fiziksel aşırı abonelik ölçümünün kapsamı KVM.

| Tur | Son satıra süre (sn) | CPU 0–7 en uzun edinme beklemesi (ms) |
|---:|---:|---|
| 1 | 0.174 | 6.8321, 6.8321, 9.1662, 6.5377, 6.5378, 6.8385, 9.1678, 9.1583 |
| 2 | 0.057 | 0.0003, 0.0000, 0.0011, 0.0000, 0.0000, 0.0035, 0.0001, 0.0000 |
| 3 | 0.196 | 11.3829, 11.3793, 7.3841, 11.3839, 7.3825, 11.3829, 13.8856, 11.3820 |
| 4 | 0.176 | 10.3202, 10.3202, 13.1778, 10.3057, 10.3232, 13.1779, 6.7544, 13.1840 |
| 5 | 0.067 | 0.0003, 0.0001, 0.0036, 0.0001, 0.0001, 0.0001, 0.0000, 0.0000 |
| 6 | 0.649 | 16.9828, 17.5250, 17.5590, 16.7161, 12.4857, 16.9830, 16.0080, 13.8303 |
| 7 | 0.189 | 16.8074, 14.1172, 12.8696, 16.8049, 16.1928, 15.6004, 15.1211, 12.8659 |
| 8 | 0.167 | 11.8803, 11.8742, 10.5894, 12.2196, 11.8755, 9.9673, 11.8836, 10.0044 |
| 9 | 0.230 | 3.1497, 3.1517, 3.1507, 3.1418, 3.1503, 3.1427, 3.1571, 3.1558 |
| 10 | 0.148 | 10.2406, 11.9161, 10.2411, 10.2403, 10.2454, 10.1967, 9.4663, 11.9155 |
| 11 | 0.192 | 3.6402, 3.6616, 3.6640, 3.6518, 3.6290, 3.6483, 3.6401, 3.6506 |
| 12 | 0.179 | 8.1718, 8.6717, 8.6714, 8.1639, 8.6714, 8.6772, 8.6754, 11.4812 |
| 13 | 0.208 | 12.6172, 11.0134, 10.9972, 12.6092, 12.6174, 8.1041, 8.1065, 12.6031 |
| 14 | 0.159 | 3.3283, 3.2973, 3.3202, 3.3098, 3.3062, 3.3108, 3.3067, 3.3124 |
| 15 | 0.071 | 0.0003, 0.0000, 0.0001, 0.0025, 0.0000, 0.0000, 0.0000, 0.0000 |
| 16 | 0.221 | 12.1690, 12.1686, 12.8108, 9.1278, 9.8238, 9.1156, 12.8211, 9.8332 |
| 17 | 0.160 | 12.5937, 12.7884, 12.7890, 11.2049, 12.5930, 12.8041, 9.2763, 11.2060 |
| 18 | 0.169 | 10.0476, 10.0470, 10.1922, 10.0476, 13.6402, 10.1923, 10.1925, 10.0476 |
| 19 | 0.247 | 8.0466, 7.4711, 8.5473, 8.5503, 7.8978, 8.0433, 8.7283, 11.2809 |
| 20 | 0.050 | 0.0062, 0.0001, 0.0024, 0.0021, 0.0000, 0.0001, 0.0000, 0.0001 |

Ayrıca ortak kapılarla birlikte son sürüm 20/20, en uzun tur 0.201 sn.

En uzun kalibrasyon koşumu 0.649 sn. Sabitlenmiş kapıda konuk bitişi için 20 sn, derleme ve 20 açılış dahil hedef için 60 sn ayrıldı. Kuyruk bırakmasında STLR yerine STR kullanan ayrı sayısal imajda 20 tam sayım, deney rc=0. DSB ve SEV varlığını korudu. Üretim kilitleri deneyin dışında normal bırakmayı kullandı.

## Bölüm 4 — KVM üzerinde iki çekirdekte canlı çeviri

BSP iki ayrılmış 4 KiB çerçeveyi kullandı. AP ilk B sözcüğünü okudu. Ardından 1000 kez geçersiz PTE, bariyer ve TLBI, yeni PTE, bariyer ve TLBI sırası uygulandı. BSP her turda AP onayını bekledi. QMP baştaki sözcüğü, iki çerçevenin adresini ve AP’nin 1000 gözlemini bağımsız okudu. İki imajın tek yapılandırma farkı deney kipiydi. Çerçeveler sadece deneyin sonunda, yayınlı temizlikten sonra geri verildi.

- KVM iki vCPU, A=0x400c0000, B=0x400c1000, 1000 teslim, eski okuma=0, A/B=500/500
- KVM yerel TLBI, 1000 PAR_EL1 çevirisi, eski=0, güncel=1000

Yerel karşılaştırmada AP güncel çeviri adresini AT S1E1R / PAR_EL1 ile okudu. Hedef sayfadan veri yükleme sabotajı uygulanmadı. Bu ölçüm eski bir veri yükleme sayısı vermez. TLB girdisinin konuk bağlam değişiminde veya başka bir doldurmada elenmesi, AT sorgusunun tablo yürüyüşü yapması olasıdır. TCG fiziksel TLB gözlemi sağlamaz. Mevcut sayısal TLB kapısı TCG ve KVM’de geçti.

## Bölüm 5 — Tam çekirdeğe EL2 girişi

İlk koşumda beklenen 0x80000000 denemesinden sonra 0x50000000 adresinde ikinci bir Data Abort görüldü. QEMU istisna izinde EL2 → EL2, ESR 0x96000010, FAR 0x50000000, ELR 0x400bcb80 kaydedildi. Seri tanının FAR_EL1 okuması 0 verdi. Sayfa tablosu kurulduğunda işlemci hâlâ EL2 adres çevirisini kullanıyordu.

Giriş artık HCR.RW, sayaç erişimi ve ofseti, VTTBR, SCTLR_EL1, GIC sistem yazmaçları ve EL1h yığın/dönüş durumunu kuruyor. TCG GICv2/v3 için reset PSTATE EL2 ve son PSTATE EL1 QMP ile okundu. Aynı imajın EL1 girişinde v2/v3 TCG ve v3 KVM bütün OS fazlarını geçti. HCR.RW çıkarılmış kopyada son seri satırı gelmedi. QEMU ilk Undefined Instruction için ESR 0x3a000000, ELR 0x40080090 ve EL2 vektör adresi 0x200 bildirdi.

Eski kernel.elf ile ayrı EL2 duman denetimi ilk koşuda kırmızıydı. ELF kuralına giriş assembly bağımlılığı eklendi. Yeniden bağlanan ELF ve zaman oranı kapısı geçti. KVM tam takım -j10 rc=0, 24:39.

## Bölüm 6 — ARM virtio-blk üzerinde bölüm tablosu

Her 512 B sektör isteği aygıt kapasitesine sınırlandı. GPT ve MBR, x86’da kullanılan aynı kimlik/CRC ayrıştırıcısından geçiyor. Konuk bölüm tablosu gördüğünde ham sektör yazma ve minifs biçimleme gösterisine girmiyor. Host sfdisk JSON ile numara, LBA ve boyu kıyasladı.
- tcg mbr konuk/host=[(1, 2048, 131072), (2, 133120, 8192)]
- tcg gpt konuk/host=[(1, 2048, 131072), (2, 133120, 8192)]
- tcg GPT başlık CRC hatası reddedildi
- kvm mbr konuk/host=[(1, 2048, 131072), (2, 133120, 8192)]
- kvm gpt konuk/host=[(1, 2048, 131072), (2, 133120, 8192)]
- kvm GPT başlık CRC hatası reddedildi

Birincil GPT başlığında yalnız CRC baytı değiştirildi. Üretim imajı reddetti. Ayrı imajda başlık CRC karşılaştırması çıkarıldı; konuk bölüm listesini bitirdiği için aynı kâhin kırmızı oldu.

## Bölüm 7 — VFS ortak dosyası ve x86 fark ölçümü

Özgün x86 VFS dosyasında 1537 satır, 95 işlev, iki x86 satıriçi assembly bloğu ve 7 ayrı kxs çağrısı vardı. Yeni ortak kaynakta FAT okuma planı, hata eşleme, yol çözümü ve dosya komutları birlikte kullanılıyor. İki x86 assembly bloğu aygıt ve süreç bağlayıcısında kaldı. Aynı kaynaklarla tip denetimi yapıldı. Önce ve sonra aynı hedefler koştu.

`calistir_bm_x86_cok_surec` `calistir_bm_x86_disk` `calistir_bm_x86_disk_hata` `calistir_bm_x86_dosyalar` `calistir_bm_x86_kabuk` `calistir_bm_x86_kabuk14` `calistir_bm_x86_kabuk14_1` `calistir_bm_x86_kabuk14_6` `calistir_bm_x86_ramdisk` `calistir_bm_x86_surec` `calistir_bm_x86_surec_abi` `calistir_bm_x86_uefi_kabuk` `calistir_bm_x86_smp_surec_kabuk14` `calistir_bm_x86_smp_surec_dosyalar`

| Ölçüm | Taşınmadan önce | Taşındıktan sonra |
|---|---|---|
| 50 tekrar | ✓ 50 tekrar: 45415 boş çerçeve; süreç heap +0; kabuk heap 3083312 → 3148896 bayt | ✓ 50 tekrar: 45415 boş çerçeve; süreç heap +0; kabuk heap 3083312 → 3148896 bayt |
| 50 tekrar | ✓ 50 tekrar: 45467 boş çerçeve; süreç heap +0; kabuk heap 2755264 → 2886432 bayt | ✓ 50 tekrar: 45467 boş çerçeve; süreç heap +0; kabuk heap 2755264 → 2886432 bayt |
| ✓ 100 çocuk, aynı VA için 2 farklı fiziksel sayfa, 45415 boş çerçeve | 9 | 8 |
| ✓ 100 çocuk, aynı VA için 2 farklı fiziksel sayfa, 45467 boş çerçeve | 10 | 9 |
| ✓ 100 çocuk, aynı VA için 3 farklı fiziksel sayfa, 45415 boş çerçeve | 1 | 2 |
| ✓ 100 çocuk, aynı VA için 3 farklı fiziksel sayfa, 45467 boş çerçeve | 0 | 1 |

Komut adı, heap artışı ve toplam bayt üçlülerinden 306 eşleşti. Yalnız önce 11, yalnız sonra 10. Komut başına tüm ara heap örneklerinde birebir aynılık gösterilemedi. Aynı derlemenin yinelenen oturumlarında da komut başına birden fazla değer ölçüldü. Serbest çerçeve ve süreç heap ölçümleri yukarıda. Tüm hedeflerin çıkış kodu sıfır. ROFS → IO sabotajında yazdene.elf beklenen -30 değerini alamadı ve 23 ile çıktı.

## Bölüm 8 — ARM FAT32 ve ortak VFS

GPT üzerinde /GIRDI/HOST.BIN dosyası birden çok kümeye yayılıyor. Konuk, ortak VFS okuma planıyla okuyup her baytı 0x55 ile XOR’layarak /KONUK.BIN dosyasına yazdı. TCG ve KVM’de bağımsız mcopy karşılaştırması 8193/8193 bayt geçti. Bölümlenmemiş minifs normal açılışta çalıştı. Ayrı imajda yalnız FAT sektörlerinin yazıldığı aşama çıkarıldı. Konuk yazmayı tamamladığını bildirdiği halde host dosyayı okuyamadı (mcopy rc=1).

## Bölüm 9 — ARM dosya ABI v2

SVC çağrı numarası x8, sırasıyla ilk üç argüman x0, x1, x2 ve sonuç x0. BSP, hizmet süresince çağıranın TTBR değerini seçiyor. Kullanıcı aralığı, taşma ve her kapsanan sayfanın EL0 okuma/yazma izni denetlendi. On altı fd yuvası ve cwd için ayrılan ham alan süreçle birlikte serbest kalır. ABI tablosu denetimi gerçek ARM dağıtıcı ve sarmalayıcılar için 40–54 aralığını, x86 için 59 çağrıyı kontrol etti. Eski 17/18 hizmeti kendi dalında kaldı. Sayfa sonuna sekiz bayt kala başlayan 32 baytlık bilgi isteği EFAULT döndü. Çekirdek belleği okumaya yönelik koruma kaldırma sabotajı uygulanmadı. Ayrı imajda aynı ret yolunun hata kodu EFAULT yerine EINVAL yapıldığında konuk ARM ABI CIKIS c (12) bildirdi.

| No | Çağrı | Argüman sayısı | Argümanlar (x0–x2) | Sonuç (x0) |
|---:|---|---:|---|---|
| 40 | abi_surumu | 0 | | 2 |
| 41 | ac | 2 | Yol, kip | Dosya tanımlayıcısı |
| 42 | kapat | 1 | fd | 0 |
| 43 | oku | 3 | fd, tampon, bayt kapasitesi | Okunan bayt, 0 dosya sonu |
| 44 | yaz | 3 | fd, tampon, bayt sayısı | Yazılan bayt |
| 45 | konumla | 3 | fd, işaretli ofset, kaynak 0 baş / 1 konum / 2 son | Yeni konum |
| 46 | bilgi | 2 | Yol, 32 baytlık Bilgi tamponu | 0 |
| 47 | dizin_oku | 3 | Dizin fd'si, tampon, bayt kapasitesi | Yazılan bayt, 0 dizin sonu |
| 48 | olustur_dizin | 1 | Yol | 0 |
| 49 | sil | 1 | Dosya yolu | 0 |
| 50 | sil_dizin | 1 | Boş dizin yolu | 0 |
| 51 | yeniden_adlandir | 2 | Eski ve yeni dosya yolu | 0 |
| 52 | calisma_dizini_al | 2 | Tampon, bayt kapasitesi | NUL hariç bayt sayısı |
| 53 | calisma_dizini_degistir | 1 | Dizin yolu | 0 |
| 54 | esitle | 0 | | 0 |

## Bölüm 10 — Süreçler arası fd yalıtımı

Her süreçte son dosya hizmetinin sahibi BSP (1). Çalışan CPU maskelerinin birleşimi tek çekirdekte 0x1, dört çekirdekte 0xf. Dört bağımsız fd taban adresi ve her test açılışında hostta 4 × 16 bayt doğrulandı. BSP istekleri tek tüketir. Planlayıcı kilidini almadan dosya ve virtio işlemi biter, sonra hazır kuyruğu kilidi alınır. Bu yüzden ikinci bir VFS kilidi gerekmedi. Deney imajında kurulum iki sürece aynı boş tabloyu verdi. Sahiplik denetimi ikinci kabulü ARM FD KURULUM HATA ile durdurdu. Ek VFS kilidi seçilmediğinden kilit kaldırma sabotajı uygulanabilir değildi. İlk tam koşumda x86 ELF paketleyicisi test/kullanici kökündeki ARM sarmalayıcısını da derledi (AS001). Sarmalayıcı ARM runtime dizinine taşındı. Aynı ABI ve dosya kapılarıyla yeniden çalıştırıldı. Ara regresyon KVM -j10 1674 sn, rc=0.

### C20-001 — FatGirdi dönüşünün LLVM gösterimi

Tekrar üretmek için aşağıdaki kaynağı `ornek.kem` olarak kaydedin. `build/kemgu --llvm --mimari aarch64 ornek.kem` ve `build/codegen --llvm --mimari aarch64 ornek.kem` komutlarındaki `fat_girdi` bildirimini karşılaştırın.

```kem
kullan drivers::fs::fat32_bpb::{ FatGirdi, fat_girdi };
işlev main() -> tam32 {
    değişken b: Dizi<dtam8> = [];
    eşleş fat_girdi(b,0) { FatGirdi::Bozuk => { ver 0; } _ => { ver 1; } }
}
```

Beklenen dönüş yerleşimi bir i8 ve bir i64 alanıdır. C yolunda LLVM bildirimi `%FatGirdi` ve tanımı `type { i8, i64 }`. Self-host aynı dönüşü `{i8, i64}` olarak açtı. Mevcut metin karşılaştırması 771/771 işlevde bu tek adı farklı buldu. Kapı, bir taraf alanları açık yazdığında dönüş yerleşimini karşılaştırıyor. Son alanı i32 olarak değiştiren sayısal deneme yine farklı bulundu. Self-host birleşik ARM IR clang ile nesneye dönüştü. Self-host imajı TCG ve KVM’de 8193/8193 baytı mtools ile doğruladı. Parite kapısında 39/39 birim ve parça geçti, 344 işlev ve 21 küresel iki IR'da da bulundu.

### Yüklü tam takımda TCG MCS ilerlemesi

İkinci tam koşumda tek host CPU’ya sabit TCG grubunun 35. açılışı 20 saniyede bitmedi. 2, 4, 8, 16 ve 20 saniye örneklerinde sayacın sırasıyla 779, 1441, 2782, 5469 ve 6798 olduğu görüldü. Aynı koşumda diğer üç grupta 100/100 açılış tamamlandı. Yalnız bu MTTCG yerleşiminde kâhin bir ölçüm döneminde önceki dönemden daha fazla iş yapıldığını QMP ile doğrularsa en çok iki ek dönem tanır. Durmuş sayaç yeni süre kazanamaz. Sayısal kabul koşulları toplam 10000 ve CPU başına 5000 olarak korunur.

## Bölüm 11 — ARM dosya kabuğu

Bölümlü olağan açılışta PL011 seri istemi ortak kd_komut_yol işlevini kullanır. pwd, mkdir, cd, yaz, cat, cp, mv, ls, sil ve rmdir aynı oturumda çalıştırıldı. mcopy ile SON.TXT içinde Merhaba ARM okundu. mdir kaynak ILK.TXT, KOPYA.TXT ve BOS girdilerinin kaldırıldığını doğruladı. Kaynağın silinmediği ayrı imajda hedef içeriği doğru kalmasına rağmen ALT/ILK.TXT denetimi kırmızı oldu.

## Bölüm 12 — Spark donanım ölçümü

earlycon ve konsollar: ['console=tty0', 'earlycon=uart,mmio32,0x16A00000', 'console=tty0', 'console=ttyS0,921600']
/sys/class/tty/ttyS0/type 7
/sys/class/tty/ttyS0/line 0
/sys/class/tty/ttyS0/iomem_base 0x16A00000
/sys/class/tty/ttyS0/iomem_reg_shift 2
/sys/class/tty/ttyS0/io_type 3
/sys/class/tty/ttyS0/uartclk 26000000
/sys/class/tty/ttyS0/port 0x0
/sys/class/tty/ttyS0/irq 45
/sys/class/tty/ttyS0/flags 0x30000000
/sys/class/dmi/id/sys_vendor NVIDIA
/sys/class/dmi/id/product_name NVIDIA_DGX_Spark
/sys/class/dmi/id/board_name P4242
/sys/class/dmi/id/bios_vendor American Megatrends International, LLC.
/sys/class/dmi/id/bios_version 5.36_0ACUM018
/sys/class/tty/ttyS0/device/firmware_node /sys/devices/LNXSYSTM:00/LNXSYBUS:00/MTKI0511:00
/sys/class/tty/ttyS0/device/driver /sys/bus/serial-base/drivers/port
System RAM satırları ['00000000-00000000 : System RAM', '00000000-00000000 : System RAM', '00000000-00000000 : System RAM', '00000000-00000000 : System RAM', '00000000-00000000 : System RAM', '00000000-00000000 : System RAM', '00000000-00000000 : System RAM', '00000000-00000000 : System RAM']
çevrimiçi RAM blokları 1023 boyut 0x8000000 en düşük blok başlangıcı 0x80000000
/sys/firmware/acpi/tables/SPCR mevcut True okunabilir False
/sys/firmware/acpi/tables/FACP mevcut True okunabilir False
/sys/firmware/acpi/tables/APIC mevcut True okunabilir False
/sys/firmware/acpi/tables/SRAT mevcut False okunabilir False
CPU çevrimiçi 0-19
/sys/devices/system/cpu/cpu0/regs/identification/mpidr_el1 FileNotFoundError
/sys/devices/system/cpu/cpu0/topology/core_id 0
/sys/devices/system/cpu/cpu0/topology/cluster_id 56
/sys/devices/system/cpu/cpu0/firmware_node/path \_SB_.SYSM.PKG0.CLU0.CPU0
/sys/firmware/efi/systab mevcut True okunabilir False
/sys/firmware/devicetree/base mevcut False okunabilir False
/sys/firmware/memmap mevcut False okunabilir False
/sys/firmware/efi/memmap mevcut False okunabilir False
/sys/kernel/debug/psci mevcut dizin izni yok okunabilir False

Yönetici yetkisi gerektiren SPCR, FADT, MADT ve fiziksel bellek haritası komutları, alan açıklamalarıyla ARM64_Fiziksel_Donanim_Kontrol_Listesi.md dosyasındadır. Bu komutlar çalıştırılmadı.

## Bölüm 13 — 16550 MMIO32

Taban 0x16a00000, kayma 2, LSR 0x16a00014, THR 0x16a00000. Mock THRE bitini yalnız üçüncü okumada verdi. 0x00, 0x7f ve 0xff değişmeden yazıldı. Kayma 0 ile ilk okumada mock adres eşitliği kırmızı oldu. Bare-metal AArch64 nesnesi clang ile ayrıca derlendi. Firmware hız ayarı varsayımı kart kontrol listesinde.

## Bölüm 14 — Spark kuyruk imajı

ELF giriş=0x40200000, LSR=0x16a00014, THR=0x16a00000, kaynak DC/DSB=2/4, nesne DC/DSB=30/32, build/spark-kontrol/smp_queue.elf
ELF giriş=0x100200000, LSR=0x16a00014, THR=0x16a00000, kaynak DC/DSB=2/4, nesne DC/DSB=30/32, build/d20/14/yuksek/smp_queue.elf
Kuyruk kaynak kodundaki iki cache bakımı ve dört DSB dizisi korundu. Bayrakla verilen yükleme tabanı eksik olduğunda hedef açık hata verdi. QEMU UART tabanlı negatif ELF içinde THR=0x9000000 ve LSR=0x9000014 görüldü. Yazmaç kayması doğru kalsa da host adres karşılaştırması kırmızı oldu. Gerçek yükleme tabanı, CPU_ON hedefi ve PSCI yöntemi fiziksel doğrulama gerektirir.

## Bölüm 15 — Bağlama nesli ve FAT32 önbelleği

tcg QMP nesiller 1/2/3, dizin maskeleri 1/2, çözüm 1/2
kvm QMP nesiller 1/2/3, dizin maskeleri 1/2, çözüm 1/2
x86 yazılabilir bağlama QMP nesli 7 → 8, ikinci istek sabit
A bölümünde önceden doldurulan aynı FatSektor nesnesi B kökü seçilince yeniden çözüldü. İki bölümün dizinleri hostta bağımsız okundu. Sabotaj: kvm QMP nesiller 0/0/1, dizin maskeleri 1/1, çözüm 1/1. Aynı eski dizin görünümü nedeniyle kâhin kırmızı oldu. İlk tam takımda sıfır uyarı kapısı Spark UART için zorunlu derleme tanımlarını almıyordu. Aynı dosya mock hedefiyle aynı taban ve kaymayla derlendi. Tam takım başlangıç/bitiş: 2026-11-29T23:36:36+03:00 / 2026-11-30T00:02:28+03:00, rc=0.

## Bölüm 16 — Ağ yalıtımı ve H13r kayıtları

QEMU ağ topolojisi bir virtio NIC, hub 20 ve paketi iletmeyen yerel AF_UNIX alıcısı içeriyordu. Fiziksel arayüz, TAP, SLIRP ve IP soketi yoktu. İlk tek uçlu hub paketi kaydetti ama TX halkasını tamamlamadı. Yerel alıcı eklendiğinde konuk TX tamamlanması, alıcıdaki baytlar ve pcap ayrı ayrı doğrulandı. TCG ve KVM pcap dosyalarının her birinde sabit hedefli tek deneysel Ethernet çerçevesi vardı. 60 baytın tamamı bağımsız host beklentisiyle eşleşti. Bu gözlem yalnız sabit çerçeve deneyine aittir. Altı tarama/keşif/pentest hedefi için yürütücü taşıması ve hedef başına TCG/KVM/pcap kanıtı eksiktir. H13r için S238, S239 ve S240 dalga 18 envanterinde red kanıtıyla kayıtlı. Bu dalgada korumalar açıkken calistir_kem_os_ayristirici ve calistir_bm_x86_ag_saglamlik koşuldu. Ağ ayrıştırıcılarının güvenlik kontrollerini kaldıran üç negatif bu dalgada tekrar çalıştırılmadı.

## Bölüm 17 — Son regresyon

| Koşum | Taban süre | Son süre | Son kapı sayısı | ARM kapı sayısı | ARM kapı süre toplamı |
|---|---:|---:|---:|---:|---:|
| kvm-10 | 26:10 | 27:59 | 215 | 23 | 8:35 |
| tcg-10 | 24:30 | 25:20 | 215 | 23 | 6:25 |
| kvm-20 | — | 20:13 | 215 | 23 | 7:37 |

ARM süreleri saniye cinsindendir. Paralel kapı sürelerinin toplamı duvar süresini aşabilir.

| ARM hedefi | Taban KVM | Taban TCG | Son KVM -j10 | Son TCG -j10 | Son KVM -j20 |
|---|---:|---:|---:|---:|---:|
| calistir_arm_ag_yalitim | — | — | 17.42 | 14.43 | 15.00 |
| calistir_arm_bag_nesli | — | — | 18.68 | 19.55 | 16.81 |
| calistir_arm_blok_bolum | — | — | 5.73 | 2.87 | 5.51 |
| calistir_arm_fat32 | — | — | 19.90 | 15.47 | 15.59 |
| calistir_arm_fat_kabuk | — | — | 4.27 | 2.37 | 4.66 |
| calistir_arm_fd | — | — | 22.73 | 17.14 | 20.35 |
| calistir_arm_fd_yalitim | — | — | 27.79 | 25.93 | 27.94 |
| calistir_arm_mcs_ilerleme | — | — | 109.98 | 41.30 | 89.69 |
| calistir_arm_smp | 21.33 | 13.99 | 22.14 | 14.77 | 23.05 |
| calistir_arm_smp_asiri | — | — | 27.11 | 17.57 | 23.85 |
| calistir_arm_smp_bellek | 6.01 | 4.16 | 19.41 | 15.94 | 15.75 |
| calistir_arm_smp_ipi | 8.79 | 5.87 | 22.03 | 18.00 | 19.06 |
| calistir_arm_smp_kilit | 6.43 | 5.20 | 19.38 | 18.98 | 16.65 |
| calistir_arm_smp_paralel | 25.89 | 14.70 | 36.75 | 27.35 | 36.03 |
| calistir_arm_smp_saglamlik | 10.62 | 7.65 | 24.24 | 21.61 | 21.21 |
| calistir_arm_smp_surec | 5.39 | 4.70 | 19.24 | 15.80 | 15.82 |
| calistir_arm_smp_tlb | 4.76 | 4.14 | 18.56 | 16.23 | 13.36 |
| calistir_arm_zaman_orani | 8.09 | 6.57 | 18.97 | 19.96 | 16.34 |
| calistir_capstone_arm | — | — | — | — | — |
| calistir_crashfs_test_arm | — | — | — | — | — |
| calistir_dhcp_lease_test_arm | — | — | — | — | — |
| calistir_dhcp_test_arm | — | — | — | — | — |
| calistir_diag_heap_yaz_arm | — | — | — | — | — |
| calistir_dns_ptr_test_arm | — | — | — | — | — |
| calistir_dns_resolver_test_arm | — | — | — | — | — |
| calistir_dns_test_arm | — | — | — | — | — |
| calistir_dosya_test_arm | — | — | — | — | — |
| calistir_fs_journal_test_arm | — | — | — | — | — |
| calistir_geri_al_test_arm | — | — | — | — | — |
| calistir_guvenlik_bombardiman_test_arm | — | — | — | — | — |
| calistir_guvenlik_kalici_test_arm | — | — | — | — | — |
| calistir_guvenlik_oku_test_arm | — | — | — | — | — |
| calistir_guvenlik_spawn_test_arm | — | — | — | — | — |
| calistir_guvenlik_test_arm | — | — | — | — | — |
| calistir_http_get_test_arm | — | — | — | — | — |
| calistir_kalici_test_arm | — | — | — | — | — |
| calistir_kanal_ipc_test_arm | — | — | — | — | — |
| calistir_kanal_test_arm | — | — | — | — | — |
| calistir_kem_os_arm | 8.74 | 7.94 | 23.34 | 22.68 | 22.82 |
| calistir_kem_os_arm_ag | 33.91 | 28.18 | 36.09 | 36.25 | 37.18 |
| calistir_kem_os_dtb_arm | — | — | — | — | — |
| calistir_kernel_dizi_bare_metal | — | — | — | — | — |
| calistir_ls_test_arm | — | — | — | — | — |
| calistir_metin_test_arm | — | — | — | — | — |
| calistir_minifs_crud_test_arm | — | — | — | — | — |
| calistir_minifs_test_arm | — | — | — | — | — |
| calistir_ntp_test_arm | — | — | — | — | — |
| calistir_priority_test_arm | — | — | — | — | — |
| calistir_qemu_smoke | 0.23 | 0.19 | 0.26 | 0.27 | 0.27 |
| calistir_rtc_test_arm | — | — | — | — | — |
| calistir_sched_test_arm | — | — | — | — | — |
| calistir_shell_script_test_arm | — | — | — | — | — |
| calistir_sil_test_arm | — | — | — | — | — |
| calistir_sleep_test_arm | — | — | — | — | — |
| calistir_smp4_test_arm | — | — | — | — | — |
| calistir_smp_atomic_test_arm | — | — | — | — | — |
| calistir_smp_barrier_test_arm | — | — | — | — | — |
| calistir_smp_compute_test_arm | — | — | — | — | — |
| calistir_smp_prodcons_test_arm | — | — | — | — | — |
| calistir_smp_queue_test_arm | — | — | 0.50 | 0.40 | 0.38 |
| calistir_smp_rwlock_test_arm | — | — | — | — | — |
| calistir_smp_seqlock_test_arm | — | — | — | — | — |
| calistir_smp_sort_test_arm | — | — | — | — | — |
| calistir_smp_test_arm | — | — | — | — | — |
| calistir_smp_ticket_test_arm | — | — | — | — | — |
| calistir_spark_imaj_denetimi | — | — | 0.59 | 0.49 | 0.58 |
| calistir_tcp_close_test_arm | — | — | — | — | — |
| calistir_tcp_connect_test_arm | — | — | — | — | — |
| calistir_tcp_test_arm | — | — | — | — | — |
| calistir_traceroute_test_arm | — | — | — | — | — |
| calistir_udp_test_arm | — | — | — | — | — |
| calistir_userspace_dhcp_test_arm | — | — | — | — | — |
| calistir_userspace_dns_test_arm | — | — | — | — | — |
| calistir_userspace_fiber_test_arm | — | — | — | — | — |
| calistir_userspace_http_test_arm | — | — | — | — | — |
| calistir_userspace_jmp_test_arm | — | — | — | — | — |
| calistir_userspace_malloc_test_arm | — | — | — | — | — |
| calistir_userspace_net_test_arm | — | — | — | — | — |
| calistir_userspace_ping_test_arm | — | — | — | — | — |
| calistir_userspace_post_test_arm | — | — | — | — | — |
| calistir_userspace_sched_test_arm | — | — | — | — | — |
| calistir_userspace_shm_test_arm | — | — | — | — | — |
| calistir_userspace_tcp_test_arm | — | — | — | — | — |
| calistir_userspace_test_arm | — | — | — | — | — |
| calistir_userspace_tftp_test_arm | — | — | — | — | — |

## Bölüm 18 — Belge ve teslim denetimi

Açık ölçümler: KVM yerel TLBI sonrasında uzak veri yüklemesi, fiziksel kartta cache bakımı ve EL2 açılışı, gerçek boş yükleme adresi, PSCI yöntemi ve ikincil MPIDR’lar. Kernel belleğinin okunmasını sağlayan işaretçi sabotajı, H13r koruma kaldırmaları ve tarama hedeflerinin taşınması bu dalgada uygulanmadı. 16550 firmware hızının uygunluğu yalnız Linux konsolunda gözlendi. KVM ve TCG sonuçları son regresyon tablosunda ayrıdır.
