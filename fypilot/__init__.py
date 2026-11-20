"""
FYPilot Core — the Python business-logic engine of FYPilot.

FYPilot (https://fypilot.vercel.app) is a mobile-first web platform that automates
the Final Year Project lifecycle at FAST NUCES. The deployed prototype runs its
rules in the browser (vanilla JavaScript). This package is the Python
implementation of the same rules — the server-side core planned for the backend
phase — written 1:1 from the prototype's source so that every rule can be tested
with Pytest.

Modules
-------
validators    University e-mail, password, sign-up, proposal and funding rules
auth          Roles, login, session store (with read-back health check), role guard
milestones    Proposal -> Mid-Eval -> Final Eval -> Library Pledge tracker
funding       Funding requests and supervisor-only approval (restricted function)
archive       Past-FYP archive search, filter and details
grading       Supervisor rubric total and letter grade
originality   Proposal similarity / originality risk check
dependencies  Activity 4 component model, dependency matrix and failure-impact BFS
turnstile     Cloudflare Turnstile bot-check client + Worker request rules
utils         HTML escaping, initials, file-size and PKR formatting
"""

__version__ = "1.0.0"
__all__ = [
    "validators", "auth", "milestones", "funding", "archive",
    "grading", "originality", "dependencies", "turnstile", "utils",
]
