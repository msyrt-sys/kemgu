ifndef DALGA151_DAHIL
DALGA151_DAHIL := 1

# Kök takımın ARM alt yapımı calistir_dalga35_arm_parite üzerinden gelir.
calistir_omur140: calistir_omur151
dalga41-uzun: calistir_omur151_uzun
D151_HEDEF := calistir_omur151 calistir_omur151_uzun omur151_boz
.PHONY: $(D151_HEDEF)
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
$(D151_HEDEF):
	+@$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
else
D151 := tests/drivers/omur151
D151_PY := $(D102_KONAK) konak $(D102_YOLLAR) tests/drivers/omur140 --
$(D151_HEDEF): export KEMGU_ELF_ONBELLEK := 1
$(D151_HEDEF): calistir_kem_os_arm $(BUILD)/codegen$(EXE) $(D151)/yenile.kem.in
omur151_boz: $(D151)/karma.kem.in
	@$(D151_PY) $(D151)/boz.py
calistir_omur151:
	@$(D151_PY) $(D151)/dosya.py aarch64
	@$(D151_PY) $(D151)/dosya.py aarch64 --panel
	@$(D151_PY) $(D151)/olay.py aarch64 --ad saat kelime_avi yilan daha
calistir_omur151_uzun: $(X86_KAHIN_ON) $(D151)/karma.kem.in
	@$(D151_PY) $(D151)/dosya.py aarch64 --uzun
	@$(D151_PY) $(D151)/dosya.py x86_64 --uzun
	@$(D151_PY) $(D151)/dosya.py aarch64 --uzun --panel
	@$(D151_PY) $(D151)/dosya.py x86_64 --uzun --panel
	@$(D151_PY) $(D151)/olay.py aarch64
	@$(D151_PY) $(D151)/olay.py x86_64
	@$(D151_PY) $(D151)/karma.py aarch64
	@$(D151_PY) $(D151)/karma.py x86_64
endif
endif
