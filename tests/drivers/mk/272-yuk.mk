ifndef YUK272_DAHIL
YUK272_DAHIL := 1

.PHONY: calistir_yuk272
calistir_seri_qmp: calistir_yuk272
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_yuk272:
	+$(MAKE) -f Makefile -f tests/drivers/mk/272-yuk.mk $@
else
calistir_yuk272: $(wildcard tests/yuk272/*.py) $(wildcard tests/qemu/*.py) tests/drivers/ag/dinle272.py | $(BUILD)
	$(if $(filter Windows_NT,$(OS)),@echo "ATLANDI (Windows: termios modülü yok): $@",@timeout 300 python3 -B -X utf8 tools/kapi/konak.py konak tests/qemu tests/drivers/ag tests/drivers tests/drivers/uart tests/drivers/disk tests/surec210 tests/aktarim213 tools -- tests/yuk272/kapi.py)
endif
endif
