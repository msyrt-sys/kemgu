ifndef DALGA93_DAHIL
DALGA93_DAHIL := 1

.PHONY: egilim93
calistir_kabul_egilim: egilim93
egilim93:
	@python3 -B -X utf8 tools/kapi/konak.py konak tools/yuk tools/kosucu -- tests/drivers/egilim93_test.py

.PHONY: acilis93
test_dayaniklilik: acilis93
acilis93: $(X86_KAHIN_ON)
	@bash tests/drivers/fs/dalga46_acilis_olcum.sh --cift 20 --masa
.PHONY: kesinti93
calistir_bm_x86_acilis_suresi: kesinti93
kesinti93: $(X86_KAHIN_ON)
	@python3 -B -X utf8 tools/kapi/konak.py x86_64 tests/qemu tests/drivers/disk tests/drivers/ag tools -- tests/qemu/kesinti93.py
endif
