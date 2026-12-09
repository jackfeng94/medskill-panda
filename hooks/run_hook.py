"""Run one Medskill Panda hook script with the Python that launched this file.

Used on Windows when Claude Code runs hooks in PowerShell (no Git Bash): hooks.json then
calls `py` or `python` with this file instead of run-hook.sh. Like run-hook.sh it never
stops the user's work by itself: any error here exits 0 with no output.
"""
import os
import runpy
import sys

HOOKS = ("route_prompt.py", "plan_gate.py", "slop_on_save.py")


def main():
    sys.dont_write_bytecode = True
    if sys.version_info < (3, 8) or len(sys.argv) < 2 or sys.argv[1] not in HOOKS:
        return 0
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    sys.argv = [os.path.join(here, sys.argv[1])] + sys.argv[2:]
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
    except SystemExit as e:
        return e.code if isinstance(e.code, int) else 0
    except Exception:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
