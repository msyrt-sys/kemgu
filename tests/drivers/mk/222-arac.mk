ifndef ARAC222_DAHIL
ARAC222_DAHIL := 1
.PHONY: calistir_arac222
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_arac222
ifneq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_arac222: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o tools/arac222/dene.kem.in tools/arac222/esit.kem.in
	@python3 -B -X utf8 tests/arac222/kapi.py
	@python3 -B -X utf8 tests/arac222/bicim_test.py
	@python3 -B -X utf8 tests/arac222/depo.py
	@python3 -B -X utf8 tests/arac222/dene_test.py
	@python3 -B -X utf8 tests/arac222/paket_test.py
	@python3 -B -X utf8 tests/arac222/soz.py
	@python3 -B -X utf8 tests/arac222/kilavuz.py
	@python3 -B -X utf8 tests/arac222/bagla_test.py
else
calistir_arac222:
	+$(MAKE) -f Makefile -f tests/drivers/mk/222-arac.mk $@
endif
endif
