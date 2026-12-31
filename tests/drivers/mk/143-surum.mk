ifndef SURUM143_DAHIL
SURUM143_DAHIL := 1

.PHONY: surum143_girdiler calistir_surum143
surum143_girdiler: $(filter %.o,$(X86_KAHIN_ON)) $(BUILD)/bm_a64_start.o

# Kök yapımdan sürücü alt yapımına gelen seri kabuk deneyi.
calistir_seri_qmp: calistir_surum143
# Provanın iki arşiv üretimi kendi içinde sıralı kalır. Kurtarma
# deneyi bağımsız geçici dizinde, editör de ayrı paketlerle çalışır.
.PHONY: surum143_prova surum143_kurtarma
calistir_surum143: surum143_prova surum143_kurtarma
surum143_kurtarma:
	$(if $(filter Windows_NT,$(OS)),@echo "ATLANDI (Windows: Linux paketi): $@",@python3 -B -X utf8 tests/surum143/kurtarma.py)
surum143_prova:
	$(if $(filter Windows_NT,$(OS)),@echo "ATLANDI (Windows: Linux paketi): $@",@$(if $(shell command -v qemu-system-x86_64),,SURUM143_YALNIZ_KONAK=1 )python3 -B -X utf8 tests/surum143/prova.py)
endif
