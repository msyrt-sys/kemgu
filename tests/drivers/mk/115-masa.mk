ifndef DALGA115_DAHIL
DALGA115_DAHIL := 1

.PHONY: calistir_arm_uyku115 calistir_gecis115
test_dayaniklilik: calistir_arm_uyku115 calistir_gecis115
kapi_sinifi_uzun-arm-qemu: calistir_arm_uyku115
kapi_sinifi_uzun-x86-qemu: calistir_gecis115
calistir_arm_uyku115: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@$(D102_ARM) tests/qemu/uyku115.py sonra
	@$(D102_ARM) tests/qemu/uyku115.py sabotaj
calistir_gecis115: export KEMGU_ELF_ONBELLEK := 1
calistir_gecis115: $(X86_KAHIN_ON)
	@$(D105_PY) tests/qemu/gecis115.py
endif
