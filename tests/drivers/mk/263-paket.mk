ifndef PAKET263_DAHIL
PAKET263_DAHIL := 1
.PHONY: paket263 yinele263 denetle263 calistir_paket263
calistir_mmio_mock_test kapi_sinifi_diger: calistir_paket263

ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
paket263 yinele263 denetle263 calistir_paket263:
	+$(MAKE) -f Makefile -f tests/drivers/mk/263-paket.mk $@
else
ifeq ($(PLATFORM),linux)
paket263 yinele263: $(BUILD)/kemgu$(EXE)
denetle263:
	@python3 -IB -X utf8 tools/kurulum/denetle.py
paket263:
	@python3 -IB -X utf8 tools/kurulum/imaj.py
yinele263:
	@python3 -IB -X utf8 tests/paket263/ayni.py
PAKET263_ARAC := $(shell command -v qemu-system-x86_64 >/dev/null && command -v qemu-system-aarch64 >/dev/null && test -r /usr/share/OVMF/OVMF_CODE_4M.fd && test -r /usr/share/OVMF/OVMF_VARS_4M.fd && echo var)
ifeq ($(PAKET263_ARAC),var)
calistir_paket263: $(BUILD)/kemgu$(EXE)
	@timeout 240 python3 -IB -X utf8 tests/paket263/kapi.py
else
calistir_paket263:
	@echo "ATLANDI: paket263 QEMU x86_64, aarch64 ve OVMF gerektirir"
endif
else
calistir_paket263:
	@echo "ATLANDI: paket263 Linux gerektirir"
paket263 yinele263 denetle263:
	@echo "Linux gerekli"; exit 1
endif
endif
endif
