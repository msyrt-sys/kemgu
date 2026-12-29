ifndef HIZ180_DAHIL
HIZ180_DAHIL := 1
.PHONY: calistir_hiz180 calistir_ct_bariyer
calistir_std113: calistir_hiz180
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_ct_bariyer: build/codegen$(EXE)
	@python3 -B -X utf8 tests/hiz180/bariyer.py
calistir_hiz180: calistir_ct_bariyer build/kemgu$(EXE) build/kdl_runtime.o
	@python3 -B -X utf8 tests/hiz180/kapi.py
else
calistir_hiz180 calistir_ct_bariyer:
	+$(MAKE) -f Makefile -f tests/drivers/mk/180-hiz.mk $@
endif
endif
