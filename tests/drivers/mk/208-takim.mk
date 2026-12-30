ifndef TAKIM208_DAHIL
TAKIM208_DAHIL := 1
.PHONY: calistir_takim208
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_diger: calistir_takim208
calistir_takim208: $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 -m unittest discover -s tests/drivers/takim208
else
calistir_takim208:
	+$(MAKE) -f Makefile $@
endif
endif
