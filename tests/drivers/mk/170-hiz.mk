ifndef HIZ170_DAHIL
HIZ170_DAHIL := 1
# Dalga 167 senaryo denetiminin QEMU gerektirmeyen hız kuralı.
.PHONY: hiz170
calistir_senaryo167: hiz170
hiz170:
	@python3 -IB -X utf8 tests/drivers/hiz170/sina.py
	@python3 -IB -X utf8 tests/drivers/hiz170/denetle.py
endif
