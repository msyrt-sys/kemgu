ifndef TELEFON106_DAHIL
TELEFON106_DAHIL := 1

# Telefon kılavuzundaki komutlar bu makinede açılır. Telefonda sınama değildir.
.PHONY: calistir_telefon
test_tumu: calistir_telefon
kapi_sinifi_arm-qemu: calistir_telefon
calistir_telefon: export KEMGU_ELF_ONBELLEK := 1
calistir_telefon: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@$(D102_ARM) tests/qemu/telefon.py
endif
