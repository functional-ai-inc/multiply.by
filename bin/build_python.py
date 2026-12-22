"""Run the script that imports this with a Python that has the build's packages.

bin/install-tools puts the packages of requirements.txt in a virtual environment,
~/.local/share/multiply.by/venv. make finds it (tools.mk puts it first on PATH), but a script
started by hand from a shell without it on PATH (a fresh clone, a visitor's desktop, an agent's
shell, which reads no ~/.profile) gets a python3 without the packages. Imported before them: when
this Python lacks one of them and the venv is there, the script starts again with the venv's
python3, the same arguments and the same folder. A Python that has them all is kept, so one
named with `make PY=...` or one with the packages installed some other way still runs.
"""
import importlib.util
import os
import sys

VENV = os.path.expanduser("~/.local/share/multiply.by/venv")
# requirements.txt, by the names they are imported as.
MODULES = ("markdown_it", "PIL", "playwright", "anthropic", "openai", "google.genai")


def missing(name):
    try:
        return importlib.util.find_spec(name) is None
    except ImportError:  # "google.genai" with no google package at all
        return True


python = os.path.join(VENV, "bin", "python3")
# Only a script started from its file can start again (not python3 -c or a prompt).
if (sys.argv and os.path.isfile(sys.argv[0])
        and os.path.realpath(sys.prefix) != os.path.realpath(VENV) and os.access(python, os.X_OK)
        and any(missing(name) for name in MODULES)):
    os.execv(python, [python] + sys.argv)
