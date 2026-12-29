# Kök dosyaya ek gerektirmeyen konak kapısı.
ifndef HIZ185_DAHIL
HIZ185_DAHIL := 1
.PHONY: calistir_hiz185
calistir_std113: calistir_hiz185
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_hiz185: build/kemgu$(EXE) build/kdl_runtime.o
	@python3 -B -X utf8 tests/hiz185/kapi.py
else
calistir_hiz185:
	+$(MAKE) -f Makefile -f tests/drivers/mk/185-hiz.mk $@
endif
endif
