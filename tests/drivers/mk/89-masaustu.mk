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
	@$(D89_KONAK) yalniz:aarch64 $(D89_YOLLAR) -- $(D89_KABUL) aarch64
calistir_x86_kabul89: $(X86_KAHIN_ON)
	@$(D89_KONAK) yalniz:x86_64 $(D89_YOLLAR) -- $(D89_KABUL) x86_64 build/codegen$(EXE)

.PHONY: calistir_arm_girdi89
test_tumu: calistir_arm_girdi89
kapi_sinifi_arm-qemu: calistir_arm_girdi89
calistir_arm_girdi89: calistir_kem_os_arm build/codegen$(EXE)
	@$(D89_KONAK) yalniz:aarch64 $(D89_YOLLAR) -- tests/drivers/uart/pencere89.py
	@$(D89_KONAK) yalniz:aarch64 $(D89_YOLLAR) -- tests/drivers/uart/girdi89.py
	@$(D89_KONAK) yalniz:aarch64 $(D89_YOLLAR) -- tests/drivers/uart/sira89.py build/codegen$(EXE) 96

# Dakikalık seri örneği ve karar Dalga 87'den. Uzun koşu kök takıma girmez.
.PHONY: masa89_1s masa89_8s
test_dayaniklilik: masa89_8s
masa89_1s: export SURE_DK := 60
masa89_8s: export SURE_DK := 480
masa89_1s masa89_8s: export H6_KARE := 1
masa89_1s masa89_8s: export H6_KAYIT := 1
masa89_1s masa89_8s: $(X86_KAHIN_ON)
	@$(D89_KONAK) x86_64 $(D89_YOLLAR) tools/yuk -- tests/drivers/uart/dalga76.py --kip temel

.PHONY: calistir_x86_akicilik89
test_tumu: calistir_x86_akicilik89
kapi_sinifi_x86-qemu: calistir_x86_akicilik89
ORNEK89 ?= 4
calistir_x86_akicilik89: $(X86_KAHIN_ON)
	@$(D89_KONAK) yalniz:x86_64 $(D89_YOLLAR) -- tests/qemu/akicilik89.py build/codegen$(EXE) $(ORNEK89)

.PHONY: calistir_x86_ek89
test_tumu: calistir_x86_ek89
kapi_sinifi_x86-qemu: calistir_x86_ek89
calistir_x86_ek89: $(X86_KAHIN_ON)
	@$(D89_KONAK) yalniz:x86_64 $(D89_YOLLAR) -- tests/qemu/ek89.py build/codegen$(EXE)
endif

include tests/drivers/mk/100-masaustu.mk
