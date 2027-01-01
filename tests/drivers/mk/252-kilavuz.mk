ifndef KILAVUZ252_DAHIL
KILAVUZ252_DAHIL := 1
.PHONY: calistir_kilavuz252
calistir_mmio_mock_test: calistir_kilavuz252
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_kilavuz252: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o \
        $(wildcard belgeler/kilavuz/* ornekler/kilavuz/*.kem tests/kilavuz252/*.py)
	@timeout 300 python3 -B -X utf8 tests/kilavuz252/kapi.py
else
calistir_kilavuz252:
	+$(MAKE) -f Makefile -f tests/drivers/mk/252-kilavuz.mk $@
endif
endif
