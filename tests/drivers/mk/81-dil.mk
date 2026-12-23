ifndef DALGA81_DAHIL
DALGA81_DAHIL := 1
.PHONY: calistir_dil_tanimi
test_tumu: calistir_dil_tanimi
kapi_sinifi_derleyici: calistir_dil_tanimi
calistir_dil_tanimi: $(BUILD)/kemgu$(EXE) $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/belge/dil_test.py
	@python3 -B -X utf8 tools/belge/dil_denetle.py
endif
