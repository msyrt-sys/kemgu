ifndef KOPYA175_DAHIL
KOPYA175_DAHIL := 1
.PHONY: calistir_kopya175
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_derleyici: calistir_kopya175
calistir_kopya175: $(BUILD)/codegen$(EXE)
	@python3 -IB -X utf8 tests/kopya175/kapi.py $(BUILD)/codegen$(EXE)
else
calistir_kopya175:
	+$(MAKE) -f Makefile $@
endif
endif
