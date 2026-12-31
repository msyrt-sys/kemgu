ifndef GERCEK162_DAHIL
GERCEK162_DAHIL := 1
.PHONY: calistir_gercek162
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_derleyici: calistir_gercek162
calistir_gercek162: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	$(if $(filter Windows_NT,$(OS)),@echo "ATLANDI (Windows: resource modülü yok): $@",@python3 -B -X utf8 tests/gercek162/kapi.py)
else
calistir_gercek162:
	+$(MAKE) -f Makefile $@
endif
endif
