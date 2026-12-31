ifndef DALGA166_DAHIL
DALGA166_DAHIL := 1
.PHONY: calistir_yol166 calistir_yol166_qemu
test_dayaniklilik: calistir_yol166_qemu
kapi_sinifi_uzun-x86-qemu: calistir_yol166_qemu
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_diger: calistir_yol166

calistir_yol166: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	$(if $(filter Windows_NT,$(OS)),@echo "ATLANDI (Windows: resource modülü yok): $@",@python3 -B -X utf8 tests/yol166/denetle.py)

# Her denemede tek konuk çalışır. Derlemeyi yollar arasında paylaş.
calistir_yol166_qemu: export KEMGU_ELF_ONBELLEK := 1
calistir_yol166_qemu: $(X86_KAHIN_ON)
	@python3 -B -u -X utf8 tools/kapi/konak.py yalniz:x86_64 tests/qemu tests/drivers/disk tests/drivers/ag tools -- tests/qemu/yol166.py
else
calistir_yol166 calistir_yol166_qemu:
	+$(MAKE) -f Makefile $@
endif
endif
