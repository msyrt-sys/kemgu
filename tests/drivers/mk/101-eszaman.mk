ifndef DALGA101_DAHIL
DALGA101_DAHIL := 1

D101_ORTAK := tests/qemu/dalga101_yigin.kem tests/qemu/dalga101_omur.kem \
              tests/qemu/dalga101_kanal.kem tests/qemu/dalga101_yerlesik.kem tests/qemu/dalga101_smp.kem
D101_ARM := $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(BUILD)/bm_a64_start.o $(BUILD)/kem_user.elf
D101_PY := python3 -B -X utf8 tools/kapi/konak.py

.PHONY: calistir_bm_arm_es101 calistir_bm_x86_es101 es101_8s
test_tumu: calistir_bm_arm_es101 calistir_bm_x86_es101
kapi_sinifi_arm-qemu: calistir_bm_arm_es101
kapi_sinifi_x86-qemu: calistir_bm_x86_es101

calistir_bm_arm_es101: $(D101_ARM) $(D101_ORTAK) tests/qemu/dalga101_arm.kem
	@$(D101_PY) yalniz:aarch64 tests/qemu tools -- tests/qemu/dalga101.py arm
	@$(D101_PY) yalniz:aarch64 tests/qemu tools -- tests/qemu/dalga101_smp.py

calistir_bm_x86_es101: $(X86_KAHIN_ON) $(D101_ORTAK) tests/qemu/dalga101_x86.kem
	@$(D101_PY) yalniz:x86_64 tests/qemu tools -- tests/qemu/dalga101.py x86
	@if test -r /usr/share/OVMF/OVMF_CODE_4M.fd; then \
		$(D101_PY) yalniz:x86_64 tests/qemu tools -- tests/qemu/dalga101_x86.py; \
	else echo 'ATLANDI (OVMF yok): x86 SMP 101'; fi

test_dayaniklilik: es101_8s
es101_8s: $(D101_ARM) $(X86_KAHIN_ON)
	@python3 -B -X utf8 tests/qemu/dalga101_uzun.py
endif
