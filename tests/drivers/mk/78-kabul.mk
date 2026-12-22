# Ölçümlü koşucu kendi dizinini verir. Düz make için de her takım ayrı yazmalı.
ifndef DALGA78_DAHIL
DALGA78_DAHIL := 1
ifneq ($(filter test_tumu,$(MAKECMDGOALS)),)
ifndef KEMGU_SURE_DIZINI
export KEMGU_SURE_DIZINI := build/sure78/$(shell python3 -c "import uuid; print(uuid.uuid4().hex)")
endif
endif

# Dalga 55 kâhini clang karşılaştırması için yerel çalışma zamanını bağlar.
calistir_bm_x86_boru: $(BUILD)/kdl_runtime.o

.PHONY: calistir_g6_kabul_prova calistir_g6_kabul_uzun
test_tumu: calistir_g6_kabul_prova calistir_x86_e1000e_kopma
kapi_sinifi_x86-qemu: calistir_g6_kabul_prova calistir_x86_e1000e_kopma
calistir_g6_kabul_prova: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py konak tools/g6 -- tests/drivers/uart/kabul78_test.py
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tools/codex -- tests/drivers/uart/dalga78.py

.PHONY: calistir_x86_e1000e_kopma
calistir_x86_e1000e_kopma: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tools/codex -- tests/drivers/uart/bag78.py

.PHONY: calistir_arm_kabul_prova
test_tumu: calistir_arm_kabul_prova
kapi_sinifi_arm-qemu: calistir_arm_kabul_prova
calistir_arm_kabul_prova: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@python3 -B tools/kapi/konak.py aarch64 tests/qemu tools/codex tools -- tests/drivers/uart/kabul78_arm.py

calistir_g6_kabul_uzun:
	@python3 -B tools/g6/kabul.py --uzun 24 $(KABUL_ARG)
endif
