#!/usr/bin/env python3
"""Calcula el portafolio con Decimal (no float). Lee portafolio.json (PRIVADO, gitignored)
y datos.json (precios públicos). Escribe portafolio_privado.json (gitignored)."""
import json, sys
from decimal import Decimal, getcontext, ROUND_HALF_UP
getcontext().prec = 28
D = lambda x: Decimal(str(x))
c2 = lambda x: x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def calcular(pf, precios, usdclp):
    """pf: {posiciones:[{ticker,cantidad,costo_usd}], efectivo_usd, money_market_clp}
    precios: {ticker: precio USD (str/float)}. usdclp: precio USD/CLP."""
    usdclp = D(usdclp)
    filas, faltan, inv = [], [], Decimal(0)
    for p in pf["posiciones"]:
        pr = precios.get(p["ticker"])
        if pr is None:
            faltan.append(p["ticker"]); continue
        q, costo, pr = D(p["cantidad"]), D(p["costo_usd"]), D(pr)
        v = q * pr
        g = v - costo
        filas.append({"ticker": p["ticker"], "cantidad": str(q), "precio": str(pr), "costo_usd": str(c2(costo)),
                      "valor_usd": v, "ganancia_usd": g,
                      "ganancia_pct": (g / costo * 100) if costo else None})
        inv += v
    efectivo = D(pf.get("efectivo_usd", 0))
    mm_usd = D(pf.get("money_market_clp", 0)) / usdclp
    total = inv + efectivo + mm_usd
    for f in filas:
        f["peso_pct"] = str(c2(f["valor_usd"] / total * 100)) if total else None
        for k in ("valor_usd", "ganancia_usd"): f[k] = str(c2(f[k]))
        f["ganancia_pct"] = str(c2(f["ganancia_pct"])) if f["ganancia_pct"] is not None else None
    return {"posiciones": filas, "sin_precio": faltan,
            "resumen": {"invertido_usd": str(c2(inv)), "efectivo_usd": str(c2(efectivo)),
                        "money_market_usd": str(c2(mm_usd)), "total_usd": str(c2(total)),
                        "total_clp": str(c2(total * usdclp)), "usdclp": str(usdclp)}}

if __name__ == "__main__":
    pf = json.load(open("portafolio.json", encoding="utf-8"))
    d = json.load(open("datos.json", encoding="utf-8"))
    precios = {s: t["precio"] for s, t in d["tickers"].items() if t.get("estado") == "ok"}
    r = calcular(pf, precios, precios["CLP=X"])
    json.dump(r, open("portafolio_privado.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(r["resumen"], indent=1))
