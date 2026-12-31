ifndef TAKIM208_DAHIL
TAKIM208_DAHIL := 1
.PHONY: calistir_takim208
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
test_tumu kapi_sinifi_diger: calistir_takim208
# Alt make kullanmayan kâhinlere takımda en çok iki işçi ver.
# Tek iş ve bağımsız çağrı eski kaynak sınırını korur.
D208_PARCA := calistir_bm_x86_boru calistir_bm_x86_ekran_fare_bolum_ps2 \
    calistir_kem_os_arm_ag kurulum_komutlari akis184_arm akis184_x86
ifeq ($(PLATFORM),linux)
$(D208_PARCA): private export KEMGU_208_IS ?= $(if $(filter-out -j1,$(filter -j%,$(MAKEFLAGS))),2,1)
endif

calistir_takim208: $(BUILD)/codegen$(EXE)
	$(if $(filter Windows_NT,$(OS)),@echo "ATLANDI (Windows: ELF bağlayıcı yok): $@",@python3 -B -X utf8 -m unittest discover -s tests/drivers/takim208)
else
calistir_takim208:
	+$(MAKE) -f Makefile $@
endif
endif
