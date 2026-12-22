# Ölçümlü koşucu kendi dizinini verir. Düz make için de her takım ayrı yazmalı.
ifndef DALGA78_DAHIL
DALGA78_DAHIL := 1
ifneq ($(filter test_tumu,$(MAKECMDGOALS)),)
ifndef KEMGU_SURE_DIZINI
export KEMGU_SURE_DIZINI := build/sure78/$(shell python3 -c "import uuid; print(uuid.uuid4().hex)")
endif
endif
endif

# Dalga 55 kâhini clang karşılaştırması için yerel çalışma zamanını bağlar.
calistir_bm_x86_boru: $(BUILD)/kdl_runtime.o
