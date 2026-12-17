#!/usr/bin/env python3
"""Standard entrypoint (layout audit Dec 16, 2026). Runs the original
suite script(s) unchanged, in order. Extra CLI args pass to the last script."""
import subprocess, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = ['stock_intraday_backtest.py', 'crypto_trend_backtest.py', 'crypto_lowfreq_backtest.py']
if __name__ == "__main__":
    for i, s in enumerate(SCRIPTS):
        args = sys.argv[1:] if i == len(SCRIPTS) - 1 else []
        print(f"=== {s} {' '.join(args)}", flush=True)
        r = subprocess.run([sys.executable, os.path.join(HERE, s), *args], cwd=HERE)
        if r.returncode:
            sys.exit(r.returncode)
