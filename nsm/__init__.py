"""Story Complete — NSM validation engine.

A regular package: modules import each other relatively (`from ._common import ...`).
The files a human runs directly (`python nsm/validate.py`, `python nsm/_ratify.py`)
carry a small script shim that puts the repo root on sys.path and re-enters the
package, so both the clone workflow and the pip-installed engine use one import style.
"""
