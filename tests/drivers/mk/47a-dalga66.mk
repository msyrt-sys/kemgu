
.PHONY: test-dalga66 dalga66-ilkel
test-dalga66: dalga66-ilkel
dalga66-ilkel:
	+$(MAKE) build/kemgu$(EXE) build/codegen$(EXE) build/kdl_runtime.o build/kdl_runtime_mmio.o
	@bash otomasyon/chatgpt/dogrula.sh tests/drivers/ag/gizli_*_test.kem tests/drivers/ag/tls_kripto_test.kem tests/drivers/ag/ssh_sifre_test.kem
	@python3 -B tests/drivers/gizli/yapi.py

.PHONY: dalga66-qemu _dalga66-qemu
test-dalga66: dalga66-qemu
dalga66-qemu:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _dalga66-qemu
_dalga66-qemu: $(X86_KAHIN_ON) calistir_kem_os_arm
	@for d in kemgu codegen; do python3 -B tests/drivers/gizli/ret.py build/$$d || exit $$?; done
	@for d in kemgu codegen; do python3 -B tests/drivers/gizli/iki.py build/$$d || exit $$?; done
	@for d in kemgu codegen; do python3 -B tests/drivers/gizli/qemu66.py build/$$d || exit $$?; done

dalga66-ilkel: dalga66-defter
.PHONY: dalga66-defter
dalga66-defter:
	@python3 -B tests/drivers/gizli/defter.py

.PHONY: dalga66-hibrit
dalga66-hibrit:
	@python3 -B tests/drivers/gizli/hibrit.py

.PHONY: dalga66-belge
test-dalga66: dalga66-belge
dalga66-belge:
	@python3 -B tests/drivers/gizli/belge.py --g6
