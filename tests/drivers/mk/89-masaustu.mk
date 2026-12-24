ifndef DALGA89_DAHIL
DALGA89_DAHIL := 1
D89_KONAK := python3 -B -X utf8 tools/kapi/konak.py
D89_YOLLAR := tests/qemu tests/drivers/disk tests/drivers/ag tools tools/codex
D89_KABUL := tests/drivers/uart/kabul89.py

.PHONY: calistir_arm_kabul89 calistir_x86_kabul89
test_tumu: calistir_arm_kabul89 calistir_x86_kabul89
kapi_sinifi_arm-qemu: calistir_arm_kabul89
kapi_sinifi_x86-qemu: calistir_x86_kabul89
calistir_arm_kabul89: calistir_kem_os_arm
	@$(D89_KONAK) aarch64 $(D89_YOLLAR) -- $(D89_KABUL) aarch64
calistir_x86_kabul89: $(X86_KAHIN_ON)
	@$(D89_KONAK) x86_64 $(D89_YOLLAR) -- $(D89_KABUL) x86_64 build/codegen$(EXE)

.PHONY: calistir_arm_girdi89
test_tumu: calistir_arm_girdi89
kapi_sinifi_arm-qemu: calistir_arm_girdi89
calistir_arm_girdi89: calistir_kem_os_arm build/codegen$(EXE)
	@$(D89_KONAK) aarch64 $(D89_YOLLAR) -- tests/drivers/uart/pencere89.py
	@$(D89_KONAK) aarch64 $(D89_YOLLAR) -- tests/drivers/uart/girdi89.py
	@$(D89_KONAK) aarch64 $(D89_YOLLAR) -- tests/drivers/uart/sira89.py build/codegen$(EXE) 96
endif
