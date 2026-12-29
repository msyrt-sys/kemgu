# Masa135 ve masa141 gibi aynı bellek bütçeli seri QMP kapısında çalışır.
ifneq ($(filter tests/drivers/Makefile.drivers,$(MAKEFILE_LIST)),)
calistir_seri_qmp: calistir_hiz176
endif
ifndef HIZ176_DAHIL
HIZ176_DAHIL := 1
.PHONY: calistir_hiz176
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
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
