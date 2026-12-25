#!/usr/bin/env python3
"""La referencia del nivel del mar de cada puerto, para que las apps digan cuánta agua de más o de menos
viene (issue scgm11/surf-dawn#84): nivel/<puerto>.json.

Las apps ya piden a Open-Meteo el nivel del mar del pico (sea_level_height_msl) y, donde hay un puerto con
tabla, dibujan la tabla. La tabla es la marea astronómica; lo que le suman el viento y la presión (en
Uruguay, más que la marea misma) sale del nivel de Open-Meteo: su promedio de 25 h, que saca la marea,
menos lo normal ahí. Lo normal es esta referencia: la media del nivel de Open-Meteo en el puerto en los
últimos 92 días. Las apps no pueden pedir 92 días cada vez (el reloj no tiene dónde), así que se publica.

En los puertos de tide/regions.json, menos los de SIN. Un puerto sin su archivo queda con la tabla sola; el
archivo de un puerto que ya no está se borra.

La media cambia centímetros por mes: una corrida que falla deja la de antes, que sigue sirviendo. A Open-Meteo
se le pide de a BATCH puertos, con una pausa entre pedidos (un pedido de 92 días pesa unas 7 llamadas por
puerto, y el tope es 600 por minuto).

Las rayas (--rayas): desde cuánta agua de más o de menos las apps dicen «mucha agua» o «poca agua» en cada
puerto. El agua de más de cada día se calcula como la calculan las apps (el promedio de 25 h del nivel menos la
media de las horas de los DAYS días anteriores, al centímetro), como la media de las horas LINES_HOURS del
puerto, en toda la serie del nivel de Open-Meteo (la tiene desde LINES_START); `hi` es el percentil 90 de esos
días y `lo` el 10, en metros. Las apps no avisan más cerca de la tabla que su piso (0,20 m), y sin rayas usan
el piso. La serie de un puerto pesa unas 100 llamadas: cada corrida hace hasta --budget (Action nivel.yml, cada
noche) y deja el resto para la siguiente, primero los puertos sin rayas y, entre ellos, los de las regiones que
van primero en los índices (spots/idx); las de un puerto se rehacen cuando tienen más de LINES_KEEP días.

    python3 tools/nivel.py            baja el nivel de cada puerto y reescribe nivel/<puerto>.json si cambió
    python3 tools/nivel.py --rayas [--budget N] [PUERTO ...]
                                      las rayas de los puertos que no las tienen o que ya tienen un año
                                      (con PUERTO, las de esos, tengan las que tengan)
"""
import argparse
import bisect
import datetime as dt
import json
import os
import statistics as st
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
from armada import MARINE  # noqa: E402
from era5_normals import Stop, get, priority  # noqa: E402
from tools.lib.openmeteo import call_weight  # noqa: E402

OUT = os.path.join(ROOT, "nivel")
# puertos sin referencia: Open-Meteo no sigue a su mareógrafo, o un pico suyo se aparta de la media del puerto
SIN = ("ticon-55de77", "ticon-d44c01", "ticon-041ef0", "jma-zf", "ticon-de0584", "noaa-1617433")
# puertos cuya celda de Open-Meteo es tierra: el punto de mar más cercano
SEA = {"ticon-701a8e": (57.95, -5.40)}
BATCH = 50                                  # puertos por pedido a Open-Meteo
DAYS = 92                                   # lo más que da Open-Meteo para atrás, y lo medido en marea_meteo.py
MIN_HOURS = 24 * 60                         # con menos horas que estas no se publica
PER_MINUTE = 450                            # llamadas de Open-Meteo por minuto, con margen
AGENT = {"User-Agent": "surf-dawn-data (nivel del mar)"}
# el orden de las claves de nivel/<puerto>.json
FIELDS = ("port", "lat", "lon", "ref", "days", "at", "hi", "lo", "hl_at", "hl_days")

LINES_START = dt.date(2023, 1, 1)           # el nivel de Open-Meteo empieza acá (antes viene vacío)
LINES_YEARS = 5                             # y de la serie, como mucho, los últimos años
LINES_KEEP = 365                            # días: las rayas de un puerto se rehacen pasado un año
LINES_AGAIN = 30                            # días: a un puerto que quedó sin rayas se le vuelve a pedir la serie
LINES_LEAST = 365                           # días con agua de más: con menos serían las de una estación
LINES_HOURS = (5, 19)                       # las horas del puerto que hacen el día (las de la página de las apps)
LINES_DAY_LEAST = 12                        # horas: un día con menos no cuenta
LINES_HI, LINES_LO = 0.9, 0.1               # los percentiles de hi y de lo
LINES_BUDGET = 8000                         # llamadas por corrida: el tope es 10 000 por día
PER_HOUR = 4500                             # llamadas por hora, con margen (el tope es 5000)


def points():
    """{puerto: (lat, lon)} de tide/ports.json (los meses de las tablas de afuera de Uruguay no lo dicen), o de SEA."""
    with open(os.path.join(ROOT, "tide", "ports.json"), encoding="utf-8") as f:
        out = {p["key"]: (p["lat"], p["lon"]) for p in json.load(f)}
    out.update(SEA)
    return out


def regions():
    """{región: [[puerto, lat, lon, km, desfasaje UTC de su tabla en s], ...]} de tide/regions.json."""
    with open(os.path.join(ROOT, "tide", "regions.json"), encoding="utf-8") as f:
        return json.load(f)


def ports():
    """Los puertos de las regiones (tide/regions.json), menos SIN."""
    used = {p[0] for ps in regions().values() for p in ps}
    return sorted(used - set(SIN))


def ask(url):
    """El JSON de url, con tres reintentos (Open-Meteo contesta 429 si se pasa del minuto o la hora)."""
    err = None
    for wait in (0, 60, 120, 240):
        time.sleep(wait)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=120) as r:
                return json.load(r)
        except Exception as e:                       # noqa: BLE001
            err = e
    raise err


def fetch(keys):
    """{puerto: [nivel en m de cada hora de los últimos DAYS días hasta ahora]}, BATCH puertos por pedido; los de
    un pedido que falla no están (queda su referencia de antes)."""
    now = dt.datetime.now(dt.timezone.utc).timestamp()
    where = points()
    pause = 60 * BATCH * (DAYS + 1) / 14 / PER_MINUTE
    out = {}
    for i in range(0, len(keys), BATCH):
        if i:
            time.sleep(pause)
        part = keys[i:i + BATCH]
        pts = [where[p] for p in part]
        q = urllib.parse.urlencode({
            "latitude": ",".join("%.4f" % la for la, _ in pts), "longitude": ",".join("%.4f" % lo for _, lo in pts),
            "hourly": "sea_level_height_msl", "past_days": DAYS, "forecast_days": 1,
            "timezone": "GMT", "timeformat": "unixtime"}, safe=",")
        try:
            res = ask(MARINE + "?" + q)
        except Exception as e:                       # noqa: BLE001
            print("%s a %s: Open-Meteo no contestó (%s): quedan las de antes" % (part[0], part[-1], e))
            continue
        res = res if isinstance(res, list) else [res]
        for port, block in zip(part, res):
            h = block.get("hourly") or {}
            out[port] = [v for t, v in zip(h.get("time") or [], h.get("sea_level_height_msl") or [])
                         if v is not None and t <= now]
    return out


def reference(levels):
    """La media en m, al centímetro, o None con pocas horas."""
    return round(st.fmean(levels), 2) if len(levels) >= MIN_HOURS else None


def path(port):
    return os.path.join(OUT, port + ".json")


def load(port):
    """El nivel/<puerto>.json de ahora, o None."""
    if not os.path.exists(path(port)):
        return None
    with open(path(port), encoding="utf-8") as f:
        return json.load(f)


def write(port, rec):
    """nivel/<puerto>.json con las claves de FIELDS, en ese orden."""
    with open(path(port), "w", encoding="utf-8") as f:
        f.write(json.dumps({k: rec[k] for k in FIELDS if k in rec}, separators=(",", ":")) + "\n")


def main_ref():
    os.makedirs(OUT, exist_ok=True)
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    where = points()
    keys = ports()
    for f in sorted(os.listdir(OUT)):
        if f.endswith(".json") and f[:-5] not in keys:
            os.remove(os.path.join(OUT, f))
            print("%s: ya no tiene referencia" % f[:-5])
    for port, levels in fetch(keys).items():
        ref = reference(levels)
        if ref is None:
            print("%s: %d horas, no alcanza: queda la de antes" % (port, len(levels)))
            continue
        old = load(port)
        if old and old.get("ref") == ref:
            print("%s: %+.2f m, sin cambios (del %s)" % (port, ref, old.get("at")))
            continue
        lat, lon = where[port]
        rec = dict(old or {})                        # las rayas quedan como estaban
        rec.update(port=port, lat=lat, lon=lon, ref=ref, days=DAYS, at=today)
        write(port, rec)
        print("%s: %+.2f m (antes %s)" % (port, ref, "%+.2f" % old["ref"] if old else "nada"))


# --- las rayas ---------------------------------------------------------------------------------------------------

def solar(lon):
    """El desfasaje UTC del sol en una longitud, en horas enteras, s: el de las horas del día en cualquier puerto
    (el de tide/regions.json es el de su tabla, UTC en las de los modelos)."""
    return round(lon / 15) * 3600


def surpluses(times, levels, off):
    """El agua de más de cada día del puerto, en m, del más viejo al más nuevo. La de una hora es el promedio de las
    25 horas alrededor menos la referencia de su día UTC: la media de las horas de los DAYS días anteriores, al
    centímetro, como la publica main_ref (con MIN_HOURS o más). La de un día (off: el desfasaje UTC del puerto, s,
    solar) es la media de sus horas LINES_HOURS que la tienen, si son LINES_DAY_LEAST o más."""
    lv = {int(t): v for t, v in zip(times, levels) if t is not None and v is not None}
    ts = sorted(lv)
    if not ts:
        return []
    cum = [0.0]
    for t in ts:
        cum.append(cum[-1] + lv[t])
    by = {}
    for t in ts:
        day = t - t % 86400
        if day - DAYS * 86400 < ts[0]:
            continue                                 # sin los DAYS días de antes
        a, b = bisect.bisect_left(ts, day - DAYS * 86400), bisect.bisect_left(ts, day)
        local = t + off
        if b - a < MIN_HOURS or not LINES_HOURS[0] <= local % 86400 // 3600 <= LINES_HOURS[1]:
            continue
        w = [lv.get(t + k * 3600) for k in range(-12, 13)]
        if None in w:
            continue
        by.setdefault(local // 86400, []).append(sum(w) / 25 - round((cum[b] - cum[a]) / (b - a), 2))
    return [st.fmean(x) for _, x in sorted(by.items()) if len(x) >= LINES_DAY_LEAST]


def lines(days):
    """(hi, lo) en m, al centímetro: los percentiles LINES_HI y LINES_LO del agua de más de los días; None con
    menos de LINES_LEAST días."""
    if len(days) < LINES_LEAST:
        return None
    v = sorted(days)
    q = lambda p: v[min(len(v) - 1, round(p * (len(v) - 1)))]     # noqa: E731
    return round(q(LINES_HI) * 100) / 100, round(q(LINES_LO) * 100) / 100


def span(today):
    """(desde, hasta) de la serie que se pide: hasta ayer, desde LINES_START o LINES_YEARS antes."""
    end = today - dt.timedelta(days=1)
    return max(LINES_START, end - dt.timedelta(days=365 * LINES_YEARS)), end


def weight(today):
    """Lo que pesa la serie de un puerto en las llamadas del día (un punto, una variable)."""
    a, b = span(today)
    return call_weight(1, 1, (b - a).days + 1)


def series(port, at, today):
    """(horas en s Unix, nivel en m) de la serie del puerto en at (lat, lon). Un 429 del día termina la corrida
    (era5_normals.Stop); uno de la hora o del minuto espera."""
    a, b = span(today)
    res = get(MARINE, [("latitude", "%.4f" % at[0]), ("longitude", "%.4f" % at[1]), ("hourly", "sea_level_height_msl"),
                       ("start_date", a.isoformat()), ("end_date", b.isoformat()), ("timezone", "GMT"),
                       ("timeformat", "unixtime")])
    h = res.get("hourly") or {}
    return h.get("time") or [], h.get("sea_level_height_msl") or []


def due(rec, today):
    """Al puerto le faltan las rayas, o tienen más de LINES_KEEP días; sin serie suficiente (hl_at sin hi), cada
    LINES_AGAIN."""
    at = rec.get("hl_at")
    return not at or (today - dt.date.fromisoformat(at)).days >= (LINES_KEEP if "hi" in rec else LINES_AGAIN)


def order(keys, have):
    """Los puertos en el orden en que se piden: los que nunca tuvieron rayas, después los de rayas más viejas, y en
    cada grupo los de las regiones que van primero en los índices (era5_normals.priority: Uruguay y sus vecinos)."""
    rank = priority()
    best = {}
    for reg, ps in regions().items():
        for p in ps:
            r = rank.get(reg, (9,))
            if p[0] not in best or r < best[p[0]]:
                best[p[0]] = r
    return sorted(keys, key=lambda k: (have[k].get("hl_at") or "", best.get(k, (9,)), k))


def main_lines(budget, names):
    today = dt.datetime.now(dt.timezone.utc).date()
    where = points()
    keys = names or ports()
    have = {k: load(k) for k in keys}
    have = {k: v for k, v in have.items() if v is not None}    # solo donde hay referencia
    todo = order([k for k in have if names or due(have[k], today)], have)
    w = weight(today)
    print("%d puertos con referencia, %d sin rayas o con rayas de hace un año (~%.0f llamadas cada uno)" % (
        len(have), len(todo), w), flush=True)
    spent = 0.0
    done = 0
    for k in todo:
        if spent + w > budget:
            break
        t0 = time.time()
        spent += w
        try:
            times, levels = series(k, where[k], today)
        except Stop as e:
            print("%s: se acabaron las llamadas del día (%s)" % (k, e), flush=True)
            break
        except ValueError as e:                     # Open-Meteo no acepta el pedido: tampoco mañana
            times, levels = [], []
            print("%s: %s" % (k, str(e)[:120]), flush=True)
        except RuntimeError as e:                   # Open-Meteo caído: la próxima corrida
            print("%s: %s" % (k, e), flush=True)
            continue
        days = surpluses(times, levels, solar(where[k][1]))
        ln = lines(days)
        rec = dict(load(k) or have[k])              # la referencia pudo cambiar mientras tanto
        rec.pop("hi", None)
        rec.pop("lo", None)
        if ln:
            rec["hi"], rec["lo"] = ln
        rec["hl_at"] = today.isoformat()
        rec["hl_days"] = len(days)
        write(k, rec)
        done += 1
        print("%3d/%d %-16s %4d días  %s  %5.0f llamadas" % (
            done, len(todo), k, len(days), "hi %+.2f lo %+.2f" % ln if ln else "sin rayas", spent), flush=True)
        if k != todo[-1]:
            time.sleep(max(0, w / PER_HOUR * 3600 - (time.time() - t0)))
    print("rayas de %d puertos, faltan %d, %.0f llamadas" % (done, len(todo) - done, spent), flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("ports", nargs="*", help="con --rayas: solo estos puertos")
    ap.add_argument("--rayas", action="store_true", help="las rayas de mucha y poca agua (hi, lo)")
    ap.add_argument("--budget", type=float, default=LINES_BUDGET, help="con --rayas: llamadas de Open-Meteo como máximo")
    a = ap.parse_args()
    if a.rayas:
        main_lines(a.budget, a.ports)
    else:
        main_ref()


if __name__ == "__main__":
    main()
