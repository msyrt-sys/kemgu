ifndef DALGA82_DAHIL
DALGA82_DAHIL := 1
.PHONY: calistir_c_mirasi
test_tumu: calistir_c_mirasi
kapi_sinifi_derleyici: calistir_c_mirasi
calistir_c_mirasi: $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 tools/altin/miras.py --derleyici "$<"
	@python3 -B -X utf8 tests/altin/miras_test.py --derleyici "$<"

# Metin çıktıları (sözcük, AST, tanı, arayüz, bağımlılık) donuk özetle karşılaştırılır.
.PHONY: calistir_altin_cikti
test_tumu: calistir_altin_cikti
kapi_sinifi_derleyici: calistir_altin_cikti
calistir_altin_cikti: $(BUILD)/codegen$(EXE)
	@python3 -B -X utf8 tools/altin/cikti.py --derleyici "$<"

.PHONY: calistir_altin_sonuc
test_tumu: calistir_altin_sonuc
kapi_sinifi_derleyici: calistir_altin_sonuc
ifeq ($(ARCH),arm64)
ALTIN_X86 := $(BUILD)/bm_x86_start.o
endif
calistir_altin_sonuc: $(BUILD)/codegen$(EXE) $(BUILD)/kdl_runtime.o $(ALTIN_X86)
	@python3 -B -X utf8 tools/altin/sonuc.py --derleyici "$(BUILD)/codegen$(EXE)"
	@python3 -B -X utf8 tests/altin/sonuc_test.py --derleyici "$(BUILD)/codegen$(EXE)"
endif
