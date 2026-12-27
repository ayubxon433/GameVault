GAMEVAULT - Flask gaming download catalog + login/register

O‘RNATISH VA ISHGA TUSHIRISH
1. Python 3.9 yoki undan yangi versiyasini o‘rnating.
2. Terminal/CMD orqali loyiha papkasiga kiring.
3. Kutubxonani o‘rnating: python -m pip install flask
4. Dasturni ishga tushiring: python app.py
5. Brauzerda http://127.0.0.1:5000 manzilini oching.
6. Birinchi marta /register sahifasida login va parol yarating.

LOGIN TIZIMI
- Ro‘yxatdan o‘tish: /register
- Kirish: /login
- Chiqish: Logout tugmasi (POST orqali)
- Kirish sessiyasi 7 kun amal qiladi. 7 kun tugagach qayta login qilish kerak.
- Foydalanuvchi akkaunti SQLite bazasida gamevault.db faylida saqlanadi.
- Parollar ochiq matnda emas, xavfsiz hash ko‘rinishida saqlanadi.

FAYLLAR
app.py, templates/, static/style.css. gamevault.db birinchi ishga tushganda avtomatik yaratiladi.

YANGI KARTOCHKA QO‘SHISH
app.py ichidagi ITEMS ro‘yxatiga yangi dictionary qo‘shing. slug takrorlanmasin. category qiymatini CATEGORIES ro‘yxatidagi nomlardan tanlang. url maydoniga faqat rasmiy yoki ishonchli qonuniy manba kiriting.

XAVFSIZLIK
- Ishlab chiqarish serveriga joylashdan oldin SECRET_KEY muhit o‘zgaruvchisini kuchli tasodifiy qiymat bilan belgilang.
- Debug rejimini production serverda yoqmang.
- Pulli o‘yinlarning noqonuniy crack nusxalarini tarqatmang.
- Mods va trainerlarni faqat mos o‘yin versiyasi va single-player/offline rejimida ishlating.
