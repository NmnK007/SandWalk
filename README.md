# SANDWALK

A local, simulated Arrakis spice-harvesting control room. It couples water-limited routing, vibration and worm exposure, independent sensor trust, yield reconciliation, and a SHA-256 evidence chain.

See [HANDOFF.md](HANDOFF.md) for architecture, current status, commands, and blockers.

When Python 3 is available, create `.venv` on D:, install `requirements.txt`, then run `python -m streamlit run app.py`. Run checks with `python -m unittest discover -s tests -v`.

All data and models are simulated; this prototype is not field validated.
