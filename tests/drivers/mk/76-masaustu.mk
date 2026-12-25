# Kök ve sürücü takımlarında aynı tarifleri kullan.
ifndef DALGA76_DAHIL
DALGA76_DAHIL := 1

.PHONY: calistir_x86_masaustu_pxe
test_tumu: calistir_x86_masaustu_pxe
kapi_sinifi_x86-qemu: calistir_x86_masaustu_pxe
calistir_x86_masaustu_pxe: $(X86_KAHIN_ON)
	@python3 -B -X utf8 tests/drivers/uart/masa_gunluk_test.py
	@python3 -B tools/kapi/konak.py konak tools/g6 -- tests/drivers/uart/masa_oyna_test.py
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tools/codex -- tests/drivers/uart/dalga76.py

.PHONY: calistir_x86_masaustu_temel
test_tumu: calistir_x86_masaustu_temel
kapi_sinifi_x86-qemu: calistir_x86_masaustu_temel
calistir_x86_masaustu_temel: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tools/codex -- tests/drivers/uart/dalga76.py --kip temel

.PHONY: calistir_x86_masaustu_dayanim_kisa calistir_x86_masaustu_dayanim_uzun
test_tumu: calistir_x86_masaustu_dayanim_kisa
kapi_sinifi_x86-qemu: calistir_x86_masaustu_dayanim_kisa
calistir_x86_masaustu_dayanim_kisa calistir_x86_masaustu_dayanim_uzun: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tools/codex -- tests/drivers/uart/dalga76.py --kip $(if $(filter calistir_x86_masaustu_dayanim_uzun,$@),uzun,kisa)
include tests/drivers/mk/89-masaustu.mk
endif
