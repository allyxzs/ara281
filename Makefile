.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara281 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara281 demo

grafico:
	./bin/ara281 grafico assets/grafico.svg

serve:
	./bin/ara281 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara281 demo > /dev/null
	./bin/ara281 analisar exemplo/turma.json > /dev/null
	./bin/ara281 grafico /tmp/grafico-281.svg
	diff assets/grafico.svg /tmp/grafico-281.svg

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
