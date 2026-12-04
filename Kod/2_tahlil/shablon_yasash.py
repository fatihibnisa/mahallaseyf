"""Amaliyot ma'lumotlari uchun Excel shablon (3-, 5-, 7-, 8-, 10-ilovalar). Formulalar o'zi hisoblaydi.
Ma'lum bo'lgan javoblar oldindan yozilgan; bo'sh kataklarni talaba mahalladan olgan HAQIQIY ma'lumot bilan to'ldiradi.
Ma'lumot berilmasa: "ma'lumot olinmadi" deb yoziladi (taxminiy raqam yozilmaydi).
Ishga tushirish: python 2_tahlil/shablon_yasash.py
"""
from pathlib import Path

import xlsxwriter

OUT = Path(__file__).resolve().parents[2] / "Hujjat" / "Namuna_MFY_amaliyot_malumotlari.xlsx"
wb = xlsxwriter.Workbook(str(OUT))
H = wb.add_format({"bold": True, "bg_color": "#0f766e", "font_color": "white", "border": 1, "text_wrap": True, "valign": "vcenter"})
T = wb.add_format({"bold": True, "font_size": 14, "font_color": "#0f766e"})
B = wb.add_format({"border": 1, "text_wrap": True, "valign": "top"})
K = wb.add_format({"border": 1, "bg_color": "#fff8e1", "text_wrap": True, "valign": "top"})          # to'ldiriladi
D = wb.add_format({"border": 1, "bg_color": "#e6f7f5", "text_wrap": True, "valign": "top"})          # ma'lum
F = wb.add_format({"border": 1, "bg_color": "#eef2ff", "num_format": "0.0", "bold": True})           # formula
N = wb.add_format({"italic": True, "font_color": "#666666", "text_wrap": True})


def sheet(name, title, note, widths):
    ws = wb.add_worksheet(name)
    ws.write(0, 0, title, T); ws.write(1, 0, note, N)
    for i, w in enumerate(widths):
        ws.set_column(i, i, w)
    return ws


# 0. Umumiy ma'lumotlar
ws = sheet("Umumiy", "Amaliyot haqida umumiy ma'lumotlar", "Yashil — ma'lum (ma'lumotnoma va suhbatdan). Sariq — to'ldirilishi kerak.", [42, 60])
rows = [("Talaba", "[talaba]", D), ("Ta'lim yo'nalishi", "60612200 – Ma'lumotlar ilmi (Data Science)", D),
        ("Guruh", "[guruh]", D), ("Amaliyot joyi", "\"Namuna\" mahalla fuqarolar yig'ini, [tuman]", D),
        ("Manzil", "[manzil]", D), ("Amaliyot muddati", "2026-yil 16-noyabr – 25-dekabr", D),
        ("Universitetdan tayinlangan rahbar", "[universitet rahbari]", D),
        ("Amaliyot o'tash joyidan tayinlangan rahbar", "[hokim yordamchisi] – hokim yordamchisi", D),
        ("MFY raisi", "[MFY raisi]", D),
        ("Loyiha ishi mavzusi", "\"Namuna\" mahallasi xonadonlar ro'yxatini maxfiylikni saqlagan holda tahlil qilish va bandlik, kambag'allikdan chiqarish hamda daromadni oshirish bo'yicha tavsiyalar beruvchi MahallaSeyf tizimi", D)]
ws.write_row(3, 0, ["Ko'rsatkich", "Qiymat"], H)
for i, (a, b, f) in enumerate(rows, 4):
    ws.write(i, 0, a, B); ws.write(i, 1, b, f)

# 1. Hokim yordamchisi bilan suhbat
ws = sheet("Hokim yordamchisi", "Hokim yordamchisidan olinadigan ma'lumotlar (faqat umumiy sonlar)",
           "Shaxsiy ro'yxatlar ko'chirilmaydi. Raqam berilmasa: \"ma'lumot olinmadi\".", [5, 70, 45, 30])
ws.write_row(3, 0, ["№", "Savol", "Javob", "Izoh / sana"], H)
qs = [("Mahallada qaysi daftar va ro'yxatlar yuritiladi, qanday shaklda?", "Elektron, \"Onlayn mahalla\" platformasida", D),
      ("Bitta oylik hisobot / ro'yxat tahlilini qo'lda tayyorlash vaqti, daqiqa", "30–40", D),
      ("Shunday hisobot oyiga necha marta tayyorlanadi?", "", K),
      ("Mahallaning eng dolzarb muammolari", "bandlikni ta'minlash; kambag'allikdan chiqarish; daromadlarni oshirish", D),
      ("Yuqori tezlikdagi internetga ulangan xonadonlar, %", "40", D),
      ("Mahalla Telegram-kanali obunachilari soni", "", K),
      ("Oyiga tushadigan murojaatlar soni", "", K),
      ("\"Onlayn mahalla\" eksport faylidagi ustun nomlari (faqat sarlavhalar)", "", K)]
for i, (q, a, f) in enumerate(qs, 4):
    ws.write(i, 0, i - 3, B); ws.write(i, 1, q, B); ws.write(i, 2, a, f); ws.write(i, 3, "", K)

# 2. 3-ilova
ws = sheet("3-ilova", "3-ilova. Mahallaning ijtimoiy-iqtisodiy va raqamli ko'rsatkichlari",
           "Nisbiy farq (%) = (Mahalla – Tuman o'rtachasi) ÷ Tuman o'rtachasi × 100 — o'zi hisoblanadi.", [5, 58, 16, 16, 14, 30])
ws.write_row(3, 0, ["№", "Ko'rsatkich", "Mahalla qiymati", "Tuman o'rtachasi", "Nisbiy farq, %", "Manbasi"], H)
ind = ["Hudud maydoni, gektar", "Aholi soni, kishi", "Xonadonlar soni", "Oilalar soni", "30 yoshgacha bo'lgan yoshlar soni",
       "Pensiya yoshidagi aholi soni", "Ishsiz deb hisobga olinganlar soni", "Shundan: yoshlar va xotin-qizlar", "Xorijda mehnat faoliyatidagilar soni",
       "Kam ta'minlangan oilalar soni", "Tadbirkorlik subyektlari soni", "Ijtimoiy obyektlar soni", "Bo'sh yer uchastkalari, gektar",
       "Foydalanilmayotgan binolar, kv.m", "Ichimlik suvi va tabiiy gaz bilan ta'minlanganlik, %", "Eng yaqin bekatgacha masofa, km",
       "Yuqori tezlikdagi internetga ulangan xonadonlar, %", "Mahalla Telegram-kanali obunachilari", "Elektron shaklda yuritiladigan hisob-daftarlar ulushi, %",
       "Oyiga tushadigan murojaatlar soni",
       "[Loyiha] \"Temir daftar\"dagi oilalar soni", "[Loyiha] \"Ayollar daftari\"dagi shaxslar soni", "[Loyiha] \"Yoshlar daftari\"dagi shaxslar soni",
       "[Loyiha] Ish bilan ta'minlash yordami olganlar (oxirgi 12 oy)", "[Loyiha] Moddiy yordam / subsidiya olganlar", "[Loyiha] Kredit olganlar",
       "[Loyiha] Kasbga o'qitilganlar"]
known = {"Yuqori tezlikdagi internetga ulangan xonadonlar, %": (40, "Hokim yordamchisi")}
for i, name in enumerate(ind, 4):
    v, src = known.get(name, ("", ""))
    ws.write(i, 0, i - 3, B); ws.write(i, 1, name, B); ws.write(i, 2, v, D if v != "" else K); ws.write(i, 3, "", K)
    ws.write_formula(i, 4, f'=IF(AND(ISNUMBER(C{i + 1}),ISNUMBER(D{i + 1}),D{i + 1}<>0),(C{i + 1}-D{i + 1})/D{i + 1}*100,"")', F)
    ws.write(i, 5, src, D if src else K)
r = 4 + len(ind) + 1
ws.write(r, 1, "Ma'lumotlar to'liqligi, % (mahalla ustuni)", B)
ws.write_formula(r, 2, f'=COUNTA(C5:C{4 + len(ind)})/{len(ind)}*100', F)

# 3. 5-ilova
ws = sheet("5-ilova Tadbirkorlar", "5-ilova. Tadbirkorlik subyektlari va raqamlashuv darajasi",
           "B1 onlayn to'lov · B2 Telegram/ijtimoiy tarmoq · B3 onlayn xaritada · B4 onlayn buyurtma/yetkazish · B5 qo'llanmadagi 5-belgi. 1 = bor, 0 = yo'q.",
           [5, 28, 22, 10, 6, 6, 6, 6, 6, 12, 22])
ws.write_row(3, 0, ["№", "Subyekt turi (nomi shart emas)", "Faoliyat turi", "Ishchilar", "B1", "B2", "B3", "B4", "B5", "Belgilar", "Ko'cha / joylashuv"], H)
for i in range(4, 19):
    ws.write(i, 0, i - 3, B)
    for c in (1, 2, 3, 4, 5, 6, 7, 8, 10):
        ws.write(i, c, "", K)
    ws.write_formula(i, 9, f"=IF(COUNT(E{i + 1}:I{i + 1})=0,\"\",SUM(E{i + 1}:I{i + 1}))", F)
ws.write(20, 1, "Belgilar yig'indisi", B); ws.write_formula(20, 9, "=SUM(J5:J19)", F)
ws.write(21, 1, "Subyektlar soni", B); ws.write_formula(21, 9, "=COUNT(J5:J19)", F)
ws.write(22, 1, "Raqamlashuv darajasi, %", B); ws.write_formula(22, 9, '=IF(J22=0,"",J21/(J22*5)*100)', F)

# 4. 7-ilova
ws = sheet("7-ilova Cheklovlar", "7-ilova. A qism — cheklovlar reytingi; B qism — raqamli yetuklik indeksi",
           "Talaba taklif qilgan cheklovlar. Ballarni hokim yordamchisi bilan KELISHIB qo'ying (sariq ustunlar). Reyting = Ta'sir × Bartaraf etish.",
           [5, 52, 20, 12, 14, 12, 40])
ws.write_row(3, 0, ["№", "Cheklov (taklif)", "Guruhi", "Ta'sir kuchi (1–5)", "Bartaraf etish imkoniyati (1–5)", "Reyting bali", "Asoslovchi ma'lumot"], H)
ch = [("Ro'yxatlar elektron, lekin eksportdan keyin tahlil qo'lda bajariladi (30–40 daq)", "Ma'lumotlar", "Hokim yordamchisi bilan suhbat"),
      ("Shaxsga doir ma'lumotlar tufayli ro'yxatni tahlil uchun ulashib bo'lmaydi", "Ma'lumotlar / institutsional", "O'RQ-547, uslubiy qo'llanma"),
      ("Mehnatga layoqatli aholi orasida ishsizlik", "Ijtimoiy-demografik", "3-ilova: ishsizlar soni"),
      ("Kam ta'minlangan oilalar daromadi past", "Moliyaviy", "3-ilova: kam ta'minlangan oilalar"),
      ("Yuqori tezlikdagi internet qamrovi 40%", "Raqamli", "Hokim yordamchisi: 40%"),
      ("Tadbirkorlarning raqamli vositalardan foydalanishi", "Raqamli", "5-ilova: raqamlashuv darajasi")]
for i, (a, g, s) in enumerate(ch, 4):
    ws.write(i, 0, i - 3, B); ws.write(i, 1, a, B); ws.write(i, 2, g, B); ws.write(i, 3, "", K); ws.write(i, 4, "", K)
    ws.write_formula(i, 5, f'=IF(AND(ISNUMBER(D{i + 1}),ISNUMBER(E{i + 1})),D{i + 1}*E{i + 1},"")', F); ws.write(i, 6, s, B)
r = 12
ws.write(r, 0, "B qism. Raqamli yetuklik indeksi", T)
ws.write_row(r + 1, 0, ["№", "Mezon", "Vazni", "Ko'rsatkich, %", "Ball (1–5)", "Ball × vazn", "Manba"], H)
mz = [("Yuqori tezlikdagi internetdan foydalanadigan xonadonlar", 0.20, 40, "Hokim yordamchisi"),
      ("Raqamli to'lovlardan foydalanadigan aholi (so'rov)", 0.15, "", "6-ilova, 5-savol"),
      ("Elektron davlat xizmatlaridan foydalangan aholi (so'rov)", 0.15, "", "6-ilova, 5-savol"),
      ("Smartfon / kompyuterda \"yaxshi\" yoki \"o'rta\" ishlaydiganlar (so'rov)", 0.20, "", "6-ilova, 6-savol"),
      ("Tadbirkorlikning raqamlashuv darajasi", 0.15, "", "5-ilova"),
      ("Elektron shaklda yuritiladigan hisob-daftarlar", 0.15, "", "Hokim yordamchisi (\"Onlayn mahalla\")")]
for j, (a, w, v, s) in enumerate(mz):
    i = r + 2 + j
    ws.write(i, 0, j + 1, B); ws.write(i, 1, a, B); ws.write(i, 2, w, B); ws.write(i, 3, v, D if v != "" else K)
    ws.write_formula(i, 4, f'=IF(ISNUMBER(D{i + 1}),IF(D{i + 1}<20,1,IF(D{i + 1}<40,2,IF(D{i + 1}<60,3,IF(D{i + 1}<80,4,5)))),"")', F)
    ws.write_formula(i, 5, f'=IF(ISNUMBER(E{i + 1}),E{i + 1}*C{i + 1},"")', F); ws.write(i, 6, s, B)
i = r + 2 + len(mz)
ws.write(i, 1, "Raqamli yetuklik indeksi = Σ(ball × vazn) ÷ 5 × 100", B)
ws.write_formula(i, 5, f'=IF(COUNT(E{r + 3}:E{i})=6,SUM(F{r + 3}:F{i})/5*100,"barcha mezonlar to\'ldirilmagan")', F)
ws.write(i + 1, 1, "Daraja: 80–100 juda yuqori · 60–79 yuqori · 40–59 o'rta · 0–39 past", N)

# 5. 8-ilova
ws = sheet("8-ilova Kartochka", "8-ilova. Raqamli yechim kartochkasi", "Sinov qismlari 7-haftada tizimning \"Sinov rejimi\" natijasidan olinadi.", [48, 80])
card = [("Mahalla nomi va tumani", "\"Namuna\" MFY", D), ("Raqamli yechim nomi", "MahallaSeyf", D),
        ("Yechim turi", "Dashbord, tavsiya tizimi, maxfiylikni ta'minlash vositasi", D),
        ("Hal etiladigan muammo", "Ro'yxatlar elektron, ammo tahlili qo'lda (30–40 daq) va shaxsiy ma'lumot tufayli ulashib bo'lmaydi", D),
        ("Foydalanuvchi", "Hokim yordamchisi; mahalla yettiligi", D),
        ("Ma'lumot", "\"Onlayn mahalla\" platformasidan eksport qilingan xonadonlar ro'yxati (faqat hokim yordamchisi kompyuterida)", D),
        ("Qaror", "Bandlik, kambag'allikdan chiqarish, daromadni oshirish bo'yicha ustuvor oilalarni aniqlash; qarorni xodim qabul qiladi", D),
        ("Usul va texnologiyalar", "Python, pandas, FastAPI; qoidaga asoslangan izohli ball; k-anonimlik; Gauss kopulasi (sintetik nusxa); HTML/JS", D),
        ("Sinov holatlari soni va aniqlik", "", K), ("Foydalanuvchilar fikri", "", K), ("Samarasi (oylik vaqt tejami)", "", K),
        ("Joriy etish sharoiti va xarajat", "Mavjud kompyuter; internet talab qilinmaydi; dasturiy ta'minot bepul", D),
        ("Kim qo'llab-quvvatlaydi", "", K), ("Xavflar va cheklovlar", "Qoidalar noto'g'ri sozlanishi; eksport ustunlari o'zgarishi; shaxsiy ma'lumot sizib chiqishi — lokal ishlash, psevdonim, k-anonimlik", D),
        ("Foydalanuvchining roziligi va fikri", "", K)]
ws.write_row(3, 0, ["Savol", "Javob"], H)
for i, (a, b, f) in enumerate(card, 4):
    ws.write(i, 0, a, B); ws.write(i, 1, b, f)
ws.write(4 + len(card) + 1, 0, "Oylik vaqt tejami (soat) = (Oldingi vaqt – Yechim bilan vaqt) × Oyiga ishlar soni ÷ 60", N)

# 6. 10-ilova
ws = sheet("10-ilova Etika", "10-ilova. Etika va ma'lumotlar xavfsizligi nazorat varag'i", "Ha / Yo'q bilan to'ldiriladi.", [5, 90, 10])
ws.write_row(3, 0, ["№", "Savol", "Ha / Yo'q"], H)
et = ["So'rov va suhbat ishtirokchilari maqsad haqida xabardor qilindi va rozilik olindi",
      "Datasetdan ism, telefon, manzil va boshqa shaxsni aniqlovchi ustunlar olib tashlandi",
      "Shaxsga doir ma'lumotlar tashqi sun'iy intellekt xizmatlariga va ochiq repozitoriylarga yuklanmadi",
      "Soliq va bank ma'lumotlari faqat umumlashtirilgan holda foydalanildi",
      "Model natijalari aholi guruhlari kesimida tekshirildi, kamsituvchi natija aniqlanmadi",
      "Model alohida fuqaro haqida avtomatik qaror qabul qilmaydi, yakuniy qarorni mas'ul shaxs qabul qiladi",
      "Model va tahlilning cheklovlari loyiha ishida ochiq ko'rsatildi",
      "Generativ sun'iy intellekt vositalaridan foydalanilgan qismlar ko'rsatildi",
      "Amaliyot yakunida shaxsga doir birlamchi ma'lumotlar o'chirildi"]
for i, q in enumerate(et, 4):
    ws.write(i, 0, i - 3, B); ws.write(i, 1, q, B); ws.write(i, 2, "", K)
wb.close()
print("Saqlandi:", OUT)
