ifndef HIZ176_DAHIL
HIZ176_DAHIL := 1
.PHONY: calistir_hiz176
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_x86-qemu: calistir_hiz176
calistir_hiz176: export KEMGU_ELF_ONBELLEK := 1
calistir_hiz176: export KEMGU_HIZLANDIRICI := tcg
calistir_hiz176: $(X86_KAHIN_ON) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	@python3 -IB -X utf8 tests/drivers/hiz176/kapi.py
	@python3 -B -u -X utf8 tools/kapi/konak.py yalniz:x86_64 tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex -- tests/drivers/hiz176/masa176.py test/kullanici/masaustu.kem
else
calistir_hiz176:
	+$(MAKE) -f Makefile $@
endif
endif
