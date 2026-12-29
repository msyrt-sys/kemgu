ifndef GENIS189_DAHIL
GENIS189_DAHIL := 1
.PHONY: calistir_genis189
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_diger: calistir_genis189
endif
calistir_genis189: | build
	@python3 -B -X utf8 tools/kapi/konak.py konak tests/qemu tests/drivers/disk tests/drivers/ag tools -- tests/qemu/genis189_sina.py
endif
