ifndef KURAL169_DAHIL
KURAL169_DAHIL := 1
.PHONY: calistir_kural169
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_derleyici: calistir_kural169
calistir_kural169: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -IB -X utf8 tests/kural169/kapi.py
	@python3 -IB -X utf8 tests/kural169/bozma.py
else
calistir_kural169:
	+$(MAKE) -f Makefile $@
endif
endif
