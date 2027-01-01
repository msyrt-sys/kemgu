ifndef KONAK267_DAHIL
KONAK267_DAHIL := 1

.PHONY: calistir_konak267
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_diger: calistir_konak267
calistir_konak267: | $(BUILD)
	@timeout 300 python3 -IB -X utf8 tests/konak267/kapi.py
else
calistir_konak267:
	+$(MAKE) -f Makefile $@
endif
endif

# Sürücü alt yapımında 110 üzerinden ve jokerle okunabilir. Kök yapımda
# bu hedefleri tanımlamak sürücü tariflerini gölgeler.
ifneq ($(and $(filter Makefile,$(MAKEFILE_LIST)),$(filter tests/drivers/Makefile.drivers,$(MAKEFILE_LIST))),)
ifndef KONAK267_ALT
KONAK267_ALT := 1

# KEMGU denetimi, IR üretimi, bağlama ve bütün deneyler isabette de çalışır.
D267_NESNE := calistir_hiz195 calistir_lig198 calistir_lig202 calistir_lig206 calistir_lig215 \
	calistir_kit232 calistir_kit237 calistir_kit246
$(D267_NESNE): export KEMGU_KONAK_NESNE ?= 1

# Her ligde en çok iki bozma dizisi. Alt süreç havuzu açma, make kotasını paylaş.
D267_TEMEL := --temel
D267_198 := konak267-boz198-0 konak267-boz198-1
D267_202 := konak267-boz202-0 konak267-boz202-1
.PHONY: $(D267_198) $(D267_202)
calistir_lig198: $(D267_198)
calistir_lig202: $(D267_202)
$(D267_198) $(D267_202): $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
$(D267_198): konak267-boz198-%:
	@python3 -B -X utf8 tests/lig198/denetle.py --bozma $*
$(D267_202): konak267-boz202-%:
	@python3 -B -X utf8 tests/lig202/denetle.py --bozma $*
endif
endif
