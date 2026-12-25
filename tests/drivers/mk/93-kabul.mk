ifndef DALGA93_DAHIL
DALGA93_DAHIL := 1

.PHONY: egilim93
calistir_kabul_egilim: egilim93
egilim93:
	@python3 -B -X utf8 tools/kapi/konak.py konak tools/yuk tools/kosucu -- tests/drivers/egilim93_test.py
endif
