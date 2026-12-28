ifndef DALGA139_DAHIL
DALGA139_DAHIL := 1
.PHONY: calistir_masa139
calistir_seri_qmp: calistir_masa139
calistir_masa139:
	@python3 -B tests/drivers/masa139/palet.py
endif
