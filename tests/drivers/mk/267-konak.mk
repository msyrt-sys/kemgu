# Sürücü alt yapımında 110 üzerinden ve jokerle okunabilir. Kök yapımda
# bu hedefleri tanımlamak sürücü tariflerini gölgeler.
ifneq ($(and $(filter Makefile,$(MAKEFILE_LIST)),$(filter tests/drivers/Makefile.drivers,$(MAKEFILE_LIST))),)
ifndef KONAK267_ALT
KONAK267_ALT := 1

# KEMGU denetimi, IR üretimi, bağlama ve bütün deneyler isabette de çalışır.
D267_NESNE := calistir_hiz195 calistir_lig198 calistir_lig202 calistir_lig206 calistir_lig215 \
	calistir_kit232 calistir_kit237 calistir_kit246
$(D267_NESNE): export KEMGU_KONAK_NESNE ?= 1

endif
endif
