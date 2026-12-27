ifndef TELEFON106_DAHIL
TELEFON106_DAHIL := 1

# Telefon kılavuzundaki komutlar bu makinede açılır. Telefonda sınama değildir.
.PHONY: calistir_telefon
test_tumu: calistir_telefon
kapi_sinifi_arm-qemu: calistir_telefon
calistir_telefon: export KEMGU_ELF_ONBELLEK := 1
calistir_telefon: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@$(D102_ARM) tests/qemu/telefon.py

# Boşta uyku ve kesmeyle uyanma. Ölçü konuğun tur, uyku ve tık sayaçlarıdır, konak süresi değil.
.PHONY: calistir_arm_bosta106
test_tumu: calistir_arm_bosta106
kapi_sinifi_arm-qemu: calistir_arm_bosta106
calistir_arm_bosta106: export KEMGU_ELF_ONBELLEK := 1
calistir_arm_bosta106: calistir_kem_os_arm $(BUILD)/codegen$(EXE) tests/qemu/bosta106.kem
	@$(D102_ARM) tests/qemu/bosta106.py build/codegen$(EXE)
endif
