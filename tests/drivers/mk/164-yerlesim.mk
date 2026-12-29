ifndef DALGA164_DAHIL
DALGA164_DAHIL := 1
.PHONY: calistir_yerlesim164
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_diger: calistir_yerlesim164
endif
calistir_yerlesim164:
	@python3 -B -X utf8 tests/drivers/yerlesim164/denetle.py
endif
