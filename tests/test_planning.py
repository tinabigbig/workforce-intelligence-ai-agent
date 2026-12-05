import pytest
from workforce.planning import monthly_history, predict, backtest, cost_scenario
from workforce.data import build_database, rows
from workforce.engine import QueryRejected

def test_scoped_history(tmp_path):
    db=build_database(tmp_path/"demo.duckdb")
    history=monthly_history(db,"americas")
    expected=sum(r[5]*r[6] for r in rows() if r[2]=="Americas")
    assert sum(r["spend"] for r in history)==pytest.approx(expected)
    assert len(history)==12
    with pytest.raises(QueryRejected):
        monthly_history(db,"admin")

@pytest.mark.parametrize("method",["naive","mean3","trend"])
def test_constant_forecast(method):
    assert predict([20,20,20],method)==pytest.approx(20)

def test_backtest_is_temporal():
    result=backtest(list(range(1,13)))
    assert result["naive"]["predictions"]==[6,7,8,9,10,11]
    assert result["trend"]["mae"]==pytest.approx(0)
    assert result["naive"]["mae"]==1

def test_zero_wape():
    assert backtest([0]*12)["naive"]["wape"] is None

def test_scenario_no_double_counting():
    result=cost_scenario(1000,.1,.1,20)
    assert result["scenario_cost"]==pytest.approx(830)
    assert result["net_savings"]==pytest.approx(170)

@pytest.mark.parametrize("args",[(-1,0,0),(100,.31,0),(100,0,-.1),(100,0,0,-1),(float("nan"),0,0)])
def test_bad_scenario(args):
    with pytest.raises(ValueError):
        cost_scenario(*args)
