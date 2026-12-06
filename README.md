# Leveraged Single-Stock ETF Explorer

MSF 8615 Derivatives, Villanova University · Team: Shane Gorman, Aidan Shay

**Live app:** [Streamlit link, once deployed]

The app to run and grade is `lev_etf_app.py`. It is the companion to our class presentation on
leveraged single-stock ETFs.

## The question
A 2x single-stock ETF promises twice the stock's return for one day. What does the fund have to do
every day to keep that promise, who earns what along the way, and why does an investor who holds it
for weeks or months end up with something other than twice the stock's return?

## Inputs and outputs
- **Inputs (sidebar):** the daily leverage target (2x, 1.5x, -1x or -2x) and, if "Include costs" is
  on, three annual rates in percent: the SOFR / T-bill rate, the swap spread over SOFR and the
  fund's expense ratio.
- **Tab 1, one day:** you enter a starting NAV in dollars and the stock's move for the day in
  percent. The app shows the swap payment, the new NAV, the new swap notional, the rebalancing trade
  in dollars (buy or sell), and what investors, the issuer and the bank each earn that day. With
  costs on, the step table adds a row for each cost so that the steps add up to the new NAV.
- **Tab 2, a price path:** you pick a choppy path, a trending path or a simulated random path. The
  app shows the stock's return, the fund's return, the leverage multiple times the stock's return,
  and the gap between the last two, with charts of the swap notional and each day's trade.
- **Tab 3, trend vs. volatility:** you pick a volatility, a holding period in trading days and a
  number of simulated paths. The app shows how often the fund ends up behind the leverage multiple
  times the stock's return, the median fund return (simulated and from the closed form), and the
  rule-of-thumb volatility drag as a log return.

Units: rates and volatility are entered in percent per year and converted to decimals in the code;
returns are simple returns unless a label says "log terms"; one day is 1/252 of a year.

## Data
The app uses no market data, so `data/` is empty. Every number on screen is computed from the
inputs the user chooses.

| File in `data/` | Source | Date and time saved | Terms of use: can it be public? |
|---|---|---|---|
| (none) | No data files are used | n/a | n/a |

What is observed and what is assumed:
- **Observed:** nothing. The app does not describe any actual fund or stock.
- **Assumptions:** the cost defaults (SOFR 4.30%, swap spread 0.50%, expense ratio 1.00%) are
  illustrative values that we chose, not quoted rates. The app labels them that way in the sidebar.
- **Scenarios:** the choppy path (+5%, -5% alternating for 20 days) and the trending path (+1% a day
  for 20 days) come from our slides. The random paths are simulated: tab 2 uses a seed the user
  can change (default 7) and tab 3 uses a fixed seed (42).

## Method
The fund is modeled as a total return swap that settles and resets every day.

One day, with `L` the leverage target, `r` the stock's return that day and `dt = 1/252`:

```
swap payment to fund  = L x NAV x r
T-bill interest       = NAV x rf x dt
financing to the bank = L x NAV x rf x dt + |L| x NAV x spread x dt
expense ratio         = NAV x fee x dt
new NAV               = max(NAV + swap payment + interest - financing - expense, 0)
rebalancing trade     = L x new NAV - L x NAV x (1 + r)
```

- Investors' money sits in T-bills as collateral and earns the risk-free rate. The bank pays the
  fund the stock's return on a notional of `L x NAV`, and the fund pays the bank SOFR plus a spread
  on that notional. An inverse fund (negative `L`) receives SOFR on its short and still pays the
  spread.
- A positive trade means the bank's hedge buys stock at the close; a negative trade means it sells.
  With no costs the trade simplifies to `L x (L - 1) x r x NAV`. Since `L x (L - 1)` is positive for
  2x, 1.5x, -1x and -2x, every one of these funds buys after an up day and sells after a down day.
- NAV cannot go below zero, because investors cannot lose more than they put in.

Over many days the fund compounds `1 + L x r` each day, while the stock compounds `1 + r`. That is
why the fund's return over a period is not `L` times the stock's return over the same period. The
rule of thumb for the difference, in log terms, is

```
ln(fund growth) = L x ln(stock growth) - L x (L - 1) / 2 x volatility^2 x years
```

Random paths use a lognormal (geometric Brownian motion) model with constant volatility:
`daily return = exp((drift - vol^2 / 2) x dt + vol x sqrt(dt) x z) - 1`, with `z` standard normal.
In that model the fund's median return over `T` years, with no costs and continuous rebalancing, is
`exp(L x drift x T - L^2 x vol^2 x T / 2) - 1`, which tab 3 shows beside the simulated median.

Sources: our class presentation "Leveraged Single-Stock ETFs" (slides 3, 4 and 6 hold the worked
examples that four of the tests reproduce). The 2x leverage ceiling mentioned in the sidebar is SEC
Rule 18f-4, which limits a fund's value-at-risk to 200% of its reference portfolio; in late 2025 SEC
staff told issuers that proposed 3x and 5x funds do not meet it
([etf.com, Dec. 3, 2025](https://www.etf.com/sections/features/sec-says-no-5x-etfs)).

## Tests
Run `pytest` (47 tests). GitHub also runs them on every push.

- `tests/test_lev_etf.py` (8 tests): four compare the code with the numbers on slides 3, 4 and 6
  of our presentation. The other four are consistency checks: the shortcut against the full
  calculation, the fast path against the slow path, the NAV floor, and costs lowering NAV.
- `tests/test_lev_etf_checks.py` (29 tests): checks whose expected values do not come from our
  slides. Each test names its source in a comment, and all but one take their expected value from
  outside the code being tested (the exception is labeled a consistency check).
  - **Hand calculations:** one day with all three costs switched on (NAV 100 dollars, 2x, stock
    +10% gives a new NAV of 119.975; the same day for a -2x fund gives 80.043254), the interest an
    inverse fund receives, a wipeout day, the drag formula and the closed-form median.
  - **Closed forms against the day-by-day loop:** the choppy path (`0.99^10`), the trending path
    (`1.02^20`), and a flat stock held for a year with costs.
  - **Simulation against formula:** the drag measured directly on 4,000 simulated paths, the
    simulated median against the lognormal closed form, the simulated volatility against the
    input, and the mean return against the drift.
  - **Identities and limits:** a long and a short swap cancel, a 1x fund is the stock, a zero move
    means no trade, and the trade follows the stock's direction.
  - **Invalid inputs:** negative NAV, a stock losing more than 100%, negative spread, fee,
    volatility or time, zero days and missing (NaN) values all raise an error.
- `tests/test_pricing.py` and `tests/test_swaps.py` (10 tests) belong to the template's starter
  example and to a swap pricer we built for practice. Neither is part of the app we present.

Tolerances: checks on exact values use `1e-9` or tighter. Hand-calculated values written to six
decimals are compared at `1e-6`, and values written to four decimals at `1e-4`. The five simulation
checks use 0.01 or 0.02, because the drag formula assumes continuous rebalancing and simulated
figures carry sampling noise.

What the tests cannot tell you: they show that the code does the arithmetic of our model correctly.
They do not show that the model matches how any actual fund behaves. The slides are not in this
repository, so the four slide tests can only be checked against the deck itself. Four numbers are
computed in `lev_etf_app.py` and have no test of their own: the "no reset" line and the gap on
tab 2, the share of days the trade follows the stock, and the share of paths where the fund trails.

The agent skill in `.agents/skills/check-the-numbers/` tells coding agents how to add checks like these.

## How to run
In a GitHub Codespace, or in VS Code on your laptop (first follow
[`docs/local-setup.md`](docs/local-setup.md); this also works where Codespaces are blocked):
```
pip install -r requirements.txt
pytest
streamlit run lev_etf_app.py
```
New to Streamlit? [`docs/streamlit.md`](docs/streamlit.md) explains how an app works (the script
reruns from top to bottom on every click), with caching, layout and deployment.

## Limitations
- The model is close-to-close. It has no intraday moves, so it cannot show a fund being wiped out
  inside a single day or the bank's loss when a stock gaps through the fund's whole NAV.
- When NAV hits the zero floor the app stops there. Who absorbs the loss beyond that point is not
  modeled.
- The bank's hedge trades at the closing price with no market impact and no trading costs, and the
  fund trades at NAV with no tracking error, premium or discount.
- Costs accrue over 252 trading days a year. Actual SOFR financing accrues on calendar days.
- Dividends are folded into the stock's daily return.
- Random paths assume constant volatility and no jumps, which understates how single stocks move
  around earnings. They are scenarios, not forecasts.
- Tab 3 leaves out costs even when "Include costs" is on, and it uses one fixed random seed. At
  the default settings its simulated median (-35.3%) sits about 5 percentage points from the
  closed form (-30.2%), which is why the tab shows both.
- The volatility drag figure is an approximation in log terms, so it is not the same thing as the
  gap in simple returns that tab 2 shows. It assumes continuous rebalancing, and with daily
  rebalancing it understates the drag at very high volatility: for a -2x fund at 150% volatility
  over a year the formula gives -6.75 where our simulation gave about -7.3.
- With costs on, the day's net cost can set the direction of the rebalancing trade when the stock
  barely moves (a 2x fund on a flat day sells about five cents per 100 dollars of NAV).
- When the NAV floor binds, the app still reports the day's fee and spread in full.
- The cost defaults are our assumptions. The app says nothing about what any actual fund charges.

## AI use
We used AI coding tools and logged each use in [`AI_LOG.md`](AI_LOG.md). [Shane: one line on the
tool used for the original build on Nov. 10.] On Dec. 6 Aidan used Claude (Anthropic) to review the
app against the critic instructions, add input validation and on-screen scenario labels, write the
checks in `tests/test_lev_etf_checks.py` and draft this README, and then had a separate Claude agent
run the critic again in a fresh session. Both sets of findings and what we did about each one are in
section 2 of the log.

## Team contributions
| Name | GitHub username | Main contributions |
|---|---|---|
| Shane Gorman | ShaneG1111 | `lev_etf.py`, `lev_etf_app.py`, the eight slide tests, the swap practice build |
| Aidan Shay | Ashay4719 | Input validation and scenario labels, `tests/test_lev_etf_checks.py`, this README and the AI log, drafted with Claude as logged |

---

## Project objective: explain and verify
The team can explain what the app computes, why the method fits the question, and how each
displayed number was verified, and every member presents part of the group demo. The team is
responsible for the output, whoever or whatever wrote the code. The evidence: tests against
independent numbers (`tests/`) and `AI_LOG.md` (AI use, the critic's review, examiner practice),
scored against [`RUBRIC.md`](RUBRIC.md). Every member also makes at least one commit under their
own GitHub account (criterion 7).

## Files in this repository
| File | Who uses it | What it is for |
|---|---|---|
| `README.md` | You | This page: the question, data, method, checks, limitations and team |
| `AI_LOG.md` | You | How you used AI, the critic's findings and your fixes, and examiner practice |
| `RUBRIC.md` | You read it | How the app is graded |
| `AGENTS.md` | The agent | Standing rules it reads every session. Add a rule when it repeats a mistake |
| `PLAN.md` | The agent | Notes on the current task, so a new session can pick up where the last one stopped |
| `lev_etf_app.py`, `lev_etf.py`, `tests/test_lev_etf*.py` | Code | Our app: the page, the formulas and the checks |
| `app.py`, `pricing.py`, `swap_app.py`, `swaps.py` | Code | The template's starter example and a swap pricer we built for practice; not part of the app we present |
| `data/` | Code | Empty: the app uses no market data |
| `docs/` | You, when needed | Guides: [laptop setup](docs/local-setup.md), [coding agents](docs/agent-setup.md), [Streamlit](docs/streamlit.md), [git as a team](docs/git-and-teamwork.md) |

To read a `.md` file with its formatting: on github.com, click it. In a Codespace, right-click it
and choose **Open Preview** (Ctrl+Shift+V).

## Working with agents
Set up the agent you want with [`docs/agent-setup.md`](docs/agent-setup.md): GitHub Copilot (free
for students), Antigravity CLI, Codex or Claude Code. All of them read `AGENTS.md`. Use each tool's
built-in plan mode to plan a step. Two review helpers live in `.github/agents/`:
- `critic`: adversarial review in a new session; cannot edit files; findings go in `AI_LOG.md`
- `examiner`: asks practice questions for the group demo and scores them against `RUBRIC.md`

In Copilot, pick them from the agent menu. In other tools, start a new session and ask the agent
to read the file and follow it (`docs/agent-setup.md` has the prompt).

## Working as a team
See [`docs/git-and-teamwork.md`](docs/git-and-teamwork.md): pull before you start, one owner per
file, push when a piece of work is done, and what to do when git reports a merge conflict.
