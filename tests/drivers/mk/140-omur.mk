ifndef DALGA140_DAHIL
DALGA140_DAHIL := 1

# Kökün ARM alt yapımı ve dayanıklılık alt yapımı Makefile.drivers'ı okur.
calistir_dalga35_arm_parite: calistir_omur140
dalga41-uzun: calistir_omur140_uzun
D140_HEDEF := calistir_omur140 calistir_omur140_uzun omur140_boz
.PHONY: $(D140_HEDEF)
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
$(D140_HEDEF):
	+@$(MAKE) -f Makefile -f tests/drivers/mk/140-omur.mk $@
else
D140_PY := $(D102_KONAK) konak $(D102_YOLLAR) --
D140 := tests/drivers/omur140
$(D140_HEDEF): export KEMGU_ELF_ONBELLEK := 1
$(D140_HEDEF): calistir_kem_os_arm $(BUILD)/codegen$(EXE)
calistir_omur140:
	@$(D140_PY) $(D140)/olc.py aarch64 --kisa
omur140_boz:
	@$(D140_PY) $(D140)/boz.py
calistir_omur140_uzun: $(X86_KAHIN_ON)
	@$(D140_PY) $(D140)/olc.py aarch64 --kapi
	@$(D140_PY) $(D140)/olc.py x86_64 --kapi
	@$(D140_PY) $(D140)/olc.py aarch64 --dizin
	@$(D140_PY) $(D140)/olc.py x86_64 --dizin
	@$(D140_PY) $(D140)/devir.py aarch64 masaustu
	@$(D140_PY) $(D140)/devir.py x86_64 masaustu
	@$(D140_PY) $(D140)/devir.py aarch64 dosyalar
	@$(D140_PY) $(D140)/devir.py x86_64 dosyalar
	@$(D140_PY) $(D140)/devir.py aarch64 dosyalar --pencere
	@$(D140_PY) $(D140)/devir.py x86_64 dosyalar --pencere
	@$(D140_PY) $(D140)/yon.py aarch64
	@$(D140_PY) $(D140)/yon.py x86_64
	@$(D140_PY) $(D140)/kabuk.py --iz
endif
endif
