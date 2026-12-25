# Kök dosya değişmeden: make -f Makefile -f tests/drivers/mk/90-stdlib.mk stdlib90
.PHONY: stdlib90 sozlesme90
stdlib90: kahin90_paketler sozlesme90
.PHONY: kahin90_paketler
kahin90_paketler:
	@python3 -B -X utf8 tools/kapi/python_paketleri.py kahin90
sozlesme90: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tools/belge/stdlib.py
	@python3 -B -X utf8 tests/stdlib/ek.py

.PHONY: kahin90
stdlib90: kahin90
kahin90: kahin90_paketler $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/stdlib/adim.py
	@python3 -B -X utf8 tests/stdlib/uc.py
	@python3 -B -X utf8 tests/stdlib/omur.py
	@python3 -B -X utf8 tests/stdlib/kahin.py

.PHONY: ornek90
stdlib90: ornek90
ornek90: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/stdlib/ornek.py

# Altı dilin araçlarını da gerektirdiği için bağımsız çağrılır.
.PHONY: karsilastir90
karsilastir90: $(BUILD)/kemgu$(EXE) $(BUILD)/kdl_runtime.o
	@python3 -B -X utf8 tests/stdlib/karsilastir.py
