.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara595 demo

grafico:
	./bin/ara595 grafico assets/grafico.svg

serve:
	./bin/ara595 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara595 demo > /dev/null
	./bin/ara595 analisar exemplo/rotina.json > /dev/null
	./bin/ara595 grafico /tmp/grafico-595.svg
	diff assets/grafico.svg /tmp/grafico-595.svg

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
