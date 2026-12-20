
DALGA31_X86 ?= kullanici
.PHONY: calistir_dalga31_x86 _calistir_dalga31_x86
calistir_dalga31_x86:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga31_x86

_calistir_dalga31_x86: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga31_x86.sh "$(DALGA31_X86)"

DALGA31_ARM ?= parite
.PHONY: calistir_dalga31_arm _calistir_dalga31_arm
calistir_dalga31_arm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga31_arm

_calistir_dalga31_arm: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/dalga31_arm_$(DALGA31_ARM)_kahin.py

DALGA31_X86_KAPILARI := kullanici giris izin yonetici bolumle bicimle ayna png resim betik zaman takmagecmis duzelt yilan ton parola rekor buyut
DALGA31_ARM_KAPILARI := parite kullanici
DALGA31_BIRIM := blok/raid1 disk/gpt_yazim ekran/png ekran/resim fs/ext2_bicimle fs/ext2_buyuk fs/ext2_izin uygulama/kullanici uygulama/ton uygulama/yilan
.PHONY: test_dalga31 _test_dalga31 _test_dalga31_x86 _test_dalga31_arm _test_dalga31_birim
test_dalga31:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _test_dalga31

_test_dalga31: _test_dalga31_x86 _test_dalga31_arm _test_dalga31_birim calistir_bm_x86_belge15
	@python3 tools/codex/dalga27_kilavuz.py
	@python3 tools/codex/dalga31_envanter.py

_test_dalga31_x86: $(X86_KAHIN_ON)
	@rc=0; for kapi in $(DALGA31_X86_KAPILARI); do bash tests/drivers/dalga31_x86.sh "$$kapi" || rc=1; done; exit $$rc

_test_dalga31_arm: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@rc=0; for kapi in $(DALGA31_ARM_KAPILARI); do \
		PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- "tests/qemu/dalga31_arm_$${kapi}_kahin.py" || rc=1; \
	done; exit $$rc

_test_dalga31_birim: $(BUILD)/codegen$(EXE) $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	@rc=0; for dosya in $(DALGA31_BIRIM); do \
		bash otomasyon/chatgpt/dogrula.sh "tests/drivers/$${dosya}_test.kem" || rc=1; \
	done; exit $$rc
