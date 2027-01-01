ifndef MASA240_DAHIL
MASA240_DAHIL := 1
.PHONY: calistir_masa240
test_tumu kapi_sinifi_diger: calistir_masa240
calistir_masa240:
	@timeout 300 python3 -B -X utf8 tools/kapi/konak.py konak tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex -- tests/masa240/kapi.py
endif
