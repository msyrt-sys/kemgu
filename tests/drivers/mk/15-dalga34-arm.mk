
DALGA34_ARM ?= http
DALGA34_X86_KAPILARI := gzip sunucu-gzip aralik gif jpeg metin degistir alanla iz gunluk izleme tablo kelime png gruplar tablo_grafik jpeg_ilerleme
DALGA34_ARM_KAPILARI := http medya
DALGA34_BIRIM := ag/http ekran/gif ekran/jpeg ekran/izleme uygulama/degistir
.PHONY: calistir_dalga34_arm _calistir_dalga34_arm test_dalga34 _test_dalga34 \
	_test_dalga34_x86 _test_dalga34_arm _test_dalga34_birim

calistir_dalga34_arm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga34_arm

_calistir_dalga34_arm: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@case "$(DALGA34_ARM)" in http|medya) ;; *) exit 2 ;; esac
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- "tests/qemu/dalga34_arm_$(DALGA34_ARM)_kahin.py"

test_dalga34:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _test_dalga34

_test_dalga34: _test_dalga34_x86 _test_dalga34_arm _test_dalga34_birim lint calistir_bm_x86_belge15

_test_dalga34_x86: $(X86_KAHIN_ON)
	@rc=0; for kapi in $(DALGA34_X86_KAPILARI); do bash tests/drivers/dalga34_x86.sh "$$kapi" || rc=1; done; exit $$rc

_test_dalga34_arm: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@rc=0; for kapi in $(DALGA34_ARM_KAPILARI); do \
		PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- "tests/qemu/dalga34_arm_$${kapi}_kahin.py" || rc=1; \
	done; exit $$rc

_test_dalga34_birim: $(BUILD)/codegen$(EXE) $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	@rc=0; for dosya in $(DALGA34_BIRIM); do \
		bash otomasyon/chatgpt/dogrula.sh "tests/drivers/$${dosya}_test.kem" || rc=1; \
	done; exit $$rc
