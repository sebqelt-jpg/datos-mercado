#!/usr/bin/env python3
"""Descarga datos de mercado (yfinance) y genera datos.json. Nunca inventa cifras."""
import json, sys, time, os, argparse
from datetime import datetime, timezone, timedelta

MIN_OK_FRACCION = 0.5  # si menos de esta fracción de tickers tiene dato, no se sobrescribe datos.json

# ---------- cálculos puros (probados en tests/) ----------
def _close_on_or_before(serie, fecha):
    """serie: lista [(date, close)] ordenada. Último cierre con fecha <= fecha."""
    res = None
    for d, c in serie:
        if d <= fecha:
            res = c
        else:
            break
    return res

def pct(actual, base):
    if actual is None or base is None or base == 0:
        return None
    return (actual / base - 1.0) * 100.0

def calcular_metricas(serie, highs, precio):
    """serie: [(date, close)] ordenada asc (auto_adjust=False). highs: [(date, high)].
    precio: último precio. Devuelve dict de % (None si no calculable)."""
    if len(serie) < 2:
        return {k: None for k in ("pct_hoy","pct_semana","pct_mes","pct_3m","pct_ytd","pct_bajo_max52","max52")}
    ult = serie[-1][0]
    prev_close = serie[-2][1]
    def hace(dias=0, meses=0):
        y, m = ult.year, ult.month - meses
        while m <= 0:
            m += 12; y -= 1
        # clamp de día
        import calendar
        d = min(ult.day, calendar.monthrange(y, m)[1])
        f = ult.replace(year=y, month=m, day=d)
        return f - timedelta(days=dias)
    def base_en(fecha):
        # exige que exista historia anterior o igual a la fecha
        if serie[0][0] > fecha:
            return None
        return _close_on_or_before(serie, fecha)
    cierre_anio_ant = _close_on_or_before(serie, ult.replace(month=1, day=1) - timedelta(days=1))
    desde = ult - timedelta(days=365)
    hs = [h for d, h in highs if d > desde and h is not None]
    max52 = max(hs) if hs and serie[0][0] <= desde + timedelta(days=7) else (max(hs) if hs else None)
    return {
        "pct_hoy": pct(precio, prev_close),
        "pct_semana": pct(precio, base_en(hace(dias=7))),
        "pct_mes": pct(precio, base_en(hace(meses=1))),
        "pct_3m": pct(precio, base_en(hace(meses=3))),
        "pct_ytd": pct(precio, cierre_anio_ant),
        "pct_bajo_max52": (pct(precio, max52) if max52 else None),
        "max52": max52,
    }

def categoria_promedio(valores):
    v = [x for x in valores if x is not None]
    return sum(v) / len(v) if v else None

# ---------- descarga ----------
def con_reintentos(fn, intentos=4, base=3.0):
    ultimo = None
    for i in range(intentos):
        try:
            return fn()
        except Exception as e:  # noqa
            ultimo = e
            espera = base * (2 ** i)
            print(f"  reintento {i+1}/{intentos} en {espera:.0f}s: {str(e)[:120]}", file=sys.stderr)
            time.sleep(espera)
    raise ultimo

def descargar_ticker(yf, sym):
    t = yf.Ticker(sym)
    def d():
        h = t.history(period="2y", interval="1d", auto_adjust=False)
        if h is None or h.empty:
            raise RuntimeError("Yahoo no devolvió historial diario")
        return h
    hd = con_reintentos(d)
    hd = hd.dropna(subset=["Close"])
    def i():
        return t.history(period="5d", interval="5m", auto_adjust=False)
    try:
        hi = con_reintentos(i, intentos=2)
    except Exception:
        hi = None
    moneda = None
    try:
        moneda = (t.history_metadata or {}).get("currency")
    except Exception:
        pass
    return hd, hi, moneda

def construir(yf, categorias, solo=None):
    tickers, diario, intradia = {}, {}, {}
    for cat in categorias:
        for sym, nombre in cat["tickers"].items():
            if solo and sym not in solo:
                continue
            print(f"- {sym}", file=sys.stderr)
            base = {"nombre": nombre, "categoria": cat["id"], "estado": "sin dato", "motivo": None}
            try:
                hd, hi, moneda = descargar_ticker(yf, sym)
                serie = [(i.date(), float(r["Close"])) for i, r in hd.iterrows()]
                highs = [(i.date(), (None if r["High"] != r["High"] else float(r["High"]))) for i, r in hd.iterrows()]
                precio, hora = serie[-1][1], hd.index[-1]
                if hi is not None and not hi.empty:
                    hi = hi.dropna(subset=["Close"])
                    if not hi.empty and hi.index[-1] >= hd.index[-1]:
                        precio, hora = float(hi["Close"].iloc[-1]), hi.index[-1]
                    intradia[sym] = [[int(i.timestamp()), round(float(c), 4)] for i, c in zip(hi.index, hi["Close"])]
                m = calcular_metricas(serie, highs, precio)
                base.update(m)
                base.update(estado="ok", moneda=moneda, precio=precio,
                            hora_dato=hora.tz_convert("UTC").isoformat() if hora.tzinfo else hora.isoformat(),
                            fecha_dato=str(serie[-1][0]))
                diario[sym] = [[str(d), round(c, 4)] for d, c in serie]
                faltan = [k for k in ("pct_semana","pct_mes","pct_3m","pct_ytd") if m[k] is None]
                if faltan:
                    base["motivo"] = "historial insuficiente para: " + ", ".join(faltan)
            except Exception as e:
                base["motivo"] = ("Yahoo Finance no publica datos de este símbolo (sin historial tras reintentos)"
                                  if isinstance(e, RuntimeError) else
                                  f"Error al consultar Yahoo ({type(e).__name__}: {str(e)[:150]})")
            tickers[sym] = base
            time.sleep(0.4)
    return tickers, diario, intradia

def dividendos(yf, sym="BNY"):
    try:
        s = con_reintentos(lambda: yf.Ticker(sym).dividends, intentos=3)
        return [{"fecha": str(i.date()), "monto": float(v)} for i, v in s.tail(8).items()]
    except Exception as e:
        return {"estado": "sin dato", "motivo": str(e)[:150]}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default="datos.json")
    ap.add_argument("--solo", nargs="*")
    ap.add_argument("--extra", help="JSON local con tickers extra (portafolio); NO se publica", default=None)
    a = ap.parse_args()
    import yfinance as yf
    cfg = json.load(open("tickers.json", encoding="utf-8"))
    cats = cfg["categorias"]
    if a.extra and os.path.exists(a.extra):
        ex = json.load(open(a.extra, encoding="utf-8"))
        conocidos = {s for c in cats for s in c["tickers"]}
        faltan = {p["ticker"]: p["ticker"] for p in ex.get("posiciones", []) if p["ticker"] not in conocidos}
        if faltan:
            cats = cats + [{"id": "portafolio", "nombre": "Otros de mi portafolio", "tickers": faltan}]
    tickers, diario, intradia = construir(yf, cats, a.solo)
    ok = sum(1 for t in tickers.values() if t["estado"] == "ok")
    print(f"OK {ok}/{len(tickers)}", file=sys.stderr)
    if not tickers or ok / len(tickers) < MIN_OK_FRACCION:
        print("Fallaron casi todos los tickers: NO se sobrescribe", a.salida, file=sys.stderr)
        sys.exit(2)
    out = {
        "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "categorias": [{"id": c["id"], "nombre": c["nombre"], "tickers": list(c["tickers"])} for c in cats],
        "tickers": tickers, "diario": diario, "intradia": intradia,
        "dividendos_bny": dividendos(yf),
    }
    tmp = a.salida + ".tmp"
    json.dump(out, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, a.salida)

if __name__ == "__main__":
    main()
