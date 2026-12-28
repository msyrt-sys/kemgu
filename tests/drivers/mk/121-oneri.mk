ifndef DALGA121_DAHIL
DALGA121_DAHIL := 1

# Kısa takım yalnız örneklerin kabulünü sınar. Yama kurma ve ölçüm elle çalışır.
.PHONY: calistir_oneri121
test_tumu: calistir_oneri121
kapi_sinifi_derleyici: calistir_oneri121
D121_ORNEKLER := $(addprefix docs/drivers/codex121/,ses.kem sinir.kem metin.kem pgm.kem D.kem C121-001.kem C121-002.kem)
calistir_oneri121: $(BUILD)/codegen$(EXE) $(D121_ORNEKLER)
	@set -e; for f in $(D121_ORNEKLER); do \
		"$(BUILD)/codegen$(EXE)" --check "$$f"; \
	done
	@echo "Dalga 121 · $(words $(D121_ORNEKLER)) örnek geçti"
endif
