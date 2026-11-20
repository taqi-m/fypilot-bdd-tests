# FYPilot — Python Application Testing with Pytest

**Group:** M. Waqas (23F-3041) · M. Taqi (23F-3026)
**Application:** FYPilot — https://fypilot.vercel.app · source: https://github.com/Waqas-Chohan/fypilot-prototype

## Project layout

| Path | What it is |
| --- | --- |
| `app/` | The real FYPilot web app (cloned from GitHub, with the 5 defect fixes applied) |
| `fypilot/` | FYPilot Core — the Python business-logic engine (validators, auth, milestones, funding, archive, grading, originality, dependency analysis, Turnstile) |
| `tests/` | 245 Pytest tests: unit, static, end-to-end (Playwright) and live-site |
| `tests/conftest.py` | Shared fixtures, custom markers, local web-server setup/teardown, failure-screenshot hook |
| `pytest.ini` | Pytest configuration (test paths, strict markers) |
| `reports/` | HTML test report, coverage report, screenshots, raw outputs, `fixes.patch` |

## Setup (one time)

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows   (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
playwright install chromium
```

## Run

```bash
pytest                                   # everything
pytest -v -m unit                        # only the fast unit tests
pytest -v -m e2e                         # drive the real app in Chromium
pytest -v -m e2e --headed --slowmo 500   # watch the browser (great for the demo)
pytest -m "not e2e and not live"         # no browser, no internet
pytest --cov=fypilot --cov-report=term-missing --cov-report=html:reports/coverage
pytest --html=reports/test-report.html --self-contained-html
pytest -k zero_amount -v                 # run tests whose name matches
```

Live-site tests run automatically when the PC is online and are **skipped** when offline.

## Results

| Run | Code | Passed | Failed | Skipped | XFail |
| --- | --- | --- | --- | --- | --- |
| Run 1 (baseline) | original | 223 | **12** | 9 | 1 |
| Run 2 (regression) | after fixes | **235** | 0 | 9 | 1 |

Line coverage of `fypilot/`: **99 %**.
