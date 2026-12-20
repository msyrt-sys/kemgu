
.PHONY: dalga39-rsa
test-drivers: dalga39-rsa

dalga39-rsa: dalga39-derleyiciler
	python3 tests/drivers/kripto/dalga39_rsa_kahin.py

.PHONY: dalga39-sha384-p256
test-drivers: dalga39-sha384-p256

dalga39-sha384-p256: dalga39-derleyiciler
	python3 tests/drivers/kripto/dalga39_sha384_p256_kahin.py

.PHONY: dalga39-der-x509
test-drivers: dalga39-der-x509

dalga39-der-x509: dalga39-derleyiciler
	python3 tests/drivers/kripto/dalga39_x509_kahin.py

.PHONY: dalga39-zincir
test-drivers: dalga39-zincir

dalga39-zincir: dalga39-derleyiciler
	python3 tests/drivers/kripto/dalga39_zincir_kahin.py

.PHONY: dalga39-kripto-qemu _dalga39-kripto-qemu
dalga39-kripto-qemu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga39-kripto-qemu

_dalga39-kripto-qemu: $(X86_KAHIN_ON) calistir_kem_os_arm
	@for a in x86_64 arm64; do for d in kemgu codegen; do \
	  python3 -B tests/drivers/kripto/dalga39_kripto_qemu.py "$$a" "build/$$d" || exit $$?; \
	done; done

.PHONY: dalga39-pem dalga39-guven-qemu _dalga39-guven-qemu
test-drivers: dalga39-pem

dalga39-pem: dalga39-derleyiciler
	python3 -B tests/drivers/kripto/dalga39_pem_kahin.py

dalga39-guven-qemu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga39-guven-qemu

_dalga39-guven-qemu: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga39_guven_qemu.py "build/$$d" || exit $$?; \
	done

.PHONY: dalga39-tls-qemu _dalga39-tls-qemu
dalga39-tls-qemu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga39-tls-qemu

_dalga39-tls-qemu: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga39_tls_qemu.py "build/$$d" || exit $$?; \
	done

.PHONY: dalga39-keyupdate-qemu _dalga39-keyupdate-qemu
dalga39-keyupdate-qemu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga39-keyupdate-qemu

_dalga39-keyupdate-qemu: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga39_tls_keyupdate_qemu.py "build/$$d" || exit $$?; \
	done

.PHONY: dalga39-tls-negatif-qemu _dalga39-tls-negatif-qemu
dalga39-tls-negatif-qemu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga39-tls-negatif-qemu

_dalga39-tls-negatif-qemu: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga39_tls_negatif_qemu.py "build/$$d" || exit $$?; \
	done

.PHONY: dalga39-https-qemu _dalga39-https-qemu
dalga39-https-qemu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga39-https-qemu

_dalga39-https-qemu: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga39_https_qemu.py "build/$$d" || exit $$?; \
	done

.PHONY: dalga39-https-olcum _dalga39-https-olcum
dalga39-https-olcum:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga39-https-olcum

_dalga39-https-olcum: $(X86_KAHIN_ON) calistir_kem_os_arm
	@for a in x86_64 arm64; do for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga39_https_olcum.py "$$a" "build/$$d" || exit $$?; \
	done; done

.PHONY: dalga39-arm-https-qemu _dalga39-arm-https-qemu
dalga39-arm-https-qemu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga39-arm-https-qemu

_dalga39-arm-https-qemu: $(X86_KAHIN_ON) calistir_kem_os_arm
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga39_arm_https_qemu.py "build/$$d" || exit $$?; \
	done

.PHONY: dalga39-psk-qemu _dalga39-psk-qemu
dalga39-psk-qemu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga39-psk-qemu

_dalga39-psk-qemu: $(X86_KAHIN_ON) calistir_kem_os_arm
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga39_https_qemu.py "build/$$d" --psk && \
	  python3 -B tests/drivers/ag/dalga39_arm_https_qemu.py "build/$$d" --psk || exit $$?; \
	done

.PHONY: dalga39-tls-p256-qemu _dalga39-tls-p256-qemu
dalga39-tls-p256-qemu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga39-tls-p256-qemu

_dalga39-tls-p256-qemu: $(X86_KAHIN_ON) calistir_kem_os_arm
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga39_tls_qemu.py "build/$$d" --p256 && \
	  python3 -B tests/drivers/ag/dalga39_arm_https_qemu.py "build/$$d" --p256 || exit $$?; \
	done

.PHONY: dalga39-ocsp dalga39-ocsp-qemu _dalga39-ocsp-qemu
test-drivers: dalga39-ocsp

dalga39-ocsp: dalga39-derleyiciler
	python3 -B tests/drivers/kripto/dalga39_ocsp_kahin.py

dalga39-ocsp-qemu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga39-ocsp-qemu

_dalga39-ocsp-qemu: $(X86_KAHIN_ON)
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga39_tls_qemu.py "build/$$d" --ocsp || exit $$?; \
	done
