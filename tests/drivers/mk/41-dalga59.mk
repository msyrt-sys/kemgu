
.PHONY: dalga59-g6 test-dalga59
test-drivers: test-dalga59
test-dalga59: dalga59-g6
dalga59-g6: dalga58-g6
	@python3 -B tests/drivers/uart/dalga59_sol.py
	@python3 -B tests/drivers/uart/dalga59_guc.py

.PHONY: dalga59-html
test-dalga59: dalga59-html

.PHONY: dalga59-css
test-dalga59: dalga59-css

.PHONY: dalga59-envanter
test-dalga59: dalga59-envanter
dalga59-envanter:
	@python3 -B tests/drivers/tarayici/envanter.py
	@python3 -B tests/drivers/tarayici/belge.py

.PHONY: dalga59-ek dalga59-olcum
test-dalga59: dalga59-ek

dalga59-olcum: $(if $(D84_BITEN),,dalga59-ek)
	@python3 -B tests/drivers/tarayici/olcum.py
