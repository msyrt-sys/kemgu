# Kök Makefile sabit bir include listesi kullanıyor. Bu iki alt make,
# Makefile.drivers üzerinden tüm mk dosyalarını okur (QEMU kontrolünden önce).
ifndef DALGA98_DAHIL
DALGA98_DAHIL := 1
calistir_seri_qmp: calistir_girdi98
dalga41-uzun: girdi98_genis
.PHONY: calistir_girdi98 girdi98_genis
ifeq ($(filter Makefile,$(MAKEFILE_LIST)),)
calistir_girdi98 girdi98_genis:
	+$(MAKE) -f Makefile -f tests/drivers/mk/98-girdi.mk $@
else
calistir_girdi98 girdi98_genis: $(BUILD)/kemgu$(EXE)
ifeq ($(shell uname -s),Linux)
calistir_girdi98:
	@python3 -B -X utf8 tools/kapi/girdi112.py
girdi98_genis:
	@python3 -B -X utf8 tests/girdi98/yarim.py
	@python3 -B -X utf8 tests/girdi98/boyut.py
	@python3 -B -X utf8 tests/girdi98/oturum.py
else
calistir_girdi98 girdi98_genis:
	@echo "ATLANDI (Linux RSS ve GNU time gerekli): $@"
endif
endif
endif
