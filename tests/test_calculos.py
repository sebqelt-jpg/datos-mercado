import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from datetime import date, timedelta
from fetch import calcular_metricas, pct, categoria_promedio

def serie_lineal(n=400, fin=date(2026, 12, 3)):
    # cierres 1..n en días corridos consecutivos terminando en fin
    return [(fin - timedelta(days=n - 1 - i), float(i + 1)) for i in range(n)]

def test_pct():
    assert abs(pct(110, 100) - 10.0) < 1e-9
    assert pct(None, 100) is None and pct(1, 0) is None

def test_hoy_contra_cierre_anterior():
    s = serie_lineal()
    m = calcular_metricas(s, [(d, c) for d, c in s], s[-1][1])
    assert abs(m["pct_hoy"] - (400 / 399 - 1) * 100) < 1e-9

def test_semana_mes_3m_ytd():
    s = serie_lineal()
    m = calcular_metricas(s, [(d, c) for d, c in s], 400.0)
    assert abs(m["pct_semana"] - (400 / 393 - 1) * 100) < 1e-9
    # un mes antes del 3-dic = 3-nov: 30 días antes -> cierre 370
    assert abs(m["pct_mes"] - (400 / 370 - 1) * 100) < 1e-9
    assert abs(m["pct_3m"] - (400 / 309 - 1) * 100) < 1e-9
    # cierre 31-dic-2025 = 337 días antes de 3-dic-2026 -> valor 400-337=63
    assert abs(m["pct_ytd"] - (400 / 63 - 1) * 100) < 1e-9

def test_bajo_maximo_52s():
    s = serie_lineal()
    hs = [(d, c * 1.0) for d, c in s]
    hs[-100] = (hs[-100][0], 1000.0)
    m = calcular_metricas(s, hs, 400.0)
    assert m["max52"] == 1000.0 and abs(m["pct_bajo_max52"] - (-60.0)) < 1e-9

def test_historial_corto_da_none_no_inventa():
    s = serie_lineal(10)
    m = calcular_metricas(s, [(d, c) for d, c in s], 10.0)
    assert m["pct_mes"] is None and m["pct_3m"] is None and m["pct_hoy"] is not None

def test_una_sola_fila():
    s = serie_lineal(1)
    assert calcular_metricas(s, [], 1.0)["pct_hoy"] is None

def test_promedio_categoria_ignora_none():
    assert categoria_promedio([1, None, 3]) == 2 and categoria_promedio([None]) is None
