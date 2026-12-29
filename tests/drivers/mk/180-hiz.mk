ifndef HIZ180_DAHIL
HIZ180_DAHIL := 1
.PHONY: calistir_hiz180
calistir_std113: calistir_hiz180
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_hiz180: build/kemgu$(EXE) build/kdl_runtime.o
	@python3 -B -X utf8 tests/hiz180/kapi.py
else
calistir_hiz180:
	+$(MAKE) -f Makefile -f tests/drivers/mk/180-hiz.mk $@
endif
endif
