
.PHONY: calistir_dalga37_kripto _calistir_dalga37_kripto
calistir_dalga37_kripto:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_kripto

_calistir_dalga37_kripto: $(X86_KAHIN_ON) calistir_stdlib_check
	@export PYTHONDONTWRITEBYTECODE=1; for d in kemgu codegen; do \
	  python3 tests/drivers/kripto/dalga36_kripto_kahin.py build/dalga37/rfc-$$d build/$$d --siki && \
	  python3 tests/drivers/kripto/dalga36_kripto_kahin.py build/dalga37/hkdf-$$d build/$$d --siki --sha512-hkdf && \
	  python3 tests/drivers/kripto/dalga36_kripto_kahin.py build/dalga37/rastgele-$$d build/$$d --siki --aead-rastgele || exit $$?; \
	done

.PHONY: calistir_dalga37_tasima
test-drivers: calistir_dalga37_tasima
calistir_dalga37_tasima:
	+$(MAKE) -f Makefile $(KEMGU) build/codegen$(EXE) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/ssh_tasima_test.kem tests/drivers/ag/ssh_kex_test.kem

.PHONY: calistir_dalga37_kex _calistir_dalga37_kex
calistir_dalga37_kex:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_kex

_calistir_dalga37_kex: $(X86_KAHIN_ON) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/ssh_kdf_test.kem
	@export PYTHONDONTWRITEBYTECODE=1; for d in kemgu codegen; do \
	  python3 tests/drivers/ag/dalga37_ssh_qemu.py build/dalga37/paramiko-$$d build/$$d || exit $$?; \
	done

.PHONY: calistir_dalga37_sifre _calistir_dalga37_sifre
calistir_dalga37_sifre:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_sifre

_calistir_dalga37_sifre: $(X86_KAHIN_ON) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/ssh_sifre_test.kem
	@export PYTHONDONTWRITEBYTECODE=1; for d in kemgu codegen; do \
	  python3 tests/drivers/ag/dalga36_ssh_qemu.py build/dalga37/chacha-$$d build/$$d --sifre chacha20-poly1305@openssh.com && \
	  python3 tests/drivers/ag/dalga37_ssh_qemu.py build/dalga37/aes-rekey-$$d build/$$d --yenile || exit $$?; \
	done

.PHONY: calistir_dalga37_konak _calistir_dalga37_konak
calistir_dalga37_konak:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_konak

_calistir_dalga37_konak: $(X86_KAHIN_ON) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/ssh_konak_test.kem
	@export PYTHONDONTWRITEBYTECODE=1; for d in kemgu codegen; do \
	  python3 tests/drivers/ag/dalga37_konak_qemu.py build/dalga37/konak-$$d build/$$d || exit $$?; \
	done

.PHONY: ssh_elfler calistir_dalga37_kimlik _calistir_dalga37_kimlik
ssh_elfler:
	@mkdir -p build/dalga37
	@for ad in ssh ssh-anahtar; do \
	  PYTHONDONTWRITEBYTECODE=1 python3 tests/qemu/surec_elf.py "build/dalga37/$$ad.elf" --kaynak "test/kullanici/$$ad.kem" --derleyici "$(SSH_KEX_DERLEYICI)" || exit $$?; \
	done

calistir_dalga37_kimlik:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_kimlik

_calistir_dalga37_kimlik: $(X86_KAHIN_ON) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/ssh_anahtar_test.kem
	@export PYTHONDONTWRITEBYTECODE=1; for d in kemgu codegen; do \
	  python3 tests/drivers/ag/dalga37_kimlik_qemu.py build/dalga37/kimlik-$$d build/$$d || exit $$?; \
	done

.PHONY: calistir_dalga37_kanal _calistir_dalga37_kanal
calistir_dalga37_kanal:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_kanal

_calistir_dalga37_kanal: $(X86_KAHIN_ON) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/ssh_kanal_test.kem
	@export PYTHONDONTWRITEBYTECODE=1; for d in kemgu codegen; do \
	  python3 tests/drivers/ag/dalga37_kanal_qemu.py build/dalga37/kanal-$$d build/$$d || exit $$?; \
	done

.PHONY: calistir_dalga37_canli _calistir_dalga37_canli
calistir_dalga37_canli:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_canli

_calistir_dalga37_canli: $(X86_KAHIN_ON) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/ssh_kanal_test.kem
	@export PYTHONDONTWRITEBYTECODE=1; for d in kemgu codegen; do \
	  python3 tests/drivers/ag/dalga37_kanal_qemu.py build/dalga37/canli-$$d build/$$d --canli || exit $$?; \
	done

.PHONY: calistir_dalga37_terminal _calistir_dalga37_terminal
calistir_dalga37_terminal:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_terminal

_calistir_dalga37_terminal: $(X86_KAHIN_ON) $(RT)
	@export PYTHONDONTWRITEBYTECODE=1; for d in kemgu codegen; do \
	  python3 tests/drivers/ag/dalga37_openssh_qemu.py build/$$d || exit $$?; \
	done

.PHONY: calistir_dalga37_masaustu _calistir_dalga37_masaustu
calistir_dalga37_masaustu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_masaustu

_calistir_dalga37_masaustu: $(X86_KAHIN_ON) $(RT)
	@export PYTHONDONTWRITEBYTECODE=1; for d in kemgu codegen; do \
	  python3 tests/drivers/ag/dalga37_openssh_qemu.py build/$$d --masaustu || exit $$?; \
	done

.PHONY: calistir_dalga37_sftp _calistir_dalga37_sftp
calistir_dalga37_sftp:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_sftp

_calistir_dalga37_sftp: $(X86_KAHIN_ON) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/ssh_sftp_test.kem
	@export PYTHONDONTWRITEBYTECODE=1; for d in kemgu codegen; do \
	  python3 tests/drivers/ag/dalga37_sftp_qemu.py build/dalga37/sftp-$$d build/$$d || exit $$?; \
	done

.PHONY: calistir_dalga37_sil _calistir_dalga37_sil
calistir_dalga37_sil:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_sil

_calistir_dalga37_sil: $(X86_KAHIN_ON) $(RT)
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/ssh_sifre_test.kem
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga37_sil_qemu.py build/dalga37/sil-$$d build/$$d || exit $$?; \
	done

.PHONY: calistir_dalga37_tani _calistir_dalga37_tani
calistir_dalga37_tani:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_tani

_calistir_dalga37_tani: $(X86_KAHIN_ON) $(RT)
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga37_tani_qemu.py build/dalga37/tani-$$d build/$$d || exit $$?; \
	done

.PHONY: calistir_dalga37_spark _calistir_dalga37_spark
calistir_dalga37_spark:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_spark

_calistir_dalga37_spark: $(X86_KAHIN_ON) $(RT)
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga37_spark_qemu.py build/dalga37/spark-$$d build/$$d || exit $$?; \
	done

.PHONY: calistir_dalga37_ssh_arm _calistir_dalga37_ssh_arm
calistir_dalga37_ssh_arm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_ssh_arm

_calistir_dalga37_ssh_arm: calistir_kem_os_arm build/codegen$(EXE)
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga37_arm_qemu.py build/dalga37/arm-$$d build/$$d && \
	  python3 -B tests/drivers/ag/dalga37_arm_pty_qemu.py build/dalga37/arm-pty-$$d build/$$d || exit $$?; \
	done

.PHONY: calistir_dalga37_sftp_olcum _calistir_dalga37_sftp_olcum
calistir_dalga37_sftp_olcum:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_sftp_olcum

_calistir_dalga37_sftp_olcum: $(X86_KAHIN_ON) $(RT) calistir_kem_os_arm
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga37_sftp_qemu.py build/dalga37/olcum-x86-$$d build/$$d --olcum && \
	  python3 -B tests/drivers/ag/dalga37_arm_olcum_qemu.py build/dalga37/olcum-arm-$$d build/$$d || exit $$?; \
	done

.PHONY: calistir_dalga37_yeniden _calistir_dalga37_yeniden
calistir_dalga37_yeniden:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_yeniden

_calistir_dalga37_yeniden: $(X86_KAHIN_ON) $(RT)
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga37_yeniden_qemu.py build/dalga37/yeniden-$$d build/$$d || exit $$?; \
	done

.PHONY: calistir_dalga37_yon _calistir_dalga37_yon
calistir_dalga37_yon:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_yon

_calistir_dalga37_yon: $(X86_KAHIN_ON) $(RT)
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga37_yon_qemu.py build/dalga37/yon-$$d build/$$d || exit $$?; \
	done

.PHONY: calistir_dalga37_p256 _calistir_dalga37_p256 calistir_dalga37_p256_vektor
test-drivers: calistir_dalga37_p256_vektor

calistir_dalga37_p256_vektor:
	+$(MAKE) -f Makefile $(KEMGU) build/codegen$(EXE) $(RT)
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga37_p256_vektor.py build/$$d || exit $$?; \
	done

calistir_dalga37_p256:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga37_p256

_calistir_dalga37_p256: $(X86_KAHIN_ON) $(RT) calistir_kem_os_arm
	@for d in kemgu codegen; do \
	  python3 -B tests/drivers/ag/dalga37_p256_qemu.py build/dalga37/p256-x86-$$d build/$$d && \
	  python3 -B tests/drivers/ag/dalga37_arm_qemu.py build/dalga37/p256-arm-$$d build/$$d --p256 || exit $$?; \
	done
