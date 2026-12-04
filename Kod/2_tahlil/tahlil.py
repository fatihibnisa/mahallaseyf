# %% [markdown]
# # "Namuna" MFY: ma'lumotlarni tozalash, razvedka tahlili va vizualizatsiya (5-mavzu)
# Kirish: `Hujjat/Namuna_MFY_amaliyot_malumotlari.xlsx` (3-, 5-, 7-ilovalar) va `Kod/data/sorov/*.csv` (Google Forms javoblari).
# Natija: `Visual/Rasmlar/2_Tahlil/*.png` va `Kod/results/tahlil_natijalari.txt`.
# Ma'lumot hali kiritilmagan bo'lsa, tegishli bo'lim o'tkazib yuboriladi (taxminiy qiymat qo'yilmaydi).

# %%
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

KOD = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path.cwd().parent
XLSX = KOD.parent / "Hujjat" / "Namuna_MFY_amaliyot_malumotlari.xlsx"
OUT = KOD.parent / "Visual" / "Rasmlar" / "2_Tahlil"
OUT.mkdir(parents=True, exist_ok=True)
LOG = []
sns.set_theme(style="whitegrid")
COL = "#0f766e"


def say(*a):
    s = " ".join(str(x) for x in a); print(s); LOG.append(s)


def save(name, note):
    plt.tight_layout(); plt.savefig(OUT / name, dpi=140); plt.close(); say(f"[rasm] {name}: {note}")


# %% [markdown]
# ## 1. Mahalla ko'rsatkichlari va tuman bilan solishtirish (3-ilova)

# %%
ind = pd.read_excel(XLSX, sheet_name="3-ilova", header=3)
ind = ind[pd.to_numeric(ind["№"], errors="coerce").notna()]          # faqat ko'rsatkich qatorlari
ind["Mahalla qiymati"] = pd.to_numeric(ind["Mahalla qiymati"], errors="coerce")
ind["Tuman o'rtachasi"] = pd.to_numeric(ind["Tuman o'rtachasi"], errors="coerce")
full = ind["Mahalla qiymati"].notna().mean() * 100
say(f"3-ilova: {ind['Mahalla qiymati'].notna().sum()} / {len(ind)} ko'rsatkich to'ldirilgan, to'liqlik {full:.0f}%")
cmp_ = ind.dropna(subset=["Mahalla qiymati", "Tuman o'rtachasi"]).copy()
if len(cmp_):
    cmp_["Nisbiy farq, %"] = (cmp_["Mahalla qiymati"] - cmp_["Tuman o'rtachasi"]) / cmp_["Tuman o'rtachasi"] * 100
    say(cmp_[["Ko'rsatkich", "Mahalla qiymati", "Tuman o'rtachasi", "Nisbiy farq, %"]].round(1).to_string(index=False))
    plt.figure(figsize=(9, 0.5 * len(cmp_) + 1.5))
    plt.barh(cmp_["Ko'rsatkich"], cmp_["Nisbiy farq, %"], color=[("#ef4444" if v > 0 else COL) for v in cmp_["Nisbiy farq, %"]])
    plt.axvline(0, color="#333"); plt.xlabel("Tuman o'rtachasiga nisbatan farq, %"); plt.title("Mahalla va tuman ko'rsatkichlari")
    save("01_tuman_bilan_solishtirish.png", "mahalla ko'rsatkichlarining tuman o'rtachasidan farqi")
else:
    say("Tuman o'rtachasi bilan solishtirish uchun ma'lumot hali yo'q")

# %% [markdown]
# ## 2. Tadbirkorlik raqamlashuvi (5-ilova)

# %%
biz = pd.read_excel(XLSX, sheet_name="5-ilova Tadbirkorlar", header=3).iloc[:15]
bcols = ["B1", "B2", "B3", "B4", "B5"]
biz[bcols] = biz[bcols].apply(pd.to_numeric, errors="coerce")
biz = biz.dropna(subset=bcols, how="all")
if len(biz):
    level = biz[bcols].sum().sum() / (len(biz) * 5) * 100
    say(f"Tadbirkorlar: {len(biz)} ta, raqamlashuv darajasi {level:.1f}%")
    names = {"B1": "Onlayn to'lov", "B2": "Telegram / ijtimoiy tarmoq", "B3": "Onlayn xaritada", "B4": "Onlayn buyurtma", "B5": "B5 belgi"}
    share = (biz[bcols].mean() * 100).rename(index=names)
    plt.figure(figsize=(8, 4)); share.plot.bar(color=COL, rot=20); plt.ylabel("Subyektlar ulushi, %")
    plt.title(f"Tadbirkorlarda raqamlashuv belgilari (n = {len(biz)})")
    save("02_tadbirkorlar_raqamlashuvi.png", f"raqamlashuv darajasi {level:.1f}%")
else:
    say("5-ilova hali to'ldirilmagan")

# %% [markdown]
# ## 3. Aholi so'rovi (6-ilova, Google Forms CSV)

# %%
files = sorted((KOD / "data" / "sorov").glob("*.csv")) if (KOD / "data" / "sorov").exists() else []
if files:
    sv = pd.read_csv(files[-1])
    sv = sv.drop(columns=[c for c in sv.columns if "timestamp" in c.lower() or "vaqt" in c.lower() or "email" in c.lower()], errors="ignore")
    say(f"So'rov: {len(sv)} nafar respondent, {sv.shape[1]} savol ({files[-1].name})")
    n = 3
    for c in sv.columns:
        vals = sv[c].dropna().astype(str)
        if vals.str.len().mean() > 60 or vals.nunique() > 12:
            continue                                       # ochiq javoblar — qo'lda umumlashtiriladi
        multi = vals.str.contains(", ").any()
        cnt = (vals.str.split(", ").explode() if multi else vals).value_counts()
        share = cnt / len(sv) * 100
        plt.figure(figsize=(8, 0.45 * len(share) + 1.4)); share.sort_values().plot.barh(color=COL)
        plt.xlabel("Respondentlar ulushi, %"); plt.title(c[:80] + (" (bir nechta javob)" if multi else ""))
        save(f"{n:02d}_sorov_{n - 2}.png", f"{c[:60]} — eng ko'p: {share.idxmax()} ({share.max():.0f}%)"); n += 1
else:
    say("So'rov javoblari hali yo'q: Google Forms CSV faylini Kod/data/sorov/ papkasiga qo'ying")

# %% [markdown]
# ## 4. Cheklovlar reytingi va raqamli yetuklik (7-ilova)

# %%
cl = pd.read_excel(XLSX, sheet_name="7-ilova Cheklovlar", header=3).iloc[:6]
cl["Reyting"] = pd.to_numeric(cl["Ta'sir kuchi (1–5)"], errors="coerce") * pd.to_numeric(cl["Bartaraf etish imkoniyati (1–5)"], errors="coerce")
cl = cl.dropna(subset=["Reyting"])
if len(cl):
    cl = cl.sort_values("Reyting")
    plt.figure(figsize=(9, 4)); plt.barh(cl["Cheklov (taklif)"].str.slice(0, 60), cl["Reyting"], color=COL)
    plt.xlabel("Reyting bali (1–25)"); plt.title("Rivojlanish cheklovlari reytingi")
    save("10_cheklovlar_reytingi.png", f"eng yuqori: {cl.iloc[-1]['Cheklov (taklif)']} ({int(cl.iloc[-1]['Reyting'])})")
else:
    say("Cheklovlarga ball hali qo'yilmagan (hokim yordamchisi bilan kelishiladi)")

# %%
(KOD / "results").mkdir(exist_ok=True)
(KOD / "results" / "tahlil_natijalari.txt").write_text("\n".join(LOG), encoding="utf-8")
print("Tayyor.")
