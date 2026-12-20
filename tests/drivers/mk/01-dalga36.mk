
.PHONY: calistir_dalga36_seri _calistir_dalga36_seri calistir_dalga36_seri_birim
test-drivers: calistir_dalga36_seri_birim

calistir_dalga36_seri_birim:
	+$(MAKE) -f Makefile $(KEMGU) build/codegen$(EXE) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/girdi/seri_tus_test.kem

calistir_dalga36_seri:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga36_seri

_calistir_dalga36_seri: $(X86_KAHIN_ON) calistir_dalga36_seri_birim
	@bash tests/drivers/uart/dalga36_seri_harness.sh

.PHONY: calistir_dalga36_pty _calistir_dalga36_pty
calistir_dalga36_pty:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga36_pty

_calistir_dalga36_pty: $(X86_KAHIN_ON)
	@bash tests/drivers/uart/dalga36_pty_harness.sh

.PHONY: calistir_dalga36_seri_dosya _calistir_dalga36_seri_dosya
calistir_dalga36_seri_dosya:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga36_seri_dosya

_calistir_dalga36_seri_dosya: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  PYTHONDONTWRITEBYTECODE=1 python3 tests/drivers/uart/dalga36_seri_dosya_qemu.py build/dalga36/seri-dosya-$$d build/$$d || exit $$?; \
	done

.PHONY: ag_acilis_imaj _ag_acilis_imaj calistir_dalga36_ag_acilis _calistir_dalga36_ag_acilis
AG_ACILIS_CIKTI ?= build/ag_acilis
AG_ACILIS_DERLEYICI ?= build/kemgu$(EXE)

ag_acilis_imaj calistir_dalga36_ag_acilis:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_ag_acilis_imaj: $(X86_KAHIN_ON)
	@UEFI_YALNIZ_DERLE=1 UEFI_CALISMA_DIZINI="$(AG_ACILIS_CIKTI)/derleme" \
	  UEFI_DERLEYICI="$(AG_ACILIS_DERLEYICI)" UEFI_KAYNAK=test/ornekler/kem_os_x86_kabuk.kem bash test/bm_x86_uefi_harness.sh
	@python3 tools/donanim/ag_acilis_imaj.py "$(AG_ACILIS_CIKTI)/derleme/k.elf" "$(AG_ACILIS_CIKTI)"

_calistir_dalga36_ag_acilis: $(X86_KAHIN_ON)
	@bash tests/drivers/uart/dalga36_ag_acilis_harness.sh

.PHONY: calistir_dalga36_donanim _calistir_dalga36_donanim
calistir_dalga36_donanim:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga36_donanim

_calistir_dalga36_donanim: $(X86_KAHIN_ON) $(RT)
	@bash tests/drivers/uart/dalga36_donanim_harness.sh

.PHONY: calistir_dalga36_donanim_paket _calistir_dalga36_donanim_paket
calistir_dalga36_donanim_paket:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga36_donanim_paket

_calistir_dalga36_donanim_paket: $(X86_KAHIN_ON)
	@mkdir -p build/dalga36
	@for d in kemgu codegen; do \
	  PYTHONDONTWRITEBYTECODE=1 python3 tests/drivers/uart/dalga36_donanim_paket.py build/dalga36/paket-$$d build/$$d || exit $$?; \
	done

.PHONY: calistir_dalga36_masaustu_donanim _calistir_dalga36_masaustu_donanim
calistir_dalga36_masaustu_donanim:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga36_masaustu_donanim

_calistir_dalga36_masaustu_donanim: $(X86_KAHIN_ON)
	@mkdir -p build/dalga36
	@for d in kemgu codegen; do \
	  PYTHONDONTWRITEBYTECODE=1 python3 tests/drivers/uart/dalga36_masaustu_donanim.py build/dalga36/pc-$$d build/$$d || exit $$?; \
	done

.PHONY: calistir_dalga36_guc _calistir_dalga36_guc
calistir_dalga36_guc:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga36_guc

_calistir_dalga36_guc: $(X86_KAHIN_ON)
	@bash tests/drivers/uart/dalga36_guc_harness.sh

.PHONY: calistir_dalga36_intel _calistir_dalga36_intel
calistir_dalga36_intel:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga36_intel

_calistir_dalga36_intel: $(X86_KAHIN_ON) $(RT)
	@bash tests/drivers/ag/dalga36_intel_harness.sh

.PHONY: calistir_dalga36_dhcp _calistir_dalga36_dhcp
calistir_dalga36_dhcp:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga36_dhcp

_calistir_dalga36_dhcp: $(X86_KAHIN_ON) $(RT)
	@bash tests/drivers/ag/dalga36_intel_harness.sh dhcp
	@bash tests/drivers/dalga24_kabuk_harness.sh dhcp_kira

.PHONY: calistir_dalga36_vt
calistir_dalga36_vt:
	+$(MAKE) -f Makefile $(KEMGU) build/codegen$(EXE) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ekran/vt_test.kem tests/drivers/sinir/ekran_vt_test.kem tests/drivers/bulanik/vt_test.kem
	@python3 tests/drivers/ekran/dalga36_vt_kahin.py tests/drivers/ekran/dalga36_tam_ekran.ans

.PHONY: calistir_dalga36_terminal _calistir_dalga36_terminal
calistir_dalga36_terminal:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga36_terminal

_calistir_dalga36_terminal: $(X86_KAHIN_ON) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ekran/konsol_test.kem
	@bash tests/drivers/ekran/dalga36_terminal_harness.sh dalga36_terminal_kahin

.PHONY: calistir_dalga36_tus _calistir_dalga36_tus
calistir_dalga36_tus:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga36_tus

_calistir_dalga36_tus: $(X86_KAHIN_ON) $(RT)
	@bash tests/drivers/ekran/dalga36_terminal_harness.sh dalga36_tus_kahin

.PHONY: calistir_dalga36_fare _calistir_dalga36_fare
calistir_dalga36_fare:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga36_fare

_calistir_dalga36_fare: $(X86_KAHIN_ON) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ekran/vt_test.kem
	@bash tests/drivers/ekran/dalga36_terminal_harness.sh dalga36_fare_kahin

.PHONY: calistir_dalga36_rndis _calistir_dalga36_rndis
calistir_dalga36_rndis:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga36_rndis

_calistir_dalga36_rndis: $(X86_KAHIN_ON) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/usb/cdc_ncm_test.kem tests/drivers/usb/cdc_ecm_test.kem
	@for d in kemgu codegen; do \
	  PYTHONDONTWRITEBYTECODE=1 python3 tests/drivers/usb/dalga36_rndis_qemu.py build/dalga36/rndis-$$d build/$$d || exit $$?; \
	done

.PHONY: ssh_kex_elf calistir_dalga36_ssh _calistir_dalga36_ssh
SSH_KEX_CIKTI ?= build/ssh-kex
SSH_KEX_DERLEYICI ?= build/kemgu$(EXE)

ssh_kex_elf:
	@mkdir -p "$(SSH_KEX_CIKTI)"
	@cp examples/drivers/ssh_kex.kem.in "$(SSH_KEX_CIKTI)/ssh_kex.kem"
	@python3 tests/qemu/surec_elf.py "$(SSH_KEX_CIKTI)/ssh_kex.elf" --kaynak "$(SSH_KEX_CIKTI)/ssh_kex.kem" --derleyici "$(SSH_KEX_DERLEYICI)"

calistir_dalga36_ssh:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga36_ssh

_calistir_dalga36_ssh: $(X86_KAHIN_ON) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/ssh_kex_test.kem
	@for d in kemgu codegen; do \
	  PYTHONDONTWRITEBYTECODE=1 python3 tests/drivers/ag/dalga36_ssh_qemu.py build/dalga36/ssh-$$d build/$$d || exit $$?; \
	done

.PHONY: calistir_dalga36_kripto _calistir_dalga36_kripto calistir_dalga36_sha512 _calistir_dalga36_sha512 \
	calistir_dalga36_egri _calistir_dalga36_egri calistir_dalga36_egri_arm _calistir_dalga36_egri_arm \
	calistir_dalga36_rastgele _calistir_dalga36_rastgele calistir_dalga36_arm _calistir_dalga36_arm
calistir_dalga36_kripto calistir_dalga36_sha512 calistir_dalga36_egri calistir_dalga36_egri_arm calistir_dalga36_rastgele calistir_dalga36_arm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _$@

_calistir_dalga36_kripto: $(X86_KAHIN_ON)
	@mkdir -p build/dalga36
	@for d in kemgu codegen; do \
	  python3 tests/drivers/kripto/dalga36_kripto_kahin.py build/dalga36/kripto-$$d build/$$d || exit $$?; \
	done

_calistir_dalga36_sha512: $(X86_KAHIN_ON) calistir_stdlib_check
	@mkdir -p build/dalga36
	@for d in kemgu codegen; do \
	  python3 tests/drivers/kripto/dalga36_kripto_kahin.py build/dalga36/sha512-$$d build/$$d --sha512-hkdf || exit $$?; \
	done

_calistir_dalga36_egri: $(X86_KAHIN_ON) calistir_stdlib_check
	@mkdir -p build/dalga36
	@for d in kemgu codegen; do \
	  python3 tests/drivers/kripto/dalga36_kripto_kahin.py build/dalga36/egri-$$d build/$$d --egri25519 $(if $(filter 1,$(DALGA36_EGRI_UZUN)),--uzun) || exit $$?; \
	done

_calistir_dalga36_egri_arm: build/codegen$(EXE) calistir_kem_os_arm
	@mkdir -p build/dalga36
	@for d in kemgu codegen; do \
	  PYTHONDONTWRITEBYTECODE=1 python3 tests/drivers/kripto/dalga36_kripto_kahin.py build/dalga36/egri-arm-$$d build/$$d --egri25519 --uzun --mimari arm64 || exit $$?; \
	done

_calistir_dalga36_rastgele: $(X86_KAHIN_ON) calistir_stdlib_check
	@mkdir -p build/dalga36
	@for d in kemgu codegen; do \
	  PYTHONDONTWRITEBYTECODE=1 python3 tests/drivers/kripto/dalga36_rastgele_kahin.py build/dalga36/rastgele-$$d build/$$d || exit $$?; \
	done

_calistir_dalga36_arm: _calistir_dalga36_egri_arm
	@mkdir -p build/dalga36
	@export PYTHONDONTWRITEBYTECODE=1; for d in kemgu codegen; do \
	  python3 tests/drivers/ekran/dalga36_vt_arm_kahin.py build/dalga36/arm-vt-$$d build/$$d && \
	  python3 tests/drivers/kripto/dalga36_kripto_kahin.py build/dalga36/arm-vektor-$$d build/$$d --mimari arm64 && \
	  python3 tests/drivers/kripto/dalga36_kripto_kahin.py build/dalga36/arm-sha512-$$d build/$$d --mimari arm64 --sha512-hkdf && \
	  python3 tests/drivers/kripto/dalga36_rastgele_kahin.py build/dalga36/arm-rng-$$d build/$$d --arm64 || exit $$?; \
	done
