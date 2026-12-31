ifndef MATRIS163_DAHIL
MATRIS163_DAHIL := 1
.PHONY: calistir_matris163 matris163_tam matris163_bozma
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_derleyici: calistir_matris163
calistir_matris163 matris163_tam matris163_bozma: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
calistir_matris163:
	$(if $(filter Windows_NT,$(OS)),@echo "ATLANDI (Windows: resource modülü yok): $@",@python3 -B -X utf8 tools/matris163/kapi.py)
matris163_tam:
	$(if $(filter Windows_NT,$(OS)),@echo "ATLANDI (Windows: resource modülü yok): $@",@python3 -B -X utf8 tools/matris163/kapi.py --tam)
matris163_bozma:
	$(if $(filter Windows_NT,$(OS)),@echo "ATLANDI (Windows: resource modülü yok): $@",@python3 -B -X utf8 tests/matris163/bozma.py)
else
calistir_matris163 matris163_tam matris163_bozma:
	+$(MAKE) -f Makefile $@
endif
endif
