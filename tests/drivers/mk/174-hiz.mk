ifndef HIZ174_DAHIL
HIZ174_DAHIL := 1
.PHONY: calistir_hiz174
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_diger: calistir_hiz174
# Bellek bütçesi var olan x86 süreç kapısında, konuk ondan önce tek başına koşar.
.PHONY: hiz174_sifir_qemu
# Ölçü TCG konuğu içindir; KVM'li konakta sarmalayıcı `-accel tcg`yi kvm yapar ve düz BIOS konuğu bitmez.
hiz174_sifir_qemu: export KEMGU_HIZLANDIRICI := tcg
calistir_bm_x86_surec: hiz174_sifir_qemu
hiz174_sifir_qemu: $(BUILD)/kemgu$(EXE) tests/drivers/hiz174/sifir.S tests/drivers/hiz174/sifir.ld
	@python3 -B -X utf8 tests/drivers/hiz174/sifir.py --konuk
calistir_hiz174: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o \
        tests/drivers/hiz174/yoklama.kem $(wildcard tests/drivers/hiz174/*.kem.in) \
        tests/drivers/hiz174/sifir.S tests/drivers/hiz174/sifir.ld
	@python3 -B -X utf8 tests/drivers/hiz174/kapi.py
	@python3 -B -X utf8 tests/drivers/hiz174/sifir.py
else
calistir_hiz174:
	+$(MAKE) -f Makefile $@
endif
endif
