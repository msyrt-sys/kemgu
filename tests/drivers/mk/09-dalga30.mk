
DALGA30_X86 ?= dhcp
.PHONY: calistir_dalga30_x86 _calistir_dalga30_x86
calistir_dalga30_x86:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga30_x86

_calistir_dalga30_x86: $(X86_KAHIN_ON)
	@bash tests/drivers/dalga30_x86.sh "$(DALGA30_X86)"

.PHONY: calistir_dalga30_arm6 _calistir_dalga30_arm6
calistir_dalga30_arm6:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga30_arm6

_calistir_dalga30_arm6: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/dalga30_arm6_kahin.py

.PHONY: calistir_dalga30_armmedya _calistir_dalga30_armmedya
calistir_dalga30_armmedya:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _calistir_dalga30_armmedya

_calistir_dalga30_armmedya: calistir_kem_os_arm $(BUILD)/codegen$(EXE)
	@PYTHONDONTWRITEBYTECODE=1 python3 -B tools/kapi/konak.py aarch64 tests/qemu tools -- tests/qemu/dalga30_armmedya_kahin.py

.PHONY: test_dalga30 _test_dalga30 _test_dalga30_x86 _test_dalga30_birim
test_dalga30:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers _test_dalga30

_test_dalga30: _test_dalga30_x86 _test_dalga30_birim _calistir_dalga30_arm6 _calistir_dalga30_armmedya calistir_bm_x86_belge15
	@python3 tools/codex/dalga27_kilavuz.py

_test_dalga30_x86: $(X86_KAHIN_ON)
	@rc=0; for kapi in dhcp dns cgi iso zip fat usbnet sanal dizi tuzak oku ozet takvim bul http304 joliet zipyaz pano tablo; do \
		bash tests/drivers/dalga30_x86.sh "$$kapi" || rc=1; \
	done; exit $$rc

_test_dalga30_birim: $(BUILD)/codegen$(EXE) $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o
	@rc=0; for dosya in ag/dhcp_sunucu ag/dns_sunucu fs/iso9660 fs/zip uygulama/ozet; do \
		bash otomasyon/chatgpt/dogrula.sh "tests/drivers/$${dosya}_test.kem" || rc=1; \
	done; exit $$rc
