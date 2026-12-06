# PLAN.md

The team's working plan. Agents read and update this file, so a new session can pick up where
the last one stopped. Keep it short; replace old content instead of adding to it.

## Current goal
Get the leveraged single-stock ETF explorer (`lev_etf_app.py`) ready for the App Demo on Tuesday, Dec. 8, 2026 at 2:30 PM.

## Decisions so far
- 2026-11-10: the app models the fund as a total return swap that settles and resets daily; costs are off by default so the screen matches our slides.
- 2026-12-06: `lev_etf_app.py` is the app we present and deploy. `app.py` (template example) and `swap_app.py` (practice build) stay in the repo but are not part of it.
- 2026-12-06: units are years for time (one day = 1/252), annual decimals for rates and volatility in the code, percent in the app's inputs.
- 2026-12-06: formulas raise `ValueError` on impossible inputs (negative NAV, a stock losing more than 100%, negative spread, fee, volatility or time).
- 2026-12-06: the app uses no market data; cost defaults and simulated paths are labeled on screen as assumptions and scenarios.

## Next steps
1. Aidan commits the Dec. 6 changes under his own GitHub account and checks the green tick on GitHub.
2. Shane (repo owner) deploys on Streamlit Community Cloud with main file `lev_etf_app.py`, then the link goes in the README.
3. Shane adds his AI-use rows to `AI_LOG.md` for the Nov. 10 build; Aidan adds his GitHub username to the README.
4. Run the examiner with both of us answering, and paste its report into `AI_LOG.md` section 3.
5. Each of us submits the Streamlit link and the repo link on Brightspace.

## Open questions
- The rubric says teams have 3-5 students and we are two. Confirm with Prof. Velthuis.
- Add the Hull section on total return swaps to the README's Method section.
