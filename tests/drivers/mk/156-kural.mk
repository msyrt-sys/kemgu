# H3.2: dokuz guvenlik kuralini derleyicinin build/ altindaki kopyasinda kapatir.
ifndef KURAL156_DAHIL
KURAL156_DAHIL := 1
.PHONY: calistir_kural156
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_derleyici: calistir_kural156
calistir_kural156: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/kabul156/kural.py
else
calistir_kural156:
	+$(MAKE) -f Makefile $@
endif
endif
