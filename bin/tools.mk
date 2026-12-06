# Included by every Makefile. The Python that runs the build: the virtual environment in
# ~/.local/share/multiply.by/venv that install-tools makes (its bin first on PATH, so every
# python3, in recipes and in the scripts they start, is that one), else python3.10 if there is
# one (this server), else python3. `make PY=...` names another for the model calls.
VENV := $(HOME)/.local/share/multiply.by/venv
export PATH := $(VENV)/bin:$(PATH)
PY ?= $(shell if [ -x "$(VENV)/bin/python3" ]; then echo python3; \
  elif command -v python3.10 >/dev/null; then echo python3.10; else echo python3; fi)
