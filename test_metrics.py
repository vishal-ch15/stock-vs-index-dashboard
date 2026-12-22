import pandas as pd
import pytest

from metrics import calc_geom, calc_beta, calc_max_dd,calc_mean,calc_alpha

def test_geometric_mean():
    r = pd.Series([0.5,-0.5])
    assert calc_geom(r) == pytest.approx (-0.1340, abs=1e-3)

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