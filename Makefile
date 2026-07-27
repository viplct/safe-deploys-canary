.PHONY: help run

# Pure standard library — no dependencies, no services, nothing to install.
PY ?= python3

help:
	@echo "make run  - simulate shipping a broken release two ways:"
	@echo "            big-bang (100% blast radius) vs canary + auto-rollback (~5%)"

run:
	$(PY) deploy/rollout_sim.py
