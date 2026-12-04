"""6-ilova asosidagi aholi so'rovnomasi (+ loyiha uchun 3 ta savol) — Google Forms'ga ko'chirish uchun Word fayl.
Ishga tushirish: python 2_tahlil/sorovnoma_yasash.py
"""
from pathlib import Path

from docx import Document
from docx.shared import Pt

OUT = Path(__file__).resolve().parents[2] / "Hujjat" / "Sorovnoma_Google_Forms_uchun.docx"
INTRO = ("Assalomu alaykum! Men Toshkent davlat iqtisodiyot universiteti talabasiman, mahallangizda amaliyot o'tamoqdaman. "
         "So'rovnoma anonim: ismingiz va manzilingiz so'ralmaydi. Javoblaringiz faqat umumlashtirilgan holda, mahalla faoliyatini "
         "yaxshilash uchun ishlatiladi. Ishtirok ixtiyoriy.")
Q = [
    ("Yoshingiz", "bitta javob", ["18–29", "30–44", "45–59", "60 va undan katta"]),
    ("Jinsingiz", "bitta javob", ["Erkak", "Ayol"]),
    ("Hozir nima bilan bandsiz?", "bitta javob", ["Doimiy ishdaman", "Vaqtinchalik ishdaman", "O'z biznesim bor", "Ish qidiryapman", "O'qiyman", "Nafaqadaman", "Uy bekasiman"]),
    ("Xonadoningizda yuqori tezlikdagi internet bormi?", "bitta javob", ["Ha", "Faqat mobil internet", "Yo'q"]),
    ("Oxirgi 12 oyda qaysilaridan foydalandingiz?", "bir nechta javob", ["Raqamli to'lovlar (Click, Payme va boshqalar)", "my.gov.uz orqali davlat xizmatlari", "Onlayn xarid", "Hech biri"]),
    ("Kompyuter yoki smartfonda ishlash darajangiz", "bitta javob", ["Yaxshi", "O'rta", "Boshlang'ich", "Ishlay olmayman"]),
    ("Qaysi kasb yoki mahoratni bilasiz?", "bir nechta javob", ["Pazandachilik", "Hunarmandchilik", "Chet tili", "Haydovchilik", "Kompyuter va IT", "Boshqa"]),
    ("Masofaviy (onlayn) ish yoki IT-kasbni o'rganishga qiziqasizmi?", "bitta javob", ["Ha", "Balki", "Yo'q"]),
    ("Ish topishga yoki daromadni oshirishga nima xalal beradi?", "bir nechta javob", ["Bilim yetishmaydi", "Mablag' yo'q", "Ish o'rinlari haqida ma'lumot yo'q", "Til bilmayman", "Boshqa"]),
    ("Mahallada qaysi xizmatlar yetishmaydi? (3 tagacha)", "qisqa matn", []),
    ("Mahalla bilan qaysi yo'l orqali bog'lanish siz uchun qulay?", "bitta javob", ["Shaxsan", "Telefon", "Telegram", "Boshqa"]),
    ("Mahallaning eng asosiy muammosi nima deb hisoblaysiz?", "qisqa matn", []),
    ("[Loyiha] Oilangizga qaysi yordam ko'proq kerak bo'lardi?", "bitta javob", ["Ish topish", "Kasb o'rganish", "Tadbirkorlik yoki kredit", "Tomorqadan samarali foydalanish", "Moddiy yordam", "Hozircha kerak emas"]),
    ("[Loyiha] Oilangiz haqidagi ma'lumotlar (daromad, ish) maxfiy saqlanishi siz uchun qanchalik muhim?", "bitta javob", ["Juda muhim", "O'rtacha", "Muhim emas"]),
    ("[Loyiha] Mahalla yordamga muhtoj oilalarni aniqlash uchun ma'lumotlarni kompyuterda tahlil qilishiga qanday qaraysiz?", "bitta javob",
     ["Ijobiy", "Ismim oshkor bo'lmasa — ijobiy", "Salbiy", "Bilmayman"]),
]
d = Document()
d.styles["Normal"].font.name = "Times New Roman"; d.styles["Normal"].font.size = Pt(12)
d.add_heading("Aholi so'rovnomasi — \"Namuna\" MFY (6-ilova)", 1)
d.add_paragraph("Google Forms'da yangi forma oching va savollarni shu tartibda kiriting. \"Bitta javob\" — Multiple choice, "
                "\"bir nechta javob\" — Checkboxes, \"qisqa matn\" — Short answer. Email yig'ishni O'CHIRING (anonim). "
                "Kamida 30 nafar javob yig'ing, so'ng \"Javoblar\" → \"Google Sheets'ga yuklash\" → CSV qilib yuklab, "
                "Kod/data/sorov/ papkasiga qo'ying.").italic = True
d.add_heading("Kirish matni", 2); d.add_paragraph(INTRO)
for i, (q, t, opts) in enumerate(Q, 1):
    p = d.add_paragraph(); p.add_run(f"{i}. {q} ").bold = True; p.add_run(f"({t})").italic = True
    for o in opts:
        d.add_paragraph(o, style="List Bullet")
d.add_paragraph("Rahmat!")
d.save(OUT)
print("Saqlandi:", OUT)
