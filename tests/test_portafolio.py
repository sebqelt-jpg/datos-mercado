import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from portafolio import calcular

def test_decimal_exacto():
    pf = {"posiciones": [{"ticker": "A", "cantidad": "0.1", "costo_usd": "10"},
                         {"ticker": "B", "cantidad": "3", "costo_usd": "300"}],
          "efectivo_usd": "50", "money_market_clp": "1000000"}
    r = calcular(pf, {"A": "200", "B": "110"}, "1000")
    a = r["posiciones"][0]
    assert a["valor_usd"] == "20.00" and a["ganancia_usd"] == "10.00" and a["ganancia_pct"] == "100.00"
    assert r["resumen"]["money_market_usd"] == "1000.00"
    assert r["resumen"]["total_usd"] == "1400.00" and r["resumen"]["total_clp"] == "1400000.00"
    assert a["peso_pct"] == "1.43"

def test_sin_precio_no_inventa():
    r = calcular({"posiciones": [{"ticker": "Z", "cantidad": "1", "costo_usd": "1"}]}, {}, "900")
    assert r["sin_precio"] == ["Z"] and r["posiciones"] == []
