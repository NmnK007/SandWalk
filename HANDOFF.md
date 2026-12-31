# SANDWALK — Every Move Makes a Sound

## Current status
Milestones 0–7 are implemented and runtime-verified locally. Project: `D:\Sandwalk`. Standalone Python 3.14.11: `D:\Tools\Python\Python31411\python.exe`. Project environment: `D:\Sandwalk\.venv`. Streamlit is running at `http://127.0.0.1:8501` in the current session.

## Implemented
- Seeded grid world with obstacles, spice, machine position, water, vibration spread/decay, and dynamic worm exposure.
- Water-limited A* routes with non-negative operational edges; destination selection scores expected spice against operational costs. Manhattan distance is an admissible heuristic. Harvest water is reserved, and movement water is enforced as a hard step limit.
- Pareto search labels over route cost and step count to avoid redundant route expansion. This resolved a slow initial AppTest render.
- Shortest, lowest-risk, and balanced route comparisons.
- S-04 low-vibration spoof, neighbor/physical-prior anomaly detection and confidence reduction.
- Physical expected yield vs reported yield review with cautionary language.
- SHA-256 JSONL hash chain and verification. Each mission writes a unique JSONL file under `data/events/`.
- Streamlit control room with polished brand header, responsive terrain map, metric cards, grouped controls, route comparison cards, and tabbed sensor/yield/evidence panels. Existing mission advance, spoof/clear, water cut, reset, reported-yield adjustment, alerts, and persistent per-mission ledger remain available.
- Standard-library unit tests: 13/13 pass.

## Architecture
- `app.py`: Streamlit interface.
- `src/sandwalk/config.py`: immutable config and weights.
- `world.py`: world and simulation updates.
- `planner.py`: A* and route comparison.
- `risk.py`: normalized exposure estimator.
- `sensors.py`: sensor observations, spoofing, trust, and yield comparison.
- `reconciliation.py`: reconciliation API export.
- `ledger.py`: event hash chain.
- `simulation.py`: mission feedback loop.
- `tests/test_sandwalk.py`: unittest coverage.

## Important decisions and limitations
Operational route edges are non-negative; candidate spice destinations are scored after finding feasible routes, avoiding negative reward edges. Movement water is a hard constraint, and harvest water is reserved. Risk/trust equations are simulated rules, not validated physical models. Streamlit 1.69 emits a deprecation warning for `use_container_width`; it remains for compatibility with the declared Streamlit lower bound 1.38. AppTest also emits its expected bare-mode ScriptRunContext warning. Neither prevented startup or interaction tests.

## Commands
```powershell
cd D:\Sandwalk
$pythonExe = 'D:\Tools\Python\Python31411\python.exe'
New-Item -ItemType Directory -Force tmp, .cache\pip | Out-Null
$env:TEMP = 'D:\Sandwalk\tmp'; $env:TMP = 'D:\Sandwalk\tmp'
$env:PIP_CACHE_DIR = 'D:\Sandwalk\.cache\pip'
& $pythonExe -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install -r requirements.txt
& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v
& '.\.venv\Scripts\python.exe' -m streamlit run app.py
```

## Testing status
Passed: `D:\Sandwalk\.venv\Scripts\python.exe -m unittest discover -s tests -v` — 13/13 tests, final run 0.056 seconds. After UI polish, passed Streamlit `AppTest` for initial render, mission advance, S-04 spoof, yield discrepancy control, water cut, spoof clear, ledger verification, and reset. The refreshed live server returned HTTP 200 from `GET /_stcore/health` (body `ok`) and `/`. Installed Streamlit 1.69.0 from the sole direct requirement in `requirements.txt`. No app dependency was installed globally.

## Storage and environment
Workspace, `.venv`, pip cache (`D:\Sandwalk\.cache\pip`), and temporary files (`D:\Sandwalk\tmp`) are on D:. Python base install is on D: at `D:\Tools\Python\Python31411`. WindowsApps aliases and `py` were not used. Before setup, reported free space was C: 293 GB and D: 220.8 GB. Application dependencies remain in `.venv`.

## Remaining work / next steps
1. Optionally inspect the open dashboard at `http://127.0.0.1:8501`.
2. If raising the minimum Streamlit version above 1.38, replace deprecated `use_container_width` arguments with the newer `width` API.
3. Rerun the unit suite and AppTest flow after future changes.

## Last completed milestone
Milestone 7 runtime verification completed on 2026-12-31: Python 3.14.11, D: virtual environment/cache/temp, 13 tests passing, AppTest controls passing, and the Streamlit service healthy on localhost. The live app process is still running in the current terminal session.
