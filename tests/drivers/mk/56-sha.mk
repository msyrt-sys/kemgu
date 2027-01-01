ifndef SHA56_DAHIL
SHA56_DAHIL := 1
.PHONY: calistir_sha56
calistir_mmio_mock_test: calistir_sha56
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
# SHA-256, HMAC ve HKDF: FIPS 180-4, RFC 4231, RFC 5869, hashlib esligi ve her bolunme. 300 sn yalniz asilma bekcisi.
calistir_sha56: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(wildcard tests/sha56/*) stdlib/kripto/karma.kem stdlib/kripto/hkdf_sha256.kem
	@timeout 300 $(D102_KONAK) konak $(D102_YOLLAR) -- tests/sha56/kapi.py
else
calistir_sha56:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
