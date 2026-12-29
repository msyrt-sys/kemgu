ifndef ILKGUN159_DAHIL
ILKGUN159_DAHIL := 1
.PHONY: calistir_ilkgun159
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_derleyici: calistir_ilkgun159
calistir_ilkgun159: $(BUILD)/kemgu$(EXE)
	@python3 -B -X utf8 tests/ilkgun159/dene.py "$<"
	@python3 -B -X utf8 tests/lsp159/komsu.py "$<"
else
calistir_ilkgun159:
	+$(MAKE) -f Makefile $@
endif
endif
