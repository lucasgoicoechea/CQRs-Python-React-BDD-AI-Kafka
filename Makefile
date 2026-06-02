.PHONY: help lint test static-check compose-config compose-up

help:
	@echo "Static review is available now; runtime commands require installed dependencies."
	@echo "  make static-check  Parse Python and JSON; reject conflict markers and trailing whitespace."
	@echo "  make lint          Alias for the dependency-free static review."
	@echo "  make test          Explain the intentionally deferred runtime test step."
	@echo "  make compose-config Validate the Compose reference without starting services."
	@echo "  make compose-up    Explicitly start local services."

lint: static-check

test:
	@echo "Runtime tests are intentionally deferred. Install backend and client dependencies before execution."

static-check:
	@python -c "import ast,json,pathlib; root=pathlib.Path('.'); [ast.parse(p.read_text(encoding='utf-8'), filename=str(p)) for p in root.rglob('*.py')]; [json.loads(p.read_text(encoding='utf-8')) for p in root.rglob('*.json')]; files=[p for p in root.rglob('*') if p.is_file()]; marker=chr(60)*7; bad=[str(p) for p in files if any(line.rstrip('\\r\\n').endswith((' ', '\\t')) for line in p.read_text(encoding='utf-8', errors='ignore').splitlines(keepends=True)) or marker in p.read_text(encoding='utf-8', errors='ignore')]; assert not bad, 'static issues: '+', '.join(bad); print('static-check: passed')"

compose-config:
	@docker compose -f infra/compose/compose.yaml config

compose-up:
	@docker compose -f infra/compose/compose.yaml up --build
