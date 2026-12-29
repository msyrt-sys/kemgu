# Doğrudan: make -f Makefile -f tests/drivers/mk/176-hiz.mk calistir_hiz175
ifndef HIZ175_DAHIL
HIZ175_DAHIL := 1
.PHONY: calistir_hiz175
calistir_std113: calistir_hiz175
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_hiz175: build/kemgu$(EXE) build/kdl_runtime.o tests/hiz175/kapi.py tests/hiz175/deney.py \
    tests/hiz175/kume.kem.in tests/hiz175/sayac.c tests/hiz175/cikti.tsv
	@python3 -B -X utf8 tests/hiz175/kapi.py
else
calistir_hiz175:
	+$(MAKE) -f Makefile -f tests/drivers/mk/176-hiz.mk $@
endif
endif
