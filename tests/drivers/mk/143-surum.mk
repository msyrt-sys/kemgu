ifndef SURUM143_DAHIL
SURUM143_DAHIL := 1

.PHONY: surum143_girdiler calistir_surum143
surum143_girdiler: $(filter %.o,$(X86_KAHIN_ON)) $(BUILD)/bm_a64_start.o

# Kök yapımdan sürücü alt yapımına gelen seri kabuk deneyi.
calistir_seri_qmp: calistir_surum143
calistir_surum143:
	@python3 -B -X utf8 tests/surum143/kurtarma.py
	@python3 -B -X utf8 tests/surum143/prova.py
endif
