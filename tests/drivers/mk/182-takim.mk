ifndef TAKIM182_DAHIL
TAKIM182_DAHIL := 1
.PHONY: calistir_takim182
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_diger: calistir_takim182
calistir_takim182: | $(BUILD)
	@python3 -B -X utf8 -m unittest discover -s tests/takim182
else
calistir_takim182:
	+$(MAKE) -f Makefile $@
endif
endif
