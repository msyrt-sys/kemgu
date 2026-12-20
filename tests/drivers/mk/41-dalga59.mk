
.PHONY: dalga59-g6 test-dalga59
test-drivers: test-dalga59
test-dalga59: dalga59-g6
dalga59-g6: dalga58-g6
	@python3 -B tests/drivers/uart/dalga59_sol.py
	@python3 -B tests/drivers/uart/dalga59_guc.py

.PHONY: dalga59-html
test-dalga59: dalga59-html
dalga59-html:
	@bash otomasyon/chatgpt/dogrula.sh $(addprefix tests/drivers/uygulama/t1_,$(addsuffix _test.kem,html dom dokum bulanik))

.PHONY: dalga59-css
test-dalga59: dalga59-css
dalga59-css:
	@bash otomasyon/chatgpt/dogrula.sh $(addprefix tests/drivers/uygulama/t1_,$(addsuffix _test.kem,css sec stil hesap css_bulanik))

.PHONY: dalga59-envanter
test-dalga59: dalga59-envanter
dalga59-envanter:
	@python3 -B tests/drivers/tarayici/envanter.py
	@python3 -B tests/drivers/tarayici/belge.py

.PHONY: dalga59-ek dalga59-olcum
test-dalga59: dalga59-ek
dalga59-ek:
	@bash otomasyon/chatgpt/dogrula.sh $(addprefix tests/drivers/uygulama/t1_,$(addsuffix _test.kem,kutu baglanti olcum))

dalga59-olcum: dalga59-ek
	@python3 -B tests/drivers/tarayici/olcum.py
