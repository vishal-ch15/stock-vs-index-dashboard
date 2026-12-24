import pandas as pd
import pytest
from metrics import (
    calc_geom, calc_beta, calc_max_dd, calc_mean, calc_alpha,
    compare_all_stks_met,
)


# ---------- single-stock function tests (your first 6) ----------

def test_geometric_mean():
    r = pd.Series([0.5, -0.5])
    assert calc_geom(r) == pytest.approx(-0.1340, abs=1e-3)


def test_beta_is_two():
    index_r = pd.Series([0.01, 0.02, -0.01, 0.03])
    stock_r = pd.Series([0.02, 0.04, -0.02, 0.06])
    assert calc_beta(stock_r, index_r) == pytest.approx(2.0)


def test_max_drawdown():
    r = pd.Series([0.10, 0.10, -0.20, -0.20, 0.30])
    assert calc_max_dd(r) == pytest.approx(-0.36)


def test_mean():
    r = pd.Series([0.1, 0.2, 0.3])
    assert calc_mean(r) == pytest.approx(0.2)


def test_index_beta_against_itself_is_one():
    r = pd.Series([0.01, -0.02, 0.03, 0.005, -0.01])
    assert calc_beta(r, r) == pytest.approx(1.0)


def test_index_alpha_against_itself_is_zero():
    r = pd.Series([0.01, -0.02, 0.03, 0.005, -0.01])
    assert calc_alpha(r, r, rf=0.07) == pytest.approx(0.0, abs=1e-9)


# ---------- multi-stock table tests (the 4 new ones) ----------

def make_returns():
    """Made-up returns with known answers. Not a test itself."""
    index_r = pd.Series([0.01, 0.02, -0.01, 0.03, 0.005, -0.02])
    return pd.DataFrame({
        'Double': index_r * 2,    # moves exactly twice as much as the index
        'Same': index_r,          # identical to the index
        'Index': index_r,
    })


def test_table_columns_and_rows():
    table = compare_all_stks_met(make_returns(), ['Double', 'Same'], 0.07, 252)
    assert table.columns.tolist() == ['Double', 'Same', 'Index']
    assert 'Beta' in table.index
    assert 'Alpha' in table.index
    assert 'Sharpe' in table.index


def test_table_beta_of_double_is_two():
    table = compare_all_stks_met(make_returns(), ['Double', 'Same'], 0.07, 252)
    assert table.loc['Beta', 'Double'] == pytest.approx(2.0)


def test_table_index_beta_is_one_and_alpha_is_zero():
    table = compare_all_stks_met(make_returns(), ['Double', 'Same'], 0.07, 252)
    assert table.loc['Beta', 'Index'] == pytest.approx(1.0)
    assert table.loc['Alpha', 'Index'] == pytest.approx(0.0, abs=1e-9)


def test_table_max_drawdown():
    r = pd.Series([0.10, 0.10, -0.20, -0.20, 0.30])
    returns = pd.DataFrame({'A': r, 'Index': r})
    table = compare_all_stks_met(returns, ['A'], 0.07, 252)
    assert table.loc['Max drawdown', 'A'] == pytest.approx(-0.36)