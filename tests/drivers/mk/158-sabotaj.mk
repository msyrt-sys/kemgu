ifndef DALGA158_DAHIL
DALGA158_DAHIL := 1
.PHONY: calistir_sabotaj158
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu: calistir_sabotaj158
kapi_sinifi_diger: calistir_sabotaj158
calistir_sabotaj158: | $(BUILD)
	@python3 -B -X utf8 -m unittest discover -s tests/sabotaj158
	@python3 -B -X utf8 tools/sabotaj/denetle.py
	@python3 -B -X utf8 tools/sabotaj/yas.py
else
calistir_sabotaj158:
	+$(MAKE) -f Makefile $@
endif
endif
