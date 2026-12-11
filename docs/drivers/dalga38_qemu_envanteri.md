# Dalga 38 QEMU başlatma envanteri

Aşağıdaki satır numaraları dalga tabanı `d2f265a7` içindir.
İkili adını taşıyan tarifler makine ve hızlandırıcı varsayılanlarıyla birlikte listelenir.
ARM kâhinlerinin çoğu `tools/qemu_arm.py` üzerinden `virt` GIC matrisini kullanır.
Diğer x86 Python kâhinleri `dalga12_kahin.boot` veya `smp_kahin.acilis` üzerinden çalışır.

| Dosya | Mimari veya ortak giriş | Makine, CPU, hızlandırıcı |
| --- | --- | --- |
| `Makefile` | x86_64/aarch64 | 2100 `timeout 8 qemu-system-x86_64 -M microvm -display none \`<br>2262 `timeout 8 qemu-system-x86_64 -M microvm -display none \`<br>2282 `qemu-system-x86_64 -M microvm -display none -monitor none \`<br>3503 `timeout 12 qemu-system-aarch64 -M virt -cpu cortex-a72 -display none \`<br>3600 `timeout 20 qemu-system-aarch64 -M virt -cpu cortex-a72 -display none \`<br>3700 `timeout 20 qemu-system-aarch64 -M virt -cpu cortex-a72 -display none \`<br>3894 `-M virt -cpu cortex-a72 -display none \`<br>3930 `-M virt -cpu cortex-a72 -display none \`<br>3966 `-M virt -cpu cortex-a72 -display none \` |
| `test/bm_x86_ahci_harness.sh` | x86_64 | 39 `timeout 120 "$QEMU" -M q35 -m 256M -display none -no-reboot -serial stdio \` |
| `test/bm_x86_blok_harness.sh` | x86_64 | Kâhinin veya QEMU’nun varsayılanı |
| `test/bm_x86_disk_harness.sh` | x86_64 | Kâhinin veya QEMU’nun varsayılanı |
| `test/bm_x86_ekran_harness.sh` | x86_64 | Kâhinin veya QEMU’nun varsayılanı |
| `test/bm_x86_guc_harness.sh` | x86_64 | Kâhinin veya QEMU’nun varsayılanı |
| `test/bm_x86_heap_uzat_harness.sh` | x86_64 | 26 `timeout 120 qemu-system-x86_64 -M q35 -m 256M -display none -vga std -no-reboot -serial file:"$W/seri" \`<br>45 `qemu-system-x86_64 -M q35 -m 256M -display none -vga std -no-reboot -serial file:"$W/seri_oom" \` |
| `test/bm_x86_istisna_harness.sh` | x86_64 | Kâhinin veya QEMU’nun varsayılanı |
| `test/bm_x86_kabuk_harness.sh` | x86_64 | Kâhinin veya QEMU’nun varsayılanı |
| `test/bm_x86_msi_harness.sh` | x86_64 | Kâhinin veya QEMU’nun varsayılanı |
| `test/bm_x86_nic_harness.sh` | x86_64/aarch64 | Kâhinin veya QEMU’nun varsayılanı |
| `test/bm_x86_nvme_harness.sh` | x86_64 | 43 `timeout 120 "$QEMU" -M q35 -m 256M -display none -no-reboot -serial stdio \` |
| `test/bm_x86_panik_harness.sh` | x86_64 | Kâhinin veya QEMU’nun varsayılanı |
| `test/bm_x86_pat_harness.sh` | x86_64 | Kâhinin veya QEMU’nun varsayılanı |
| `test/bm_x86_ps2_harness.sh` | x86_64 | Kâhinin veya QEMU’nun varsayılanı |
| `test/bm_x86_smp_harness.sh` | x86_64 | Kâhinin veya QEMU’nun varsayılanı |
| `test/bm_x86_surec_abi_harness.sh` | x86_64 | 33 `timeout 20 qemu-system-x86_64 -M q35 -m 256M -display none -no-reboot \` |
| `test/bm_x86_surec_harness.sh` | x86_64 | Kâhinin veya QEMU’nun varsayılanı |
| `test/bm_x86_tahliye_harness.sh` | x86_64 | 31 `timeout 300 qemu-system-x86_64 -M q35 -m 256M -display none -vga std -no-reboot -serial file:"$W/$ad.seri" \` |
| `test/bm_x86_uefi_harness.sh` | x86_64 | Kâhinin veya QEMU’nun varsayılanı |
| `test/bm_x86_usb_harness.sh` | x86_64 | 25 `timeout 60 "$QEMU" -M q35 -m 256M -display none -no-reboot -serial stdio \` |
| `test/qtest_harness.sh` | x86_64 | 60 `"$QEMU" -machine q35 -accel tcg -S -display none -nodefaults -m 256M \` |
| `tests/drivers/kripto/dalga36_kripto_kahin.py` | x86_64/aarch64 | 316 `return ['qemu-system-aarch64', '-M', 'virt', '-accel', hiz[0], '-cpu', hiz[1], '-m', '384M', '-kernel', str(imaj)]`<br>389 `komut = ['qemu-system-x86_64', '-M', 'q35', '-m', '256M', '-no-reboot',` |
| `tests/drivers/kripto/dalga36_rastgele_kahin.py` | x86_64 | 51 `q = subprocess.run(['qemu-system-x86_64', '-M', 'q35', '-cpu', model, '-m', '256M',` |
| `tests/drivers/profil_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/drivers/uart/dalga36_pty_qemu.py` | x86_64 | 62 `return ['-M', 'q35', '-accel', 'tcg', '-m', ram, '-display', 'none', '-vga', 'none',`<br>69 `komut = ['-M', 'q35', '-m', '256M', '-display', 'none', '-vga', 'std', '-nic', 'none',` |
| `tests/drivers/uart/dalga36_seri_qemu.py` | x86_64 | 49 `komut = ['qemu-system-x86_64', '-M', 'q35', '-accel', 'tcg', '-m', '256M',` |
| `tests/qemu/acilis_karar.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/ag_arm_derle.py` | aarch64 | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/ag_arm_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/ag_es_test.py` | x86_64 | 89 `komut = [qemu, '-M','q35','-display','none','-nodefaults','-no-reboot','-boot','n',` |
| `tests/qemu/arm_bellek_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_blok_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_dtb_ornegi.py` | ARM ortak yardımcı | 23 `with qemu_ac(komut(['-display', 'none', '-machine', f'dumpdtb={kart}'])) as qemu:` |
| `tests/qemu/arm_fat_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_fd_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_fd_yalitim.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_gic_kahin.py` | ARM ortak yardımcı | 48 `secenekler[secenekler.index('-M')+1] += ',virtualization=on'` |
| `tests/qemu/arm_ipi_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_kabuk_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_kabuk_parite.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_kilit_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_kuyruk_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_mcs_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_nvme_kahin.py` | ARM ortak yardımcı | 32 `argv[argv.index('-M')+1] += ',highmem-ecam=off'` |
| `tests/qemu/arm_omur_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_paralel_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_ramfb_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_saglamlik_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_smp_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_surec_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_tlb_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_tlb_yayin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/arm_usb_kahin.py` | ARM ortak yardımcı | 37 `argv[argv.index('-M')+1] += ',highmem-ecam=off'` |
| `tests/qemu/arm_zaman_kahin.py` | ARM ortak yardımcı | 64 `cmd[cmd.index('-M')+1] += ',virtualization=on'` |
| `tests/qemu/blok_kahin.py` | x86_64 | 9 `cmd=['qemu-system-x86_64','-M','q35','-m','256M','-display','none','-no-reboot',` |
| `tests/qemu/bm_ekran.py` | x86_64 | 26 `cmd = ['qemu-system-x86_64', '-M', 'q35', '-m', '256M', '-vga', 'std', '-display', 'none', '-no-reboot',` |
| `tests/qemu/bm_istisna.py` | x86_64 | 12 `p=subprocess.Popen(['qemu-system-x86_64','-M','q35','-m','256M','-display','none','-vga','std','-no-reboot','-serial',f'file:{ser}','-qmp',f'unix` |
| `tests/qemu/bm_kabuk.py` | x86_64 | 21 `cmd=['qemu-system-x86_64','-M','q35','-m','256M','-display','none','-no-reboot','-serial',f'file:{serial}','-kernel',str(elf),'-device','isa-debu` |
| `tests/qemu/bm_panik.py` | x86_64 | 12 `p=subprocess.Popen(['qemu-system-x86_64','-M','q35','-m','256M','-display','none','-vga','std','-no-reboot','-serial',f'file:{ser}','-qmp',f'unix` |
| `tests/qemu/bm_ps2.py` | x86_64 | 7 `p=subprocess.Popen(['qemu-system-x86_64','-M','q35','-m','256M','-display','none','-no-reboot','-serial',f'file:{ser}','-qmp',f'unix:{q},server=o` |
| `tests/qemu/bm_uefi.py` | x86_64 | 21 `cmd=['qemu-system-x86_64','-M','q35','-m',ram,'-vga','std','-display','none','-no-reboot',` |
| `tests/qemu/dalga12_kahin.py` | x86_64 | 82 `cmd = ['qemu-system-x86_64','-M',makine,'-m',ram,'-vga','std','-display','none','-no-reboot',`<br>88 `cmd.extend(['-cpu', cpu_modeli])`<br>94 `cmd.extend(['-smp', str(smp), '-accel', 'tcg,thread=multi'])` |
| `tests/qemu/dalga27_arm_ag_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/dalga28_arm_izleme_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/dalga29_arm_ag_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/dalga30_arm6_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/dalga33_arm_fs_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/dalga33_arm_io_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/dalga35_arm_omur_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/dalga35_arm_parite_kahin.py` | ARM ortak yardımcı | Kâhinin veya QEMU’nun varsayılanı |
| `tests/qemu/smp_kahin.py` | x86_64 | 30 `"-M",`<br>32 `"-accel",` |
| `tests/qemu/usb_harness.py` | x86_64 | 84 `cmd=['qemu-system-x86_64','-machine','q35','-accel','tcg','-bios',str(w/'dur.bin'),'-display','none','-nodefaults','-m','64M','-qtest',f'tcp:127.` |
| `tools/qemu_arm.py` | aarch64 | 32 `return ['qemu-system-aarch64', '-accel', hiz, '-M', f'virt,gic-version={gic}',`<br>33 `'-cpu', 'host' if hiz == 'kvm' else 'cortex-a72', *secenekler]`<br>40 `hiz = cmd[cmd.index('-accel') + 1]` |
