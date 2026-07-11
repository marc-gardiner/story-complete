"""Story Complete — NSM validation engine.

The modules here are imported flat (`from _common import ...`), not as
`nsm.` submodules: each one puts its own directory on sys.path at import time.
That keeps `python nsm/validate.py` working from a clone while also letting the
package be pip-installed into a spec repository that does not vendor the engine.
"""
