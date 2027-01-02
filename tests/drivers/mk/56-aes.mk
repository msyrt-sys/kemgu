ifndef AES56_DAHIL
AES56_DAHIL := 1
.PHONY: calistir_aes56
calistir_mmio_mock_test: calistir_aes56
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
# Bit dilimli AES, GCM ve XTS. 300 sn yalnız asılma bekçisi, koşum birkaç saniye.
calistir_aes56: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o $(wildcard tests/aes56/*) \
        drivers/blok/aes_xts.kem drivers/kripto/gcm_ortak.kem drivers/kripto/aes_gcm.kem \
        drivers/ag/ssh_sifre.kem drivers/ag/tls_gcm.kem tests/ag196/boz.py
	@timeout 300 $(D102_KONAK) konak $(D102_YOLLAR) -- tests/aes56/kapi.py
else
calistir_aes56:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
