# Kök takım konak şemsiyesinden sürücü alt yapımını çağırır.
ifndef TANI136_DAHIL
TANI136_DAHIL := 1
.PHONY: calistir_tani136
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_tani136
calistir_tani136:
	@python3 -B -X utf8 tools/belge/envanter136.py
ifneq ($(strip $(TANI136_ONERI)),)
	@python3 -B -X utf8 tools/belge/tani136.py "$(TANI136_ONERI)/selfhost/codegen.kem" \
	    --derleyici "$(TANI136_ONERI)/cg" --olcum "$(TANI136_ONERI)/son.json"
endif
endif
