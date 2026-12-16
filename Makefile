# Everything here stays inside this folder: .venv, runs and caches live in the repo.
.DEFAULT_GOAL := help
.NOTPARALLEL:

.PHONY: help app app-debug demo doctor test assets clean

help: ## Show this list
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-10s %s\n", $$1, $$2}'

app: ## Set up .venv and install Updraft
	bash scripts/install.sh

app-debug: ## Same as app, with UPDRAFT_DEV=1
	UPDRAFT_DEV=1 bash scripts/install.sh

.venv/.stamp:
	bash scripts/install.sh
	@touch .venv/.stamp

demo: .venv/.stamp ## Run the offline demo into runs/ (no key, no network)
	.venv/bin/updraft demo --out runs

doctor: .venv/.stamp ## Check this machine
	.venv/bin/updraft doctor

test: .venv/.stamp ## Run the tests
	.venv/bin/python -m pytest


assets: .venv/.stamp ## Render the launch images and the hook GIF into assets/ (needs: pip install -e ".[assets]")
	.venv/bin/python tools/render_assets.py --out assets --frames-dir runs/gif
	ffmpeg -loglevel error -y -framerate 10 -i runs/gif/f-%03d.png \
	  -vf "scale=720:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" \
	  -loop 0 assets/updraft-hook-talk-small.gif
	@ls -l assets/updraft-hook-talk-small.gif
	.venv/bin/updraft demo --out runs >/dev/null
	cp runs/demo.png assets/updraft-app-plan-dark.png
	cp runs/states/confirm.png assets/updraft-app-confirm-dark.png

clean: ## Remove .venv, runs, build output and caches
	rm -rf .venv runs build dist *.egg-info src/*.egg-info .pytest_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
