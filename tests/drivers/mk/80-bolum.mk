# Kök ve sürücü takımlarında aynı kapıları kullan.
ifndef DALGA80_DAHIL
DALGA80_DAHIL := 1

DALGA80_KAPILAR := calistir_x86_ortak_disk calistir_x86_bolum_kesinti calistir_x86_usb_girdi
.PHONY: $(DALGA80_KAPILAR)
test_tumu: $(DALGA80_KAPILAR)
kapi_sinifi_x86-qemu: $(DALGA80_KAPILAR)

calistir_x86_ortak_disk: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tools/codex tools/disk -- tests/drivers/uart/ortak80.py

calistir_x86_bolum_kesinti: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tools/codex tools/disk -- tests/drivers/uart/kesinti80.py

calistir_x86_usb_girdi: $(X86_KAHIN_ON)
	@python3 -B tools/kapi/konak.py x86_64 tests/qemu tools/codex -- tests/drivers/uart/usb80.py

.PHONY: calistir_arm_h5_bolum
test_tumu: calistir_arm_h5_bolum
kapi_sinifi_arm-qemu: calistir_arm_h5_bolum
calistir_arm_h5_bolum: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@python3 -B tools/kapi/konak.py aarch64 tests/qemu tools/codex tools/disk tools -- tests/drivers/uart/arm80.py
endif

include tests/drivers/mk/87-kabul.mk
