ifndef KANIT161_DAHIL
KANIT161_DAHIL := 1
.PHONY: calistir_kanit161
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_diger: calistir_kanit161
endif
calistir_kanit161:
	@python3 -B -X utf8 tests/kabul161/kapi.py
endif
