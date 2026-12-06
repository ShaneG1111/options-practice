"""Independent checks on lev_etf.py.

Every expected value below comes from somewhere other than the code under test:
a hand calculation written out in the comment, a closed form, an identity, or a
second method. test_lev_etf.py checks the same module against our slides.
"""

import numpy as np
import pytest

from lev_etf import (
    choppy_returns, many_paths, median_fund_return, one_day, random_returns,
    simulate_path, trending_returns, volatility_drag,
)

APP_LEVERAGES = [2, 1.5, -1, -2]


# ---- Closed forms for the two slide paths ------------------------------------

def test_choppy_path_closed_form():
    # Source: closed form. Ten (+5%, -5%) pairs: stock = (1.05 x 0.95)^10 = 0.9975^10,
    # 2x fund = (1.10 x 0.90)^10 = 0.99^10. By calculator: -2.4721% and -9.5618%.
    path = simulate_path(choppy_returns(20, 0.05), 2)
    assert path["stock_price"].iloc[-1] / 100 - 1 == pytest.approx(0.9975**10 - 1, abs=1e-12)
    assert path["nav"].iloc[-1] / 100 - 1 == pytest.approx(0.99**10 - 1, abs=1e-12)
    assert 0.99**10 - 1 == pytest.approx(-0.095618, abs=1e-6)


def test_trending_path_closed_form():
    # Source: closed form. Twenty +1% days: stock = 1.01^20, 2x fund = 1.02^20.
    # By calculator: +22.0190% and +48.5947%.
    path = simulate_path(trending_returns(20, 0.01), 2)
    assert path["stock_price"].iloc[-1] / 100 - 1 == pytest.approx(1.01**20 - 1, abs=1e-12)
    assert path["nav"].iloc[-1] / 100 - 1 == pytest.approx(1.02**20 - 1, abs=1e-12)
    assert 1.02**20 - 1 == pytest.approx(0.485947, abs=1e-6)


# ---- One day with costs -------------------------------------------------------

def test_one_day_with_costs_hand_calculation():
    # Source: hand calculation. NAV $100, 2x, stock +10%, SOFR 4.30%, spread 0.50%,
    # expense ratio 1.00%, one day = 1/252 year.
    #   swap payment          200 x 0.10                  = +20.000000
    #   T-bill interest       100 x 0.043 / 252           =  +0.017063
    #   financing to bank     200 x (0.043 + 0.005) / 252 =  -0.038095
    #   expense ratio         100 x 0.01 / 252            =  -0.003968
    #   new NAV               100 + 20 - 6.3 / 252        = 119.975000
    #   bank spread income    200 x 0.005 / 252           =   0.003968
    #   rebalance trade       2 x 119.975 - 220           = +19.950000
    d = one_day(100, 2, 0.10, rf=0.043, spread=0.005, expense_ratio=0.01)
    assert d["new_nav"] == pytest.approx(119.975, abs=1e-9)
    assert d["collateral_interest"] == pytest.approx(0.017063, abs=1e-6)
    assert d["financing_paid"] == pytest.approx(0.038095, abs=1e-6)
    assert d["issuer_fee"] == pytest.approx(0.003968, abs=1e-6)
    assert d["bank_spread_income"] == pytest.approx(0.003968, abs=1e-6)
    assert d["rebalance_trade"] == pytest.approx(19.95, abs=1e-9)


def test_inverse_fund_receives_interest_on_the_short():
    # Source: hand calculation. NAV $100, -1x, flat stock, SOFR 4.30%, spread 0.50%, no fee.
    # T-bills earn 100 x 0.043 / 252; the short earns another 100 x 0.043 / 252 and
    # pays the 0.50% spread. Net = 100 x (0.043 + 0.043 - 0.005) / 252 = +0.032143.
    d = one_day(100, -1, 0.0, rf=0.043, spread=0.005)
    assert d["new_nav"] - 100 == pytest.approx(0.032143, abs=1e-6)


def test_inverse_two_times_with_costs_hand_calculation():
    # Source: hand calculation. NAV $100, -2x, stock +10%, SOFR 4.30%, spread 0.50%,
    # expense ratio 1.00%. The -1x case above cannot tell |L| from 1, so this one uses -2x.
    #   swap payment          -200 x 0.10                 = -20.000000
    #   T-bill interest       100 x 0.043 / 252           =  +0.017063
    #   SOFR on the short     200 x 0.043 / 252           =  +0.034127
    #   spread to bank        200 x 0.005 / 252           =  -0.003968
    #   expense ratio         100 x 0.01 / 252            =  -0.003968
    #   new NAV               80 + 10.9 / 252             =  80.043254
    #   rebalance trade       -2 x 80.043254 - (-220)     = +59.913492
    d = one_day(100, -2, 0.10, rf=0.043, spread=0.005, expense_ratio=0.01)
    assert d["new_nav"] == pytest.approx(80.043254, abs=1e-6)
    assert d["bank_spread_income"] == pytest.approx(0.003968, abs=1e-6)
    assert d["rebalance_trade"] == pytest.approx(59.913492, abs=1e-6)


def test_nav_change_equals_the_sum_of_its_parts():
    # Source: consistency check, not an independent one. It adds up the function's own
    # outputs, so it catches a part left out of the total but not a part that is wrong.
    # Change in NAV = swap payment + T-bill interest - financing - fee.
    for lev in APP_LEVERAGES:
        d = one_day(250, lev, -0.04, rf=0.043, spread=0.005, expense_ratio=0.01)
        parts = d["swap_pnl"] + d["collateral_interest"] - d["financing_paid"] - d["issuer_fee"]
        assert d["new_nav"] - d["start_nav"] == pytest.approx(parts, abs=1e-9)


def test_flat_stock_year_matches_carry_closed_form():
    # Source: another method (closed form against the day-by-day loop). With a flat
    # stock the fund earns (1 - L) x SOFR and pays |L| x spread plus the fee, so
    # NAV = 100 x (1 + ((1 - L) x rf - |L| x spread - fee) / 252)^252.
    # By calculator: 2x ends at 93.8936 and -1x at 107.3570.
    rf, spread, fee = 0.043, 0.005, 0.01
    for lev, by_calculator in [(2, 93.8936), (-1, 107.3570)]:
        closed_form = 100 * (1 + ((1 - lev) * rf - abs(lev) * spread - fee) / 252) ** 252
        nav = simulate_path(np.zeros(252), lev, 100.0, rf, spread, fee)["nav"].iloc[-1]
        assert nav == pytest.approx(closed_form, abs=1e-9)
        assert nav == pytest.approx(by_calculator, abs=1e-4)


# ---- Identities and limits ----------------------------------------------------

def test_long_and_short_swap_payments_cancel():
    # Source: identity (long plus short = 0). The bank's +2x and -2x swaps on the
    # same notional pay opposite amounts on the same day.
    for r in [-0.12, 0.0, 0.07]:
        assert one_day(100, 2, r)["swap_pnl"] + one_day(100, -2, r)["swap_pnl"] == pytest.approx(0, abs=1e-12)


def test_one_times_fund_is_the_stock():
    # Source: limiting case. With L = 1 and no costs the fund is the stock: same
    # return every day and nothing to rebalance.
    rets = random_returns(60, 0.5, seed=3)
    path = simulate_path(rets, 1)
    assert np.allclose(path["nav"], path["stock_price"], atol=1e-9)
    assert np.allclose(path["rebalance_trade"], 0, atol=1e-9)


def test_zero_move_means_no_change_and_no_trade():
    # Source: limiting case. No stock move and no costs: NAV and exposure stay put.
    for lev in APP_LEVERAGES:
        d = one_day(100, lev, 0.0)
        assert d["new_nav"] == pytest.approx(100)
        assert d["rebalance_trade"] == pytest.approx(0, abs=1e-12)


def test_rebalance_trade_follows_the_stock():
    # Source: direction check. L x (L - 1) is positive for 2, 1.5, -1 and -2
    # (2, 0.75, 2 and 6), so every one of these funds buys after an up day and
    # sells after a down day.
    for lev in APP_LEVERAGES:
        assert one_day(100, lev, 0.03)["rebalance_trade"] > 0
        assert one_day(100, lev, -0.03)["rebalance_trade"] < 0


def test_wipeout_floors_nav_at_zero():
    # Source: hand calculation. 2x fund, NAV $100, stock -60%: 100 + 200 x (-0.60) = -20,
    # which floors at 0. With no NAV there is no swap left, so the fund sells all $80.
    d = one_day(100, 2, -0.60)
    assert d["new_nav"] == 0
    assert d["target_exposure"] == 0
    assert d["rebalance_trade"] == pytest.approx(-80)


def test_many_paths_floors_a_wipeout():
    # Source: hand calculation. -2x fund, stock +60% then +10%: day one is 1 - 2 x 0.60 = -0.20,
    # which floors at 0, so the fund's total return is -100% whatever happens next.
    # The stock's total return is 1.6 x 1.1 - 1 = +76%.
    stock, fund = many_paths(np.array([[0.60, 0.10]]), -2)
    assert stock[0] == pytest.approx(0.76, abs=1e-12)
    assert fund[0] == -1


# ---- Volatility drag ----------------------------------------------------------

def test_volatility_drag_hand_calculations():
    # Source: hand calculation of -L(L-1)/2 x vol^2 x years.
    #   2x, 60% vol, half a year:  -(2 x 1 / 2) x 0.36 x 0.5 = -0.18 (the app's default view)
    #   -2x, 30% vol, one year:    -(-2 x -3 / 2) x 0.09 x 1 = -0.27
    #   1x: no drag at any volatility.
    assert volatility_drag(2, 0.60, 0.5) == pytest.approx(-0.18, abs=1e-12)
    assert volatility_drag(-2, 0.30, 1.0) == pytest.approx(-0.27, abs=1e-12)
    assert volatility_drag(1, 0.90, 3.0) == 0


def test_volatility_drag_matches_simulation():
    # Source: another method. Simulate 4,000 one-year paths, rebalance daily, and
    # measure the average of ln(fund growth) - L x ln(stock growth) directly.
    # Tolerance 0.01 log points: the formula assumes continuous rebalancing, so
    # daily rebalancing differs slightly (about 0.002 at 60% volatility).
    for lev, vol in [(2, 0.30), (2, 0.60), (-1, 0.30), (-2, 0.30), (1.5, 0.60)]:
        rets = random_returns(252, vol, 0.0, seed=11, n_paths=4000)
        stock, fund = many_paths(rets, lev)
        measured = np.mean(np.log1p(fund) - lev * np.log1p(stock))
        assert measured == pytest.approx(volatility_drag(lev, vol, 1.0), abs=0.01)


# ---- The random-path model ----------------------------------------------------

def test_simulated_volatility_matches_the_input():
    # Source: the simulated data itself. Annualized standard deviation of daily log
    # returns should give back the 60% we asked for. Tolerance 0.01 for sampling noise.
    rets = random_returns(252, 0.60, 0.0, seed=3, n_paths=4000)
    assert np.log1p(rets).std() * np.sqrt(252) == pytest.approx(0.60, abs=0.01)


def test_simulated_median_matches_lognormal_closed_form():
    # Source: another method (closed form against simulation). Zero drift, 60% vol,
    # half a year: the stock's median growth is exp(-vol^2 x T / 2) = exp(-0.09), and
    # the 2x fund's is exp(2 x (-0.09) - 0.18) = exp(-0.36), a median return of -30.2%.
    # Tolerance 0.02 with 20,000 paths; the app's 1,000 paths are noisier than this.
    rets = random_returns(126, 0.60, 0.0, seed=42, n_paths=20000)
    stock, fund = many_paths(rets, 2)
    assert np.median(stock) == pytest.approx(np.exp(-0.09) - 1, abs=0.02)
    assert np.median(fund) == pytest.approx(np.exp(-0.36) - 1, abs=0.02)
    assert np.exp(-0.36) - 1 == pytest.approx(-0.302, abs=5e-4)


def test_median_fund_return_hand_calculations():
    # Source: hand calculation of exp(L x drift x T - L^2 x vol^2 x T / 2) - 1 at zero
    # drift, 60% vol, half a year (vol^2 x T / 2 = 0.09):
    #   2x:    exp(-4 x 0.09)    = exp(-0.36)   -> -30.23%
    #   1.5x:  exp(-2.25 x 0.09) = exp(-0.2025) -> -18.33%
    #   -1x:   exp(-1 x 0.09)    = exp(-0.09)   ->  -8.61%
    assert median_fund_return(2, 0.60, 0.5) == pytest.approx(-0.3023, abs=1e-4)
    assert median_fund_return(1.5, 0.60, 0.5) == pytest.approx(-0.1833, abs=1e-4)
    assert median_fund_return(-1, 0.60, 0.5) == pytest.approx(-0.0861, abs=1e-4)


def test_median_fund_return_matches_simulation():
    # Source: another method. The median of 20,000 simulated, daily-rebalanced paths
    # against the closed form. Tolerance 0.02 for sampling noise and daily rebalancing.
    for lev in [2, -1]:
        rets = random_returns(126, 0.60, 0.0, seed=42, n_paths=20000)
        _, fund = many_paths(rets, lev)
        assert np.median(fund) == pytest.approx(median_fund_return(lev, 0.60, 0.5), abs=0.02)


def test_drift_sets_the_expected_return():
    # Source: closed form against simulation. With 10% drift the stock's expected growth
    # over one year is exp(0.10), a mean return of +10.52%. Tolerance 0.01 for sampling
    # noise over 50,000 paths at 30% volatility.
    rets = random_returns(252, 0.30, 0.10, seed=9, n_paths=50000)
    assert (np.prod(1 + rets, axis=1) - 1).mean() == pytest.approx(np.exp(0.10) - 1, abs=0.01)


def test_same_seed_gives_same_path():
    # Source: reproducibility check. A fixed seed must redraw the identical path.
    assert np.array_equal(random_returns(30, 0.5, seed=7), random_returns(30, 0.5, seed=7))


def test_zero_volatility_zero_drift_is_a_flat_stock():
    # Source: limiting case. No volatility and no drift: every daily return is zero.
    assert np.allclose(random_returns(20, 0.0, 0.0, seed=1), 0)


# ---- Invalid inputs -----------------------------------------------------------

@pytest.mark.parametrize("kwargs", [
    {"nav": -100, "leverage": 2, "stock_return": 0.10},
    {"nav": 100, "leverage": 2, "stock_return": -1.5},
    {"nav": 100, "leverage": 2, "stock_return": 0.10, "spread": -0.01},
    {"nav": 100, "leverage": 2, "stock_return": 0.10, "expense_ratio": -0.01},
])
def test_one_day_rejects_impossible_inputs(kwargs):
    # Source: definition. NAV cannot be negative, a stock cannot lose more than 100%,
    # and a spread or fee cannot be negative.
    with pytest.raises(ValueError):
        one_day(**kwargs)


def test_simulate_path_rejects_impossible_inputs():
    # Source: definition. A return below -100% or a fund starting with no money is not a scenario.
    with pytest.raises(ValueError):
        simulate_path([0.05, -1.2], 2)
    with pytest.raises(ValueError):
        simulate_path([0.05], 2, start_nav=0)


def test_missing_values_are_rejected_not_treated_as_a_wipeout():
    # Source: definition. A missing (NaN) return must stop the calculation; before this
    # check a NaN in the path silently turned into a NAV of zero.
    with pytest.raises(ValueError):
        simulate_path([0.01, float("nan"), 0.02], 2)
    with pytest.raises(ValueError):
        one_day(float("nan"), 2, 0.10)


def test_random_returns_and_drag_reject_impossible_inputs():
    # Source: definition. Volatility and time cannot be negative, and a path needs at least one day.
    with pytest.raises(ValueError):
        random_returns(10, -0.5, seed=1)
    with pytest.raises(ValueError):
        random_returns(0, 0.5, seed=1)
    with pytest.raises(ValueError):
        volatility_drag(2, -0.3, 1.0)
    with pytest.raises(ValueError):
        volatility_drag(2, 0.3, -1.0)
    with pytest.raises(ValueError):
        median_fund_return(2, -0.3, 1.0)
