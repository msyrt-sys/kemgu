ifndef DALGA82_DAHIL
DALGA82_DAHIL := 1
.PHONY: calistir_c_mirasi
test_tumu: calistir_c_mirasi
kapi_sinifi_derleyici: calistir_c_mirasi
# Arşivden sonra MIRAS_C= ile tek derleyici.
MIRAS_C ?= $(C_DERLEYICI)
calistir_c_mirasi: $(BUILD)/codegen$(EXE) $(MIRAS_C)
	@python3 -B -X utf8 tools/altin/miras.py --derleyici "$(BUILD)/codegen$(EXE)"
ifneq ($(MIRAS_C),)
	@python3 -B -X utf8 tools/altin/miras.py --derleyici "$(MIRAS_C)" --c
endif

.PHONY: calistir_altin_sonuc
test_tumu: calistir_altin_sonuc
kapi_sinifi_derleyici: calistir_altin_sonuc
ifeq ($(ARCH),arm64)
ALTIN_X86 := $(BUILD)/bm_x86_start.o
endif
calistir_altin_sonuc: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o $(ALTIN_X86)
	@python3 -B -X utf8 tools/altin/sonuc.py --derleyici "$(BUILD)/codegen$(EXE)"
endif
