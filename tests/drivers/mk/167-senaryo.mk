ifndef DALGA167_DAHIL
DALGA167_DAHIL := 1
.PHONY: calistir_senaryo167
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_diger: calistir_senaryo167
endif
calistir_senaryo167: | build
	@python3 -IB -X utf8 tests/drivers/senaryo167/denetle.py
	@python3 -IB -X utf8 tests/drivers/senaryo167/sina.py
endif
