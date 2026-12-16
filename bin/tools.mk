# Included by every Makefile. The Python that runs the build: the virtual environment in
# ~/.local/share/multiply.by/venv that install-tools makes (its bin first on PATH, so every
# python3, in recipes and in the scripts they start, is that one), else python3. `make PY=...`
# names another for the model calls.
VENV := $(HOME)/.local/share/multiply.by/venv
export PATH := $(VENV)/bin:$(PATH)
PY ?= python3
