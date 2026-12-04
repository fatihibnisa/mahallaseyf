"""SINOV uchun namunaviy xonadonlar ro'yxati (SINTETIK: haqiqiy shaxslar emas!).
Faqat MahallaSeyf dasturini ishlab chiqish va sinash uchun. Loyiha ishida natija sifatida ishlatilmaydi.
Ustunlar "Onlayn mahalla" eksportiga o'xshatib taxminan olingan; haqiqiy eksport ustunlari boshqacha bo'lsa,
dastur ularni o'zi taniydi yoki foydalanuvchi moslaydi.
Ishga tushirish (Kod papkasidan): python 1_namuna/namuna_yasash.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data"
RNG = np.random.default_rng(2026)
N = 600

ISM_E = ["Aziz", "Bobur", "Dilshod", "Jasur", "Sardor", "Otabek", "Rustam", "Sherzod", "Ulug'bek", "Farrux", "Akmal", "Nodir"]
ISM_A = ["Dilnoza", "Gulnora", "Malika", "Nilufar", "Shahnoza", "Zarina", "Madina", "Feruza", "Mohira", "Sevara", "Nargiza", "Kamola"]
FAM = ["Karimov", "Rahimov", "Toshmatov", "Yusupov", "Ergashev", "Qodirov", "Saidov", "Xolmatov", "Nazarov", "Aliyev", "Mirzayev", "Usmonov"]
KOCHA = ["Namuna", "Bog'ishamol", "Navro'z", "Yangiobod", "Gulzor", "Mustaqillik", "Bunyodkor", "Do'stlik"]


def row(i):
    ayol = RNG.random() < 0.38
    fam = RNG.choice(FAM) + ("a" if ayol else "")
    yosh = int(np.clip(RNG.normal(46, 14), 19, 88))
    azo = int(np.clip(RNG.poisson(4.2) + 1, 1, 11))
    bola = int(min(azo - 1, RNG.binomial(azo, 0.38)))
    pens = int(min(azo - bola, (yosh >= 60) + RNG.binomial(1, 0.25)))
    nogiron = int(RNG.random() < 0.09) + int(RNG.random() < 0.02)
    layoqatli = max(azo - bola - pens, 0)
    ishsiz = int(min(layoqatli, RNG.binomial(layoqatli, 0.18)))
    ishlaydi = layoqatli - ishsiz
    talim = RNG.choice(["umumiy o'rta", "o'rta maxsus", "oliy"], p=[0.45, 0.38, 0.17])
    manba = RNG.choice(["ish haqi", "pensiya", "mavsumiy ish", "xorijda ishlash", "tomorqa", "nafaqa"], p=[0.42, 0.15, 0.15, 0.13, 0.07, 0.08])
    baza = 1_600_000 * ishlaydi * (1.4 if talim == "oliy" else 1.0) + 1_100_000 * pens + (2_500_000 if manba == "xorijda ishlash" else 0)
    daromad = int(max(0, RNG.normal(baza, baza * 0.3 + 200_000)) // 10_000 * 10_000)
    kishi = daromad / azo
    daftar = "Temir daftar" if kishi < 600_000 and RNG.random() < 0.8 else (
        "Yoshlar daftari" if yosh < 30 and ishsiz and RNG.random() < 0.7 else ("Ayollar daftari" if ayol and kishi < 900_000 and RNG.random() < 0.5 else "yo'q"))
    yordam = "yo'q" if daftar == "yo'q" else RNG.choice(["yo'q", "moddiy yordam", "subsidiya", "kredit", "kasbga o'qitish", "ish o'rni"], p=[0.35, 0.2, 0.15, 0.1, 0.1, 0.1])
    return {
        "F.I.Sh.": f"{fam} {RNG.choice(ISM_A if ayol else ISM_E)}",
        "JSHSHIR": "0000" + str(RNG.integers(10**9, 10**10)),
        "Telefon": f"+998 00 {RNG.integers(100, 1000)} {RNG.integers(10, 100)} {RNG.integers(10, 100)}",
        "Ko'cha": RNG.choice(KOCHA), "Uy raqami": int(RNG.integers(1, 400)),
        "Tug'ilgan yil": 2026 - yosh, "Jinsi": "ayol" if ayol else "erkak",
        "Oila a'zolari": azo, "Bolalar soni": bola, "Pensionerlar": pens, "Nogironligi borlar": nogiron,
        "Mehnatga layoqatli": layoqatli, "Ishlayotganlar": ishlaydi, "Ishsizlar": ishsiz,
        "Oylik daromad (so'm)": daromad, "Daromad manbai": manba, "Ma'lumoti": talim,
        "Uy-joy holati": RNG.choice(["o'z uyi", "ijarada", "qoniqarsiz"], p=[0.8, 0.12, 0.08]),
        "Tomorqa (sotix)": int(np.clip(RNG.normal(3, 2.5), 0, 15)), "Daftar": daftar, "Olgan yordam": yordam,
    }


df = pd.DataFrame([row(i) for i in range(N)])
OUT.mkdir(exist_ok=True)
f = OUT / "SINOV_namuna_xonadonlar_SINTETIK.xlsx"
with pd.ExcelWriter(f) as w:
    df.to_excel(w, index=False, sheet_name="Xonadonlar")
    pd.DataFrame({"DIQQAT": ["Bu fayl SINTETIK: ismlar, JSHSHIR va telefonlar tasodifiy yaratilgan, haqiqiy shaxslarga tegishli emas.",
                             "Faqat MahallaSeyf dasturini sinash uchun. Loyiha ishida natija sifatida ishlatilmaydi."]}).to_excel(w, index=False, sheet_name="DIQQAT")
print(f, df.shape)
print(df["Daftar"].value_counts().to_dict())
