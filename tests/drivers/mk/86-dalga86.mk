ifndef DALGA86_DAHIL
DALGA86_DAHIL := 1

.PHONY: calistir_imza_tara
test_tumu: calistir_imza_tara
kapi_sinifi_diger: calistir_imza_tara
calistir_imza_tara:
	@python3 -B -X utf8 tests/drivers/imza_tara_test.py
	@python3 -B -X utf8 tests/drivers/imza_tara.py

.PHONY: calistir_arm_masa_eslik
test_tumu: calistir_arm_masa_eslik
kapi_sinifi_arm-qemu: calistir_arm_masa_eslik
calistir_arm_masa_eslik: calistir_kem_os_arm
	@python3 -B tools/kapi/konak.py yalniz:aarch64 tests/qemu tools/codex tools -- tests/drivers/uart/arm86.py

.PHONY: calistir_x86_bozuk_dosya
test_tumu: calistir_x86_bozuk_dosya
kapi_sinifi_x86-qemu: calistir_x86_bozuk_dosya
calistir_x86_bozuk_dosya: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py yalniz:x86_64 tests/qemu tools/codex -- tests/drivers/uart/bozuk86.py

endif
