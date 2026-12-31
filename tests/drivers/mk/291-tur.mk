ifndef TUR291_DAHIL
TUR291_DAHIL := 1
.PHONY: calistir_tur291 calistir_tur291_arm
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
# Konak bölümünde gerçek okuyucu, ARM bölümünde kurulu masaüstü.
calistir_mmio_mock_test kapi_sinifi_diger: calistir_tur291
calistir_dalga35_arm_parite: calistir_tur291_arm
TUR291 := $(wildcard belgeler/tur/* ornekler/tur/*/*.kem tests/tur291/*.py tests/tur291/*.tsv) tests/html264/duzen.py
calistir_tur291: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o $(BUILD)/kdl_runtime_mmio.o $(TUR291) tests/html264/oku.kem.in
	@timeout 60 python3 -B -X utf8 tests/tur291/kapi.py

calistir_tur291_arm: private export KEMGU_ELF_ONBELLEK := 1
calistir_tur291_arm: private export KEMGU_HIZLANDIRICI := tcg
calistir_tur291_arm: calistir_kem_os_arm $(BUILD)/codegen$(EXE) $(TUR291) tests/masa261/masa.py \
        tests/masa254/gunluk.py tests/masa218/olc.py tests/qemu/cizim135.kem.in test/kullanici/masaustu.kem
	@timeout 60 $(D102_ARM) tests/tur291/konuk.py
else
calistir_tur291 calistir_tur291_arm:
	+$(MAKE) -f Makefile -f tests/drivers/Makefile.drivers $@
endif
endif
