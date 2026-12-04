# MahallaSeyf — mahalla ma'lumotlarini maxfiy tahlil qilish

Xonadonlar ro'yxati internetga chiqmasdan tahlil qilinadi: shaxsiy ma'lumotlar olib tashlanadi, qayta identifikatsiya xavfi (k-anonimlik) o'lchanadi, bandlik, kambag'allik va daromad bo'yicha izohli tavsiyalar beriladi. Ko'chalar xaritasi, simulyator, ish rejasi va oylik hisobot.

![Umumiy ko'rinish](screenshots/01.png)

![Ko'chalar issiqlik xaritasi](screenshots/02.png)

![Oila kartasi](screenshots/03.png)

## Natijalar
Skrinshotlar va namuna fayl **to'liq sintetik**: haqiqiy mahalla yoki shaxslar emas. Tavsiyalar qoidalarga asoslangan va faqat maslahat xarakterida.

## Ishga tushirish
Python 3.10+ kerak.

- Windows: `Visual/SAYTNI_OCHISH.bat` faylini ikki marta bosing (birinchi marta kutubxonalar o'rnatiladi).
- Yoki qo'lda:

```bash
pip install -r Kod/requirements.txt
cd Kod/4_interfeys
uvicorn app:app --port 8005
```

Brauzerda: http://127.0.0.1:8005

## Ma'lumotlar
Repoda haqiqiy ma'lumot yo'q. `Kod/data/SINOV_namuna_xonadonlar_SINTETIK.xlsx` — sinov uchun yaratilgan (`Kod/1_namuna/namuna_yasash.py`).

> Haqiqiy ro'yxatlarni GitHub yoki boshqa ochiq joylarga yuklamang.
