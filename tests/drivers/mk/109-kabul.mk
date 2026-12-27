ifndef DALGA109_DAHIL
DALGA109_DAHIL := 1
.PHONY: calistir_masa109_8s lint109
test_dayaniklilik: calistir_masa109_8s
kapi_sinifi_uzun-x86-qemu: calistir_masa109_8s
calistir_masa109_8s: export KEMGU_ELF_ONBELLEK := 1
calistir_masa109_8s: $(D107_ON)
	@$(D105_PY) tests/qemu/masa108.py --gen 1024 --sure 28800
endif
