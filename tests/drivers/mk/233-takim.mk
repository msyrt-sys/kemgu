ifndef TAKIM233_DAHIL
TAKIM233_DAHIL := 1
.PHONY: calistir_takim233
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_diger: calistir_takim233
calistir_takim233: $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 -m unittest discover -s tests/takim233
ifeq ($(PLATFORM),linux)
# Tek iş isteği korunur. İkinci işçiyi açmadan önce koşucu kotayı denetler.
calistir_bellek_bitti: private export KEMGU_KANAL_IS = $(if $(filter-out -j1,$(filter -j%,$(MAKEFLAGS))),2,1)
endif
else
calistir_takim233:
	+$(MAKE) -f Makefile $@
endif
endif
