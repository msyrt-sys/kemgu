ifndef SURUM143_DAHIL
SURUM143_DAHIL := 1

.PHONY: surum143_girdiler
surum143_girdiler: $(filter %.o,$(X86_KAHIN_ON)) $(BUILD)/bm_a64_start.o
endif
