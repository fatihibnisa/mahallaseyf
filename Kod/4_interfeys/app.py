"""MahallaSeyf - mahalla xonadonlar ro'yxatini maxfiylikni saqlagan holda tahlil qilish va bandlik, kambag'allikdan
chiqarish hamda daromadni oshirish bo'yicha izohli tavsiyalar berish tizimi (FastAPI).

Maxfiylik: yuklangan fayl va undagi ismlar faqat shu kompyuter xotirasida turadi, diskka yozilmaydi va internetga
yuborilmaydi. Diskka faqat shaxsiy ma'lumotsiz natijalar (anonim hisobot, psevdonimli tavsiyalar, sintetik nusxa,
sinov natijalari) saqlanadi. Ishga tushirish: run_site.bat  (yoki: uvicorn app:app --port 8005)
"""
import io
import json
import os
import sys
import threading
import time
import uuid
from pathlib import Path

import numpy as np
import pandas as pd
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "3_model"))
import mahalla as M  # noqa: E402
from evaluate import column_similarity, correlation_similarity, privacy  # noqa: E402
from generators import GaussianCopula  # noqa: E402

RES = ROOT / "results"
(RES / "sinovlar").mkdir(parents=True, exist_ok=True)
SAMPLE = ROOT / "data" / "SINOV_namuna_xonadonlar_SINTETIK.xlsx"
S = {}                      # sessiyalar: faqat xotirada
KEYF = RES / ".kalit"       # barqaror psevdonim uchun mahalliy maxfiy kalit (kompyuterdan chiqmaydi)
if not KEYF.exists():
    KEYF.write_bytes(os.urandom(32))
SECRET = KEYF.read_bytes()
PLAN = RES / "reja.json"    # ish rejasi: faqat psevdonimlar, ismsiz
LOCK = threading.Lock()
app = FastAPI(title="MahallaSeyf")


def read_table(body, name):
    if name.lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(body))
    return pd.read_csv(io.BytesIO(body), sep=None, engine="python")


def preview(sid):
    s = S[sid]; df, roles = s["raw"], s["roles"]
    cols = [{"nom": str(c), "rol": roles[c], "pii": roles[c] in M.PII, "bosh": int(df[c].isna().sum()),
             "namuna": [M.mask(v, roles[c]) for v in df[c].dropna().head(3)]} for c in df.columns]
    return {"sid": sid, "fayl": s["fayl"], "qatorlar": int(len(df)), "ustunlar": cols, "rollar": M.LABEL, "sinov_fayli": s["sinov_fayli"]}


@app.post("/api/yuklash")
async def upload(request: Request, name: str = "jadval.xlsx"):
    try:
        df = read_table(await request.body(), name)
    except Exception as e:
        return {"xato": f"Faylni o'qib bo'lmadi: {str(e)[:200]}"}
    df = df.dropna(how="all").dropna(axis=1, how="all")
    sid = uuid.uuid4().hex[:8]
    S[sid] = {"raw": df, "roles": M.detect_roles(df), "fayl": name, "sinov_fayli": "SINTETIK" in name.upper()}
    return preview(sid)


@app.post("/api/namuna")
def sample():
    df = pd.read_excel(SAMPLE)
    sid = uuid.uuid4().hex[:8]
    S[sid] = {"raw": df, "roles": M.detect_roles(df), "fayl": SAMPLE.name, "sinov_fayli": True}
    return preview(sid)


@app.post("/api/tahlil")
def analyse(sid: str, chegara: int = 650000, rollar: str = "", vazn: str = ""):
    s = S.get(sid)
    if not s:
        return {"xato": "Sessiya topilmadi, faylni qayta yuklang"}
    t0 = time.time()
    if rollar:
        s["roles"].update({k: v for k, v in json.loads(rollar).items() if k in s["roles"]})
    t, names, removed = M.prepare(s["raw"], s["roles"], SECRET)
    if "azo" not in t:
        return {"xato": "\"Oila a'zolari\" ustuni topilmadi: ustunlar jadvalida rolini belgilang"}
    w = {k: float(v) for k, v in (json.loads(vazn) if vazn else {}).items() if k in M.WEIGHTS}
    recs = M.recommend(t, chegara, w)
    st = M.streets(t, recs, chegara); kan = M.k_anon(t)
    s.update(t=t, names=names, recs=recs, chegara=chegara)
    res = {"sid": sid, "fayl": s["fayl"], "sinov_fayli": s["sinov_fayli"], "chegara": chegara, "soniya": round(time.time() - t0, 2),
           "olib_tashlandi": [str(c) for c in removed], "ustunlar": [M.LABEL.get(c, c) for c in t.columns if c != "oila"],
           "kanon": kan, "kanon_darajalar": M.k_anon_levels(t), "panel": M.dashboard(t, recs, chegara),
           "kochalar": st, "korsatkichlar": M.rates(t, chegara), "xulosalar": M.insights(t, recs, chegara, st, kan),
           "vaznlar": {**M.WEIGHTS, **w}, "vazn_nomlari": M.W_LABEL, "sana": time.strftime("%Y-%m-%d"),
           "tavsiyalar": recs, "adolat": M.fairness(t, recs), "ism_bor": bool(names)}
    s["res"] = res
    return res


@app.get("/api/vaznlar")
def weights():
    return {"vaznlar": M.WEIGHTS, "nomlar": M.W_LABEL}


@app.post("/api/simulyator")
def simulator(sid: str, ish: int = 0, maosh: int = 0, sub: int = 0, sub_summa: int = 0):
    s = S.get(sid)
    if not s or "t" not in s:
        return {"xato": "Avval tahlil qiling"}
    return M.simulate(s["t"], s["recs"], s["chegara"], ish, maosh, sub, sub_summa)


def plan_read():
    return json.loads(PLAN.read_text(encoding="utf-8")) if PLAN.exists() else []


@app.get("/api/reja")
def plan_get():
    return plan_read()


@app.post("/api/reja")
async def plan_save(request: Request):
    """Ish rejasi bandini qo'shish yoki yangilash. Faqat psevdonim saqlanadi (ism, JSHSHIR yo'q)."""
    item = await request.json()
    allowed = ("oila", "yonalish", "harakat", "masul", "muddat", "holat", "izoh", "ball")
    item = {k: str(item.get(k, ""))[:300] for k in allowed}
    items = [x for x in plan_read() if x["oila"] != item["oila"] or x["yonalish"] != item["yonalish"]]
    old = next((x for x in plan_read() if x["oila"] == item["oila"] and x["yonalish"] == item["yonalish"]), {})
    item["qoshilgan"] = old.get("qoshilgan", time.strftime("%Y-%m-%d")); item["yangilangan"] = time.strftime("%Y-%m-%d")
    items.insert(0, item)
    PLAN.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"ok": True, "soni": len(items)}


@app.delete("/api/reja")
def plan_delete(oila: str, yonalish: str):
    items = [x for x in plan_read() if not (x["oila"] == oila and x["yonalish"] == yonalish)]
    PLAN.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"ok": True}


@app.get("/api/ism")
def real_name(sid: str, oila: str):
    """Ism faqat shu kompyuterda, xotiradan ko'rsatiladi (fayl yoki hisobotlarga yozilmaydi)."""
    s = S.get(sid)
    return {"ism": (s or {}).get("names", {}).get(oila, "—")}


@app.post("/api/sintetik")
def synthetic(sid: str):
    s = S.get(sid)
    if not s or "t" not in s:
        return {"xato": "Avval tahlil qiling"}
    with LOCK:
        t = s["t"].drop(columns=["oila", "kishi_boshiga"], errors="ignore").copy()
        num = [c for c in t.columns if pd.api.types.is_numeric_dtype(t[c])]
        cat = [c for c in t.columns if c not in num]
        for c in num:
            t[c] = t[c].fillna(t[c].median())
        for c in cat:
            t[c] = t[c].fillna("noma'lum").astype(str)
        mask = np.random.default_rng(0).random(len(t)) < 0.8
        tr, ho = t[mask].reset_index(drop=True), t[~mask].reset_index(drop=True)
        synth = GaussianCopula().fit(tr, num, cat).sample(len(t), seed=1)
        cols = column_similarity(tr, synth, num, cat)
        corr, _, _ = correlation_similarity(tr, synth, num, cat)
        p = privacy(tr, ho, synth, num, cat, n=1000)
        safe = p["exact_copies"] <= p["exact_holdout"] * 1.5 + 0.01 and p["dcr_ratio"] >= 0.8
        s["synth"] = synth.rename(columns={c: M.LABEL.get(c, c) for c in synth.columns})
    return {"qatorlar": len(synth), "ustun_oxshashligi": float(np.mean(list(cols.values()))), "boglanish": float(corr),
            "dcr_nisbati": p["dcr_ratio"], "aniq_nusxa": p["exact_copies"], "tabiiy": p["exact_holdout"], "xavfsiz": bool(safe)}


def csv_response(df, name):
    return Response(df.to_csv(index=False).encode("utf-8-sig"), media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="{name}"'})


@app.get("/api/yuklab/{sid}/{kind}")
def download(sid: str, kind: str):
    s = S.get(sid) or {}
    if kind == "sintetik" and "synth" in s:
        return csv_response(s["synth"], "mahalla_sintetik_nusxa.csv")
    if kind == "tavsiyalar" and "recs" in s:
        df = pd.DataFrame([{"Oila (psevdonim)": r["oila"], "Ball": r["ball"], "Yo'nalishlar": "; ".join(r["yonalishlar"]),
                            "Sabablar": "; ".join(r["sabablar"]), "Tavsiya etilgan harakat": "; ".join(r["harakatlar"]),
                            "Olgan yordam": r["olgan_yordam"], "Daftar": r["daftar"]} for r in s["recs"]])
        return csv_response(df, "tavsiyalar_psevdonimli.csv")
    if kind == "hisobot" and "res" in s:
        p = s["res"]["panel"]; k = 5
        rows = [("Xonadonlar soni", p["oilalar"]), ("Aholi (oila a'zolari)", p.get("azolar")),
                ("Kambag'allik chegarasidan past oilalar", M.suppress(p.get("kambagal", 0), k)),
                ("Ishsiz mehnatga layoqatli a'zolar", M.suppress(p.get("ishsiz_jami", 0), k)),
                ("Kishi boshiga daromad medianasi, so'm", p.get("kishi_boshiga_median")),
                ("Tavsiya berilgan oilalar", M.suppress(p["tavsiyalar"], k))]
        rows += [(f"Yo'nalish: {a}", M.suppress(b, k)) for a, b in p["yonalishlar"].items()]
        if "kocha" in p:
            rows += [(f"Ko'cha: {a} — tavsiya / oilalar", f"{M.suppress(b, k)} / {M.suppress(c, k)}")
                     for a, c, b in zip(p["kocha"]["labels"], p["kocha"]["oilalar"], p["kocha"]["tavsiya"])]
        return csv_response(pd.DataFrame(rows, columns=["Ko'rsatkich", "Qiymat (5 dan kichik sonlar yashirilgan)"]), "anonim_hisobot.csv")
    return Response("Topilmadi", status_code=404)


# ---------------- sinov rejimi: hokim yordamchisi tavsiyalarni baholaydi ----------------
@app.post("/api/sinov/boshlash")
def test_start(sid: str, soni: int = 20):
    s = S.get(sid)
    if not s or "recs" not in s:
        return {"xato": "Avval tahlil qiling"}
    s["test"] = {"boshlandi": time.time(), "belgilar": {}, "ruyxat": [r["oila"] for r in s["recs"][:soni]]}
    return {"ruyxat": s["test"]["ruyxat"]}


@app.post("/api/sinov/belgi")
def test_mark(sid: str, oila: str, togri: int):
    S[sid]["test"]["belgilar"][oila] = bool(togri)
    return {"ok": True, "belgilangan": len(S[sid]["test"]["belgilar"])}


@app.post("/api/sinov/yakun")
async def test_finish(request: Request, sid: str):
    s = S[sid]; z = s["test"]
    body = await request.json() if (await request.body()) else {}
    n = len(z["belgilar"]); ok = sum(z["belgilar"].values())
    r = {"sana": time.strftime("%Y-%m-%d %H:%M"), "fayl": s["fayl"], "sinov_fayli": s["sinov_fayli"],
         "baholangan": n, "togri": ok, "aniqlik": round(ok / n, 4) if n else None,
         "daqiqa": round((time.time() - z["boshlandi"]) / 60, 1), "tahlil_soniya": s["res"]["soniya"],
         "foydalanuvchi": body.get("foydalanuvchi", ""), "fikr": body.get("fikr", "")}
    (RES / "sinovlar" / f"sinov_{time.strftime('%Y%m%d_%H%M%S')}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    return r


@app.get("/api/sinov/natijalar")
def test_results():
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((RES / "sinovlar").glob("*.json"), reverse=True)]


@app.get("/")
def index():
    return FileResponse(Path(__file__).parent / "static" / "index.html")


app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")
