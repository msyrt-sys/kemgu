ifndef KILAVUZ_DAHIL
KILAVUZ_DAHIL := 1

.PHONY: kurulum_komutlari
calistir_kurulum: kurulum_komutlari
kurulum_komutlari:
	@python3 -B -X utf8 tools/kapi/kurulum.py
endif
