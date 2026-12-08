# AI log

Three records in one file: how you used AI, what the critic found, and your examiner practice. Add
rows as you go; the rubric (criterion 5) looks for this file.

## 1. AI use
One row per meaningful use, as the syllabus requires. It also shows which parts you need to be able
to explain at the demo.

| Date | Who | Tool and model | What we asked | What we kept or changed | How we checked it |
|---|---|---|---|---|---|
| 2026-10-20 | (name) | GitHub Copilot, Auto | Explain pricing.py and the tests | Nothing changed | Read the code and ran pytest |
| 2026-11-10 | Shane | Claude app (Anthropic), Claude Opus 5.5 | First a practice interest rate swap pricer (`swaps.py`, `swap_app.py`, tests) to learn the template; then, from our Leveraged Single-Stock ETFs slide deck, an app that models the fund as a total return swap reset daily (`lev_etf.py`, `lev_etf_app.py`) with tests that reproduce the numbers on slides 3, 4 and 6 | Kept the code as Claude wrote it. After a first run Claude tidied the labels (long or short notional, signs on dollar amounts). I moved the files into the repo and committed them | Claude ran pytest and loaded each tab without errors. I ran pytest on my laptop (10 passed after the swap build, 18 after the ETF build), launched both apps and clicked through the three tabs of `lev_etf_app.py` |
| 2026-12-06 | Aidan | Claude app (Anthropic), Claude Fable 5.2 | Read the App Demo assignment on Brightspace, `RUBRIC.md` and the repo, and list what was still missing | A gap list. Nothing in the repo changed | Claude ran pytest (18 passed) and loaded all three apps without errors |
| 2026-12-06 | Aidan | Claude app (Anthropic), Claude Fable 5.2 | Review `lev_etf.py`, `lev_etf_app.py` and the tests at commit 15d5c1e by following `.github/agents/critic.agent.md` | The nine findings logged in section 2, first review | Claude recomputed the slide paths, the one-day cost example and a flat-stock year by closed form, compared the drag formula with a simulation, and viewed each tab in a headless browser |
| 2026-12-06 | Aidan | Claude app (Anthropic), Claude Fable 5.2 | Fix the findings: add input validation to `lev_etf.py`, add scenario and assumption labels to `lev_etf_app.py`, write independent checks in `tests/test_lev_etf_checks.py`, fill in `README.md` and update `PLAN.md`. Aidan then asked Claude to make the commit for him from his own GitHub account, through his signed-in browser | Kept all of it. No formula changed: the eight slide tests pass unchanged | Claude ran pytest (41 passed at that point) and viewed the app again in a headless browser with costs on. On Dec. 7 Aidan worked a one-day example by hand during the examiner practice (NAV 100 dollars, 2x, stock -10%: NAV 80 dollars, sell 20 dollars); see section 3 |
| 2026-12-06 | Aidan | Claude app (Anthropic), Claude Fable 5.2, as a separate agent with no view of the earlier work | Run the critic again on the changed files, in a fresh session | The nine findings logged in section 2, second review. Claude then fixed them: cost rows and a fourth tile on tab 1, the drag shown as a log return, a closed-form median (`median_fund_return`) on tab 3, six more tests and a corrected README | Claude checked each finding by hand before acting on it, ran pytest (47 passed), ran the app at all four leverage settings with costs on and off without errors, and viewed tabs 1 and 3 in a headless browser. Aidan's own check is the Dec. 7 examiner practice in section 3 |
| 2026-12-07 | Aidan | Claude app (Anthropic), Claude Fable 5.2 | Run the examiner practice by following `.github/agents/examiner.agent.md`, record its report in section 3, and add what the rubric's evidence list still asked for: backup screenshots of the three tabs and a line in the README on what the repository contains | Kept the report, the three screenshots in `docs/` and the README line | Aidan answered the examiner's five questions himself. Claude opened the live app, captured the screenshots from a local run of commit 9e479de and looked at each one |

## 2. Critic review
Run the critic agent in a **new chat session**, before each milestone and before the demo. Log every
finding, including the ones you decide not to fix, and say why. Check each finding yourself: a
second agent's opinion is not proof.

**First review (2026-12-06).** Claude followed `.github/agents/critic.agent.md` on commit 15d5c1e before changing anything. It had not written any of the code it reviewed, but it ran in the same chat that had already read the repo, so we ran the critic a second time in a fresh session afterwards (below).

| Date | Commit reviewed | Finding | Severity (high/med/low) | What we did | Test added |
|---|---|---|---|---|---|
| 2026-12-06 | 15d5c1e | `lev_etf.py` accepted impossible inputs without complaint: a NAV of -100 returned a new NAV of 0 and a 220 dollar buy, a stock return of -150% gave a negative stock price, and a negative volatility was accepted | med | Added `ValueError` checks to `one_day`, `simulate_path`, `random_returns` and `volatility_drag` | `test_one_day_rejects_impossible_inputs`, `test_simulate_path_rejects_impossible_inputs`, `test_random_returns_and_drag_reject_impossible_inputs` |
| 2026-12-06 | 15d5c1e | Tab 3 ignores the "Include costs" switch (`many_paths` has no costs) and nothing on screen said so | med | Added a caption on tab 3 and a line in the README's limitations. We did not add costs to tab 3: the tab is about the reset effect alone | None (a label) |
| 2026-12-06 | 15d5c1e | Every expected value in the tests came from our own slides, and `volatility_drag`, `random_returns`, the cost amounts and the bank and issuer income had no test | med | Wrote `tests/test_lev_etf_checks.py`: hand calculations, closed forms, a simulation check, identities and limits, each with its source in a comment | 23 tests in `tests/test_lev_etf_checks.py` |
| 2026-12-06 | 15d5c1e | In the app a user could type a negative spread or expense ratio, and a negative random seed crashed tab 2 with a traceback (numpy rejects negative seeds) | low | Set `min_value=0` on those three inputs | None (widget limits) |
| 2026-12-06 | 15d5c1e | Tab 2 labels the difference between the fund and L x the stock "Gap from daily reset", but with costs on that gap also contains the costs | low | The label now reads "Gap from daily reset and costs" when costs are on | None (a label) |
| 2026-12-06 | 15d5c1e | The cost defaults (4.30%, 0.50%, 1.00%) and the simulated paths were not labeled as assumptions and scenarios. Tab 3 uses one fixed seed: at 1,000 paths it shows a median fund return of -35.3%, while the lognormal closed form gives -30.2% and five other seeds gave -27.8% to -31.8% | low | Added captions for the assumptions, the fixed seed and its sampling noise; the metric now says "(simulated)" | `test_simulated_median_matches_lognormal_closed_form`, `test_simulated_volatility_matches_the_input` |
| 2026-12-06 | 15d5c1e | `README.md` was still the unfilled template, and `README_LEV_ETF.md` misspelled Aidan's name | low | Filled in the README and fixed the spelling | None |
| 2026-12-06 | 15d5c1e | Interest and fees accrue over 252 trading days; actual SOFR financing accrues on calendar days | low | Not changed, so the numbers keep matching our slides. Stated on screen and in the README's limitations | None |
| 2026-12-06 | 15d5c1e | When NAV hits the zero floor, the loss beyond zero is not assigned to anyone (in practice the bank bears it) | low | Not changed: outside the scope of the app. Stated in the README's limitations | `test_wipeout_floors_nav_at_zero` checks the floor itself |

Checked in the first review and found correct: the financing sign for inverse funds, the rebalancing trade and its `L x (L - 1)` shortcut, the one-day example with costs (119.975 by hand), a flat-stock year against its closed form for all four leverage settings, and that dollar amounts render as text in the app.

**Second review (2026-12-06).** A separate Claude agent that had seen none of the earlier work followed `.github/agents/critic.agent.md` on the working tree and edited nothing. It reported no error in any formula or expected test value; its findings concern what the screen and the README say. Claude then checked each finding before acting on it. The fixes below were made after this review and have not been through a third one.

| Date | Commit reviewed | Finding | Severity (high/med/low) | What we did | Test added |
|---|---|---|---|---|---|
| 2026-12-06 | 15d5c1e plus the first-review fixes, before commit | With "Include costs" on, tab 1 did not add up: the steps went from a 20.00 swap payment straight to a NAV of 119.97, the T-bill interest, financing and fee were never shown, and the three "who earns what" tiles summed to 19.98, not 20.00 | med | Checked by hand (20 + 0.017063 - 0.038095 - 0.003968 = 119.975). With costs on the table now has a row for each cost and shows four decimals, the first tile says "stock leg", and a fourth tile shows net SOFR funding so the four add to the swap payment | `test_one_day_with_costs_hand_calculation` already pins each amount |
| 2026-12-06 | 15d5c1e plus the first-review fixes, before commit | Tab 3 showed the drag, a log return, with a percent sign, which reads as a loss of more than 100% at high volatility (-225% for 2x at 150%), and its chart axis did not say "log" | med | The tile and the chart now show a log return with no percent sign, and a caption gives the simple-terms meaning. The caption also says the rule of thumb understates the drag at very high volatility; we confirmed -7.28 simulated against -6.75 from the formula for -2x at 150% | `test_volatility_drag_matches_simulation` now includes -2x |
| 2026-12-06 | 15d5c1e plus the first-review fixes, before commit | Tab 3's default median (-35.3% with seed 42 and 1,000 paths) is 5.1 points from the model's closed-form value (-30.2%), and the test used 20,000 paths, so the number on screen was not the number tested | med | Added `median_fund_return` to `lev_etf.py` and a tile that shows the closed-form median beside the simulated one. The caption now says "about 5 percentage points" and explains that zero drift still means a falling median | `test_median_fund_return_hand_calculations`, `test_median_fund_return_matches_simulation` |
| 2026-12-06 | 15d5c1e plus the first-review fixes, before commit | The README said more than the tests do: only four of the eight original tests compare with slide numbers, three tests had no source comment, the sum-of-parts test reuses the code it tests, and the stated tolerances were wrong | med | Reworded the README's Tests section to match, added the missing source comments, and relabeled the sum-of-parts test a consistency check. Not done: the slide deck is not in the repo, which the README now states | None (wording) |
| 2026-12-06 | 15d5c1e plus the first-review fixes, before commit | No independent test for a -2x fund with costs (the -1x test cannot tell |L| from 1), for a non-zero drift, or for the wipeout floor in `many_paths`. Four numbers computed in `lev_etf_app.py` have no test | low | Added the three tests. Not done: the four numbers computed in the app file stay there untested, and the README says so | `test_inverse_two_times_with_costs_hand_calculation`, `test_drift_sets_the_expected_return`, `test_many_paths_floors_a_wipeout` |
| 2026-12-06 | 15d5c1e plus the first-review fixes, before commit | "The flow always trades with the move" is not true with costs on: a 2x fund on a flat day shows SELL 0.05 | low | Confirmed (2 x 99.975 - 200 = -0.05). The app adds a sentence about this when costs are on, and the README lists it as a limitation | None (wording) |
| 2026-12-06 | 15d5c1e plus the first-review fixes, before commit | The bank tile's help text said the bank hedges by holding the stock, which is wrong for inverse funds | low | The text now says "shorting" when leverage is negative | None (wording) |
| 2026-12-06 | 15d5c1e plus the first-review fixes, before commit | A missing (NaN) return passed the input checks and turned silently into a NAV of zero | low | `one_day` and `simulate_path` now raise `ValueError` on values that are not finite | `test_missing_values_are_rejected_not_treated_as_a_wipeout` |
| 2026-12-06 | 15d5c1e plus the first-review fixes, before commit | Display details: negative amounts printed as "$-200.00", the shortcut line rounded NAV to whole dollars, the README said all random paths use a fixed seed, and fees are still reported in full when the NAV floor binds | low | Fixed the first three. Not changed: fees at the floor, which the app's sliders cannot reach; listed in the README's limitations | None |

Checked in the second review and found correct: the one-day example with costs in exact fractions, the financing sign for inverse funds (a flat day gives +0.032143 for -1x and +0.047222 for -2x), a flat-stock year for all four leverage settings, the drag formula by hand and against 4 million simulated daily returns, every closed form used in the tests, the on-screen numbers on tabs 1 and 2 for all four leverage settings with costs on and off, and the README's formulas, defaults and test count.

## 3. Examiner practice
Before the demo, run the examiner agent with `RUBRIC.md` and paste its report here. Practice scores
do not determine grades.

- Date and commit reviewed: 2026-12-07, commit 9c3872e on `main`. The examiner was run in the Claude app (Anthropic, Claude Fable 5.2) by following `.github/agents/examiner.agent.md`.
- Team members (3-5), GitHub usernames, and own-commit links: Shane Gorman, ShaneG1111, [15d5c1e](https://github.com/ShaneG1111/options-practice/commit/15d5c1e); Aidan Shay, Ashay4719, [b0ca152](https://github.com/ShaneG1111/options-practice/commit/b0ca152). The team told the examiner it has two members; the rubric describes teams of 3-5.
- Evidence inspected and evidence it could not see:
  - Inspected: `RUBRIC.md`, `README.md`, `AGENTS.md`, `AI_LOG.md`, `lev_etf.py`, `lev_etf_app.py`, both `tests/test_lev_etf*.py` files and the commit history.
  - Test output: pytest on commit 9c3872e gave 47 passed. That run was made by Claude outside the examiner role; the examiner itself only reads files.
  - Live app: https://shane-aidan-lev-etf.streamlit.app/ opened on 2026-12-07 and showed the leveraged ETF app with the Dec. 6 labels. Only the default view of tab 1 was looked at.
  - Not seen: the slide deck that four tests cite, and the GitHub Actions result for commit 9c3872e.
  - Limits on this practice run: only Aidan answered questions, so Shane's part of the demo was not practiced. The same Claude session drafted the Dec. 6 changes, so its levels for criteria 1-5 are not an independent opinion.

Questions and answers (all answered by Aidan):

1. **What question does the app answer?** First answer: a predictive tool for gains and losses under scenarios. After one prompt: a 2x holder does not get twice the stock's return over a month, because the fund lags when volatility is high and beats 2x in a steady trend, due to rebalancing. Feedback: correct after prompting; say "scenario", not "predictive", and state the daily reset (buy after up days, sell after down days).
2. **Walk through one day: NAV 100 dollars, 2x, stock -10%.** Answered that the fund loses 20 dollars, NAV falls to 80 dollars, and it sells 20 dollars to hold 160 dollars, which is 2x the new NAV. Feedback: every number correct; left out the exposure after the move (180 dollars), who pays whom, and the units (dollars; the 10% applies to the 200 dollars notional).
3. **How do you know the numbers are right?** Described working the number by hand, but used the rebalancing shortcut `L x (L - 1) x r x NAV` as if it were the loss, and did not point to a test. Skipped the follow-up asking for a specific test. Feedback: the loss is `L x r x NAV`; the two agree only at 2x. Be ready to name `test_one_day_with_costs_hand_calculation` (expected NAV 119.975, from a hand calculation in the comment).
4. **Failure case: 2x fund, stock -60% in a day.** Correctly said the loss is more than the fund has and the NAV would be negative by 20 dollars. Then said the fund would cover the 20 dollars and need new money from investors. Feedback: investors cannot lose more than they put in; the app floors NAV at zero, and the loss beyond that falls on the swap bank, which the app does not model.
5. **One other limitation and one team decision.** Named the wipeout loss and the open question of who absorbs it, which is a real limitation listed in the README, though the question had asked for a different one. For the decision, said the move slider stops at 30% because these funds are on large, less volatile, more regulated stocks. Feedback: that reason is not in the repo and is not accurate, since single-stock leveraged ETFs are often on volatile names. Use a decision the repo records, such as costs being off by default so the screen matches the slides.

| Criterion | Level | Maximum | Awarded | Evidence and next step |
|---|---|---|---|---|
| 1. Finance | 4 | 25 | 25 | The method fits the question; units and sign conventions are stated; observed inputs, assumptions and scenarios are separated; limitations are listed. Next step: be able to say why the drag is quoted as a log return. |
| 2. Verification | 3 | 25 | 21.25 | 37 tests on the app's formulas with hand calculations, closed forms, simulation checks and invalid inputs; tolerances and limits of the tests are explained. Gaps: the slide deck is not in the repo, and four numbers computed in `lev_etf_app.py` have no test. Next step: add slides 3, 4 and 6 to `docs/`. |
| 3. Working app | 4 | 10 | 10 | Live app loads and matches the README; inputs and outputs are labeled; impossible inputs raise errors; run instructions are given. Next step: click through all three tabs on the live link before the demo. |
| 4. Data and privacy | 3 | 10 | 8.5 | No market data; assumptions and scenarios are labeled on screen and in the README. Gap: the README does not say what was shared with AI tools. Next step: add one line stating that no course materials or licensed data were put in the repo. |
| 5. Agent supervision | 3 | 10 | 8.5 | AI use is disclosed; two critic reviews are logged with fixes and stated disagreements, and versions are identified. Gaps: two notes in section 1 asking Aidan to add what he checked himself are unfilled, and the findings were checked mostly by the AI. Next step: fill those notes with checks actually done by hand. |
| 6. Group presentation and demo (practice) | 2 | 15 | 9.75 | Explained the broad purpose and got the one-day numbers right, but needed prompting, could not tie a number to a specific test, and made one material error (saying investors would cover a negative NAV). Only one member practiced. Next step: both members rehearse questions 3 to 5 aloud. |

Team subtotal for criteria 1-6: 83.0 out of 95.

Follow-up after the practice (2026-12-07): the two unfilled notes in section 1 were filled in.

| Student | GitHub username | Own-account commit link | Criterion 7 (5 or 0) |
|---|---|---|---|
| Shane Gorman | ShaneG1111 | [15d5c1e](https://github.com/ShaneG1111/options-practice/commit/15d5c1e) | 5 |
| Aidan Shay | Ashay4719 | [b0ca152](https://github.com/ShaneG1111/options-practice/commit/b0ca152) | 5 |

Practice total for each student: 88.0 out of 100. These scores are practice estimates and the instructor determines grades. This review does not prove that the numbers are correct, that privacy rules were met, or that every student understands the whole app.

Use the level conversion in `RUBRIC.md`. Mark evidence the examiner could not see "not assessed",
and report a complete total only when every criterion is assessed.
