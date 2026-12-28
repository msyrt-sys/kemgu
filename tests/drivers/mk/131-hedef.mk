# Sürücü alt yapımında konak şemsiyesi üzerinden çalışır.
.PHONY: calistir_hedef131
calistir_mmio_mock_test kapi_sinifi_derleyici: calistir_hedef131
calistir_hedef131: build/kemgu$(EXE)
	@python3 -B -X utf8 tools/kapi/hedef131.py

# Kanıtlar hızlı kapıdan bağımsız çağrılabilir. Konak kâhini Linux'ta
# GNU ld --wrap ve open_memstream kullanır.
.PHONY: hedef131-kanit
calistir_mmio_mock_test: hedef131-kanit
hedef131-kanit: build/kemgu$(EXE)
	@python3 -B -X utf8 test/hedef131/bozma.py
	@if [ "$$(uname -s)" = Linux ]; then python3 -B -X utf8 test/hedef131/eslik.py; \
	  else echo "ATLANDI: hedef131 ASan karsilastirmasi Linux gerektirir"; fi
