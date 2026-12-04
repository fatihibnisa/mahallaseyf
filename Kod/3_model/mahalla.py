"""MahallaSeyf yadrosi: xonadonlar ro'yxatini tanish, shaxsiy ma'lumotlarni olib tashlash, noyob birikmalarni
tekshirish (k-anonimlik), anonim ko'rsatkichlar va bandlik / kambag'allik / daromad bo'yicha izohli tavsiyalar.
Tavsiyalar qoidalarga asoslangan va faqat maslahat xarakterida: qarorni mas'ul xodim qabul qiladi.
"""
import hashlib
import hmac
import re

import numpy as np
import pandas as pd

# ustun roli -> nomidagi kalit so'zlar (kichik harf, apostrofsiz)
ROLES = {
    # aniqroq rollar birinchi: "Uy-joy holati" uy raqami emas, "Daromad manbai" daromad emas
    "uyjoy": r"uy.joy|turar joy|housing",
    "manba": r"manba|source",
    "fish": r"f\.?i\.?sh|fio|ism|familiya|fullname|full name|name",
    "jshshir": r"jshshir|pinfl|jshir",
    "pasport": r"pasport|passport|guvohnoma",
    "telefon": r"telefon|tel\b|phone|mobil",
    "uy": r"uy raqami|uy\b|xonadon raqami|kvartira|manzil|address",
    "kocha": r"kocha|ko.cha|street|mavze|massiv",
    "yil": r"tugilgan|tug.ilgan|birth|yil\b",
    "yosh": r"^yosh|age",
    "jinsi": r"jins|gender|sex",
    "azo": r"oila azo|a.zolari|azolar|oila soni|members",
    "bola": r"bola",
    "pensioner": r"pension|nafaqaxo",
    "nogiron": r"nogiron",
    "layoqatli": r"layoqat",
    "ishlaydi": r"ishlayotgan|ishlaydi|band\b|employed",
    "ishsiz": r"ishsiz|unemploy",
    "daromad": r"daromad|income|maosh",
    "talim": r"malumot|ma.lumoti|talim|education",
    "tomorqa": r"tomorqa|sotix|yer maydon",
    "daftar": r"daftar|toifa|reyestr",
    "yordam": r"yordam|olgan|aid|support",
}
PII = {"fish", "jshshir", "pasport", "telefon", "uy"}
LABEL = {"fish": "F.I.Sh.", "jshshir": "JSHSHIR", "pasport": "Pasport", "telefon": "Telefon", "uy": "Uy raqami / manzil",
         "kocha": "Ko'cha", "yil": "Tug'ilgan yil", "yosh": "Yoshi", "jinsi": "Jinsi", "azo": "Oila a'zolari", "bola": "Bolalar soni",
         "pensioner": "Pensionerlar", "nogiron": "Nogironligi borlar", "layoqatli": "Mehnatga layoqatli", "ishlaydi": "Ishlayotganlar",
         "ishsiz": "Ishsizlar", "daromad": "Oylik daromad", "manba": "Daromad manbai", "talim": "Ma'lumoti", "uyjoy": "Uy-joy holati",
         "tomorqa": "Tomorqa (sotix)", "daftar": "Daftar", "yordam": "Olgan yordam", "boshqa": "Boshqa (tahlilda ishlatilmaydi)"}
NUMERIC_ROLES = {"yil", "yosh", "azo", "bola", "pensioner", "nogiron", "layoqatli", "ishlaydi", "ishsiz", "daromad", "tomorqa"}


def norm(s):
    return re.sub(r"[`'ʻʼ‘’]", "", str(s).lower()).strip()


def detect_roles(df):
    """Har bir ustunga rol taklif qiladi: avval nomi bo'yicha, so'ng qiymatlari bo'yicha (JSHSHIR, telefon)."""
    out, used = {}, set()
    for c in df.columns:
        n, role = norm(c), "boshqa"
        for r, pat in ROLES.items():
            if r not in used and re.search(pat, n):
                role = r; break
        if role == "boshqa":
            v = df[c].dropna().astype(str).head(200)
            if len(v) and v.str.fullmatch(r"\d{14}").mean() > 0.8:
                role = "jshshir"
            elif len(v) and v.str.replace(r"[\s\-()]", "", regex=True).str.fullmatch(r"\+?998\d{9}|\d{9}").mean() > 0.8:
                role = "telefon"
            elif len(v) and v.str.fullmatch(r"[A-Z]{2}\d{7}").mean() > 0.8:
                role = "pasport"
        used.add(role)
        out[c] = role
    return out


def mask(v, role):
    s = str(v)
    if role in PII and s and s != "nan":
        return s[:2] + "•" * max(len(s) - 3, 3) + s[-1:]
    return s


def pseudonyms(df, roles, secret):
    """Barqaror psevdonim: JSHSHIR (bo'lmasa F.I.Sh. + ko'cha + uy) dan mahalliy maxfiy kalit bilan HMAC.
    Kalit faqat shu kompyuterda saqlanadi, shuning uchun koddan ismni tiklab bo'lmaydi; bir oila har oy bir xil kod oladi."""
    key_cols = [c for c, r in roles.items() if r == "jshshir"] or [c for c, r in roles.items() if r in ("fish", "kocha", "uy")]
    if not key_cols or not secret:
        return [f"Oila-{i + 1:04d}" for i in range(len(df))]
    raw = df[key_cols].astype(str).agg("|".join, axis=1)
    ids = ["Oila-" + hmac.new(secret, v.encode(), hashlib.sha256).hexdigest()[:6].upper() for v in raw]
    seen = {}
    for i, v in enumerate(ids):                     # takror bo'lsa (bir xil JSHSHIR) - tartib raqami qo'shiladi
        seen[v] = seen.get(v, 0) + 1
        if seen[v] > 1:
            ids[i] = f"{v}-{seen[v]}"
    return ids


def prepare(df, roles, secret=None):
    """Rollar bo'yicha standart jadval. Shaxsiy ustunlar ajratib olinadi (faqat xotirada qoladi)."""
    df = df.copy()
    pid = pseudonyms(df, roles, secret)
    name_col = next((c for c, r in roles.items() if r == "fish"), None)
    names = dict(zip(pid, df[name_col].astype(str))) if name_col else {}
    t = pd.DataFrame({"oila": pid})
    for c, r in roles.items():
        if r in PII or r == "boshqa":
            continue
        t[r] = pd.to_numeric(df[c], errors="coerce") if r in NUMERIC_ROLES else df[c].astype(str).str.strip().replace({"nan": np.nan})
    if "yil" in t and "yosh" not in t:
        t["yosh"] = 2026 - t["yil"]
    t = t.drop(columns=["yil"], errors="ignore")
    for r in ("azo", "bola", "pensioner", "nogiron", "ishsiz", "ishlaydi", "tomorqa"):
        if r in t:
            t[r] = t[r].fillna(0)
    if "azo" in t:
        t["azo"] = t["azo"].clip(lower=1)
    if "layoqatli" not in t and {"azo", "bola", "pensioner"} <= set(t):
        t["layoqatli"] = (t["azo"] - t["bola"] - t["pensioner"]).clip(lower=0)
    if "daromad" in t and "azo" in t:
        t["kishi_boshiga"] = (t["daromad"] / t["azo"]).round(0)
    removed = [c for c, r in roles.items() if r in PII]
    return t, names, removed


def k_anon(t, k=5):
    """Ko'cha, yosh guruhi, jins, oila hajmi va nogironlik birikmasi k tadan kam xonadonda uchrasa - xavfli."""
    q = pd.DataFrame(index=t.index)
    if "kocha" in t: q["kocha"] = t["kocha"]
    if "yosh" in t: q["yosh"] = (t["yosh"] // 10 * 10).astype("Int64").astype(str) + "+"
    if "jinsi" in t: q["jinsi"] = t["jinsi"]
    if "azo" in t: q["azo"] = t["azo"].clip(upper=8)
    if "nogiron" in t: q["nogiron"] = t["nogiron"] > 0
    if q.empty:
        return {"maydonlar": [], "xavfli": 0, "ulush": 0.0}
    size = q.groupby(list(q.columns), dropna=False)[q.columns[0]].transform("size")
    risky = int((size < k).sum())
    return {"maydonlar": list(q.columns), "k": k, "xavfli": risky, "ulush": round(risky / len(t), 4),
            "guruhlar": int(q.drop_duplicates().shape[0])}


def k_anon_levels(t, k=5):
    """Umumlashtirish darajasiga qarab xavf qanday kamayishi: barcha belgilar -> ko'chasiz -> faqat yosh guruhi va jins."""
    levels = [("Ko'cha + yosh + jins + oila hajmi + nogironlik", t),
              ("Ko'chasiz", t.drop(columns=["kocha"], errors="ignore")),
              ("Ko'chasiz, oila hajmi guruhlangan (1–3, 4–6, 7+)", t.drop(columns=["kocha"], errors="ignore").assign(
                  azo=lambda x: pd.cut(x["azo"], [0, 3, 6, 99], labels=[3, 6, 9]).astype(float) if "azo" in x else None)),
              ("Faqat yosh guruhi va jins", t[[c for c in ("oila", "yosh", "jinsi") if c in t]])]
    return [{"daraja": n, **k_anon(d, k)} for n, d in levels]


# ustuvorlik qoidalari vaznlari (Sozlamalar bo'limida o'zgartiriladi)
WEIGHTS = {"kambagal_asos": 30, "kambagal_chuqurlik": 20, "nogiron": 10, "kop_bolali": 8, "uy_qoniqarsiz": 8,
           "ishsiz_asos": 25, "ishsiz_har_biri": 5, "mavsumiy": 12, "tomorqa": 12, "chegaraga_yaqin": 10, "min_ball": 30}
W_LABEL = {"kambagal_asos": "Daromad chegaradan past (asosiy ball)", "kambagal_chuqurlik": "Chegaradan qancha past bo'lsa (qo'shimcha, eng ko'pi)",
           "nogiron": "Nogironligi bor a'zo", "kop_bolali": "3 va undan ko'p bola", "uy_qoniqarsiz": "Uy-joy sharoiti qoniqarsiz",
           "ishsiz_asos": "Ishsiz mehnatga layoqatli a'zo (asosiy ball)", "ishsiz_har_biri": "Har bir ishsiz uchun (3 tagacha)",
           "mavsumiy": "Daromad mavsumiy ishga bog'liq", "tomorqa": "3+ sotix tomorqa, daromad past", "chegaraga_yaqin": "Ishlaydi, daromad chegaraga yaqin",
           "min_ball": "Ro'yxatga kirish uchun eng kam ball"}
KB, BD, DR = "Kambag'allikdan chiqarish", "Bandlikni ta'minlash", "Daromadni oshirish"


def recommend(t, chegara, w=None):
    """Har bir xonadon uchun ustuvorlik bali (0-100), yo'nalishlar va sabablar (har birining bali bilan). Faqat tavsiya."""
    w = {**WEIGHTS, **(w or {})}
    rows = []
    for _, r in t.iterrows():
        g = lambda k, d=0: (r[k] if k in r and pd.notna(r[k]) else d)
        rs = []                                   # (ball, yo'nalish, matn)
        kb = g("kishi_boshiga", None)
        if kb is not None and kb < chegara:
            rs.append((w["kambagal_asos"] + min(w["kambagal_chuqurlik"], int(w["kambagal_chuqurlik"] * (chegara - kb) / chegara)), KB,
                       f"kishi boshiga daromad {int(kb):,} so'm — chegaradan past".replace(",", " ")))
        if g("nogiron") > 0:
            rs.append((w["nogiron"], KB, f"nogironligi bor a'zo: {int(g('nogiron'))}"))
        if g("bola") >= 3:
            rs.append((w["kop_bolali"], KB, f"ko'p bolali oila: {int(g('bola'))} bola"))
        if str(g("uyjoy", "")).lower().startswith("qoniqarsiz"):
            rs.append((w["uy_qoniqarsiz"], KB, "uy-joy sharoiti qoniqarsiz"))
        if g("ishsiz") > 0:
            rs.append((w["ishsiz_asos"] + w["ishsiz_har_biri"] * min(int(g("ishsiz")), 3), BD, f"mehnatga layoqatli {int(g('ishsiz'))} nafar a'zo ishsiz"))
        if str(g("manba", "")).lower().startswith("mavsumiy"):
            rs.append((w["mavsumiy"], DR, "daromad mavsumiy ishga bog'liq"))
        if g("tomorqa") >= 3 and kb is not None and kb < chegara * 1.5:
            rs.append((w["tomorqa"], DR, f"{int(g('tomorqa'))} sotix tomorqa samarali ishlatilmayapti"))
        if g("ishlaydi") > 0 and kb is not None and chegara <= kb < chegara * 1.5:
            rs.append((w["chegaraga_yaqin"], DR, "ishlaydi, ammo daromad chegaraga yaqin"))
        score = int(min(100, sum(x[0] for x in rs)))
        if not rs or score < w["min_ball"]:
            continue
        dirs = {}
        for pts, d, _ in rs:
            dirs[d] = dirs.get(d, 0) + pts
        actions = []
        if BD in dirs:
            actions.append("vakansiyaga yo'naltirish" if str(g("talim", "")).lower() in ("oliy", "o'rta maxsus", "orta maxsus") else "kasb-hunarga o'qitish")
        if KB in dirs:
            actions.append("ijtimoiy yordam yoki subsidiya holatini ko'rib chiqish")
        if DR in dirs:
            actions.append("tomorqa yoki oilaviy tadbirkorlikni qo'llab-quvvatlash" if g("tomorqa") >= 3 else "qo'shimcha daromad manbai (kasb, kredit)")
        rs.sort(key=lambda x: -x[0])
        rows.append({"oila": r["oila"], "ball": score, "yonalishlar": sorted(dirs, key=lambda d: -dirs[d]), "yonalish_ball": dirs,
                     "sabablar": [x[2] for x in rs], "sabab_ball": [{"ball": x[0], "yonalish": x[1], "matn": x[2]} for x in rs],
                     "harakatlar": actions, "olgan_yordam": str(g("yordam", "")) if "yordam" in t else "",
                     "daftar": str(g("daftar", "")) if "daftar" in t else "", "kocha": str(g("kocha", "")) if "kocha" in t else "",
                     "jinsi": str(g("jinsi", "")) if "jinsi" in t else "",
                     "profil": {k: (int(g(k)) if k in t and pd.notna(r.get(k)) else None) for k in
                                ("azo", "bola", "pensioner", "nogiron", "layoqatli", "ishlaydi", "ishsiz", "kishi_boshiga", "tomorqa")}})
    return sorted(rows, key=lambda x: -x["ball"])


def fairness(t, recs):
    """Tavsiyalar guruhlar kesimida (oila boshlig'ining jinsi, ko'cha) - qo'llanma talabi: kamsitish yo'qligini tekshirish."""
    flagged = {r["oila"] for r in recs}
    t = t.assign(_f=t["oila"].isin(flagged))
    out = {"umumiy": round(float(t["_f"].mean()), 4)}
    for col in ("jinsi", "kocha"):
        if col in t:
            g = t.groupby(col)["_f"].agg(["mean", "size"]).reset_index()
            out[col] = [{"guruh": str(a), "ulush": round(float(b), 4), "soni": int(c)} for a, b, c in g.values]
    return out


def suppress(n, k=5):
    return n if n >= k or n == 0 else f"<{k}"


def dashboard(t, recs, chegara):
    d = {"oilalar": int(len(t)), "azolar": int(t["azo"].sum()) if "azo" in t else None}
    if "kishi_boshiga" in t:
        d["kambagal"] = int((t["kishi_boshiga"] < chegara).sum())
        d["kishi_boshiga_median"] = int(t["kishi_boshiga"].median())
        edges = [0, chegara * 0.5, chegara, chegara * 1.5, chegara * 2, chegara * 3, np.inf]
        lab = ["<0,5×", "0,5–1×", "1–1,5×", "1,5–2×", "2–3×", ">3×"]
        d["daromad_taqsimot"] = {"labels": lab, "data": pd.cut(t["kishi_boshiga"], edges, labels=lab, right=False).value_counts().reindex(lab).fillna(0).astype(int).tolist()}
    for col in ("ishsiz", "nogiron", "bola"):
        if col in t:
            d[col + "_jami"] = int(t[col].sum())
    for col in ("daftar", "yordam", "manba", "talim"):
        if col in t:
            vc = t[col].fillna("noma'lum").value_counts()
            d[col] = {"labels": vc.index.astype(str).tolist(), "data": vc.astype(int).tolist()}
    if "kocha" in t:
        flagged = {r["oila"] for r in recs}
        g = t.assign(_f=t["oila"].isin(flagged)).groupby("kocha").agg(oilalar=("oila", "size"), tavsiya=("_f", "sum")).reset_index()
        g = g.sort_values("tavsiya", ascending=False)
        d["kocha"] = {"labels": g["kocha"].astype(str).tolist(), "oilalar": g["oilalar"].astype(int).tolist(), "tavsiya": g["tavsiya"].astype(int).tolist()}
    yon = {}
    for r in recs:
        for y in r["yonalishlar"]:
            yon[y] = yon.get(y, 0) + 1
    d["yonalishlar"] = yon
    d["tavsiyalar"] = len(recs)
    return d


def streets(t, recs, chegara):
    """Ko'chalar kesimidagi ko'rsatkichlar (issiqlik jadvali uchun)."""
    if "kocha" not in t:
        return []
    flagged = {r["oila"] for r in recs}
    t = t.assign(_f=t["oila"].isin(flagged), _p=(t["kishi_boshiga"] < chegara) if "kishi_boshiga" in t else False)
    out = []
    for k, g in t.groupby("kocha"):
        lay = g["layoqatli"].sum() if "layoqatli" in g else 0
        out.append({"kocha": str(k), "oilalar": int(len(g)), "kambagal_ulush": round(float(g["_p"].mean()), 4),
                    "ishsizlik": round(float(g["ishsiz"].sum() / lay), 4) if lay else None,
                    "kishi_boshiga": int(g["kishi_boshiga"].median()) if "kishi_boshiga" in g else None,
                    "nogiron": int(g["nogiron"].sum()) if "nogiron" in g else None, "tavsiya": int(g["_f"].sum()),
                    "ustuvor": int(sum(1 for r in recs if r["kocha"] == str(k) and r["ball"] >= 50))})
    return sorted(out, key=lambda x: -x["kambagal_ulush"])


def rates(t, chegara):
    d = {}
    if "kishi_boshiga" in t:
        d["kambagallik"] = round(float((t["kishi_boshiga"] < chegara).mean()), 4)
    if {"ishlaydi", "layoqatli"} <= set(t) and t["layoqatli"].sum():
        d["bandlik"] = round(float(t["ishlaydi"].sum() / t["layoqatli"].sum()), 4)
    if "yordam" in t and "kishi_boshiga" in t:
        poor = t[t["kishi_boshiga"] < chegara]
        d["yordam_qamrovi"] = round(float((poor["yordam"].fillna("yo'q").astype(str).str.lower() != "yo'q").mean()), 4) if len(poor) else None
    return d


def insights(t, recs, chegara, streets_, kanon):
    """Panel uchun avtomatik xulosalar (faqat hisoblangan raqamlar asosida)."""
    out, rt = [], rates(t, chegara)
    if "kambagallik" in rt:
        out.append(("alert", f"Xonadonlarning {rt['kambagallik'] * 100:.1f} foizida kishi boshiga daromad chegaradan ({chegara:,} so'm) past.".replace(",", " ")))
    if "bandlik" in rt:
        out.append(("briefcase", f"Mehnatga layoqatli a'zolarning {rt['bandlik'] * 100:.1f} foizi ishlaydi; {int(t['ishsiz'].sum())} nafari ishsiz."))
    if rt.get("yordam_qamrovi") is not None:
        out.append(("users", f"Chegaradan past oilalarning {rt['yordam_qamrovi'] * 100:.0f} foizi hozirgacha biror yordam olgan — qolganlari e'tibordan chetda qolgan bo'lishi mumkin."))
    if streets_:
        s0 = streets_[0]
        out.append(("map", f"Eng og'ir ko'cha — {s0['kocha']}: oilalarning {s0['kambagal_ulush'] * 100:.0f} foizi chegaradan past, {s0['ustuvor']} ta ustuvor oila."))
    top = sum(1 for r in recs if r["ball"] >= 50)
    out.append(("target", f"{len(recs)} ta oilaga tavsiya berildi, shundan {top} tasi ustuvor (ball 50 va undan yuqori)."))
    out.append(("fingerprint", f"Ism olib tashlansa ham, xonadonlarning {kanon['ulush'] * 100:.0f} foizini belgilar birikmasi orqali topish mumkin — ro'yxat tashqariga faqat anonim yoki sintetik ko'rinishda beriladi."))
    return [{"ikonka": i, "matn": m} for i, m in out]


def simulate(t, recs, chegara, ish=0, maosh=0, sub=0, sub_summa=0):
    """"Nima bo'ladi, agar": ishsizlarga N ta ish o'rni va M ta oilaga subsidiya berilsa, nechta oila chegaradan chiqadi.
    Ish o'rinlari bandlik yo'nalishidagi eng yuqori ballli oilalarga, subsidiya esa eng kam daromadli oilalarga beriladi (dastlabki hisob)."""
    if "kishi_boshiga" not in t:
        return None
    inc = t.set_index("oila")["daromad"].astype(float).copy(); azo = t.set_index("oila")["azo"].astype(float)
    ish_left = int(ish)
    for r in recs:
        if ish_left <= 0:
            break
        if BD in r["yonalishlar"]:
            n = min(ish_left, int(r["profil"]["ishsiz"] or 0)); inc[r["oila"]] += n * maosh; ish_left -= n
    poor = (inc / azo).sort_values()
    poor = poor[poor < chegara].index[: int(sub)]
    inc[poor] += sub_summa
    before = int((t["kishi_boshiga"] < chegara).sum()); after = int(((inc / azo) < chegara).sum())
    return {"oldin": before, "keyin": after, "chiqdi": before - after, "ish_berildi": int(ish) - ish_left, "subsidiya": int(len(poor)),
            "oldin_ulush": round(before / len(t), 4), "keyin_ulush": round(after / len(t), 4),
            "xarajat_oyiga": int(len(poor) * sub_summa)}
