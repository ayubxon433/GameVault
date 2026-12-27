from datetime import timedelta
from functools import wraps
import os
import sqlite3
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY"),
    PERMANENT_SESSION_LIFETIME=timedelta(days=7),   
    SESSION_REFRESH_EACH_REQUEST=False,
)

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "gamevault.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL COLLATE NOCASE UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Saytga kirish uchun avval login qiling.", "info")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


# Yangi material qo‘shish uchun ITEMS ro‘yxatiga obyekt qo‘shing.
ITEMS = [
 {"slug":"the-finals","name":"THE FINALS","category":"Bepul o‘yinlar","kind":"game","price":"Bepul","platform":"PC, PlayStation, Xbox","icon":"bi-crosshair","theme":"lime","tag":"Free to Play","desc":"Vayron qilinadigan arenalarda jamoaviy janglarga asoslangan bepul shooter.","about":"THE FINALS bepul o‘ynaladi. Platformangizni rasmiy saytdan tanlang.","features":["Jamoaviy multiplayer","Tezkor arena janglari","Rasmiy platformalarda mavjud"],"requirements":"Tizim talablarini rasmiy sahifadan tekshiring.","url":"https://www.reachthefinals.com/","source":"Rasmiy sayt"},
 {"slug":"warframe","name":"Warframe","category":"Bepul o‘yinlar","kind":"game","price":"Bepul","platform":"PC, PlayStation, Xbox, Switch","icon":"bi-stars","theme":"blue","tag":"Free to Play","desc":"Kosmik ninjolar, kooperativ missiyalar va katta olamga ega action o‘yin.","about":"Warframe bepul. Qurilmangizga mos versiyani rasmiy saytdan yuklang.","features":["Kooperativ missiyalar","Ko‘plab personajlar","Doimiy yangilanishlar"],"requirements":"Talablarni rasmiy saytdan tekshiring.","url":"https://www.warframe.com/download","source":"Rasmiy yuklab olish"},
 {"slug":"dota-2","name":"Dota 2","category":"Bepul o‘yinlar","kind":"game","price":"Bepul","platform":"Windows, macOS, Linux","icon":"bi-shield-fill","theme":"red","tag":"Popular","desc":"Qahramonlar va jamoaviy strategiyaga asoslangan mashhur MOBA.","about":"Dota 2 Steam orqali bepul yuklab olinadi.","features":["Bepul asosiy o‘yin","Ko‘plab qahramonlar","Raqobatbardosh multiplayer"],"requirements":"Steam sahifasidagi talablarni tekshiring.","url":"https://store.steampowered.com/app/570/Dota_2/","source":"Steam"},
 {"slug":"luanti","name":"Minecraft'ga bepul alternativa: Luanti","category":"Bepul alternativalar","kind":"game","price":"Bepul","platform":"Windows, macOS, Linux","icon":"bi-boxes","theme":"orange","tag":"Alternative","desc":"Minecraft uslubidagi bepul voxel sandbox platformasi.","about":"Bu Minecraft nusxasi emas, mustaqil bepul sandbox loyihasi.","features":["Voxel sandbox olami","Community modlari","Bepul va ochiq loyiha"],"requirements":"Rasmiy saytdan tizim talablarini tekshiring.","url":"https://luanti.org/","source":"Luanti rasmiy sayti"},
 {"slug":"minecraft-mods","name":"Minecraft Mods","category":"Mods & Addons","kind":"mod","price":"Bepul modlar mavjud","platform":"Minecraft Java Edition","icon":"bi-puzzle","theme":"green","tag":"Mods","desc":"Minecraft uchun yangi bloklar, mexanikalar va o‘yin imkoniyatlari.","about":"Minecraft versiyasi va Fabric/Forge kabi mod loader mosligini tekshiring.","features":["Yangi mexanikalar","Community modlari","Versiya mosligini tekshirish"],"requirements":"Minecraft Java va mos mod loader.","url":"https://www.curseforge.com/minecraft","source":"CurseForge"},
 {"slug":"gta-v-mods","name":"GTA V Mods","category":"Mods & Addons","kind":"mod","price":"Bepul modlar mavjud","platform":"GTA V PC","icon":"bi-car-front-fill","theme":"purple","tag":"Community mods","desc":"GTA V uchun grafik, transport va single-player modlari.","about":"Modlarni faqat mos versiyada va single-player rejimida ishlating.","features":["Grafik modlar","Transport va xaritalar","Single-player uchun"],"requirements":"GTA V PC va mod ko‘rsatmalari.","url":"https://www.gta5-mods.com/","source":"GTA5-Mods"},
 {"slug":"skyrim-mods","name":"Skyrim Mods","category":"Mods & Addons","kind":"mod","price":"Bepul modlar mavjud","platform":"Skyrim PC","icon":"bi-magic","theme":"blue","tag":"Mods","desc":"Skyrim uchun topshiriqlar, qurollar, teksturalar va gameplay modlari.","about":"Special Edition yoki Anniversary Edition versiyangizga mos modni tanlang.","features":["Yangi topshiriqlar","Grafika va teksturalar","Gameplay modlari"],"requirements":"O‘yin versiyasiga mos mod menejeri.","url":"https://www.nexusmods.com/skyrimspecialedition","source":"Nexus Mods"},
 {"slug":"offline-trainers","name":"Single-player Offline Trainers","category":"Offline Cheats & Trainers","kind":"trainer","price":"Manbaga qarab","platform":"PC single-player","icon":"bi-controller","theme":"orange","tag":"Offline only","desc":"Faqat offline/single-player o‘yinlar uchun mod va trainer vositalari katalogi.","about":"Har bir faylni yuklashdan oldin manba, fayl sharhlari va antivirus tekshiruvini ko‘rib chiqing.","features":["Faqat single-player","Versiya mosligini tekshirish","Fayl xavfsizligini tekshirish"],"requirements":"Har bir vosita talablarini alohida tekshiring.","url":"https://www.nexusmods.com/","source":"Nexus Mods"},
 {"slug":"steam","name":"Steam","category":"Gaming Tools","kind":"tool","price":"Bepul dastur","platform":"Windows, macOS, Linux","icon":"bi-steam","theme":"blue","tag":"Launcher","desc":"O‘yin kutubxonasi, bepul o‘yinlar va community uchun platforma.","about":"Steam orqali bepul o‘yinlar va vaqtinchalik bepul takliflarni topishingiz mumkin.","features":["O‘yin kutubxonasi","Free-to-play o‘yinlar","Avtomatik yangilanishlar"],"requirements":"Windows, macOS yoki Linux.","url":"https://store.steampowered.com/about/","source":"Steam rasmiy sayti"},
 {"slug":"epic-games","name":"Epic Games Launcher","category":"Gaming Tools","kind":"tool","price":"Bepul dastur","platform":"Windows, macOS","icon":"bi-controller","theme":"purple","tag":"Launcher","desc":"O‘yinlarni boshqarish va do‘kondagi bepul o‘yin takliflarini ko‘rish platformasi.","about":"Epic Games do‘konidagi bepul takliflar vaqti-vaqti bilan o‘zgaradi.","features":["O‘yin launcher'i","Bepul o‘yin aksiyalari","Kutubxona boshqaruvi"],"requirements":"Windows yoki macOS.","url":"https://store.epicgames.com/en-US/download","source":"Epic Games"},
 {"slug":"obs","name":"OBS Studio","category":"Gaming Tools","kind":"tool","price":"Bepul, open-source","platform":"Windows, macOS, Linux","icon":"bi-broadcast","theme":"pink","tag":"Streaming","desc":"O‘yin jarayonini yozib olish va jonli efir qilish uchun dastur.","about":"OBS Studio rasmiy saytidan tizimingizga mos versiyani tanlang.","features":["Ekran yozuvi","Jonli efir","Ovoz va sahna sozlamalari"],"requirements":"Windows, macOS yoki Linux.","url":"https://obsproject.com/download","source":"OBS rasmiy sayti"}
]
CATEGORIES = ["Barchasi","Bepul o‘yinlar","Bepul alternativalar","Mods & Addons","Offline Cheats & Trainers","Gaming Tools"]


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("home"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        if len(username) < 3:
            flash("Login kamida 3 ta belgidan iborat bo‘lsin.", "error")
        elif len(password) < 8:
            flash("Parol kamida 8 ta belgidan iborat bo‘lishi kerak.", "error")
        elif password != confirm:
            flash("Parollar bir-biriga mos kelmadi.", "error")
        else:
            try:
                with get_db() as db:
                    cur = db.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                                     (username, generate_password_hash(password)))
                    user_id = cur.lastrowid
                session.clear()
                session.permanent = True
                session["user_id"] = user_id
                session["username"] = username
                flash("Ro‘yxatdan muvaffaqiyatli o‘tdingiz! Xush kelibsiz.", "success")
                return redirect(url_for("home"))
            except sqlite3.IntegrityError:
                flash("Bu login band. Boshqa login tanlang.", "error")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("home"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        with get_db() as db:
            user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session.permanent = True
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            flash("Muvaffaqiyatli kirdingiz!", "success")
            next_page = request.args.get("next", "")
            if not next_page.startswith("/") or next_page.startswith("//"):
                next_page = url_for("home")
            return redirect(next_page)
        flash("Login yoki parol noto‘g‘ri.", "error")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Hisobdan chiqdingiz.", "info")
    return redirect(url_for("login"))


@app.route("/")
@login_required
def home():
    q=request.args.get("q","").strip().lower()
    category=request.args.get("category","Barchasi")
    found=ITEMS if category=="Barchasi" else [x for x in ITEMS if x["category"]==category]
    if q: found=[x for x in found if q in x["name"].lower() or q in x["desc"].lower() or q in x["category"].lower()]
    return render_template("index.html",items=found,categories=CATEGORIES,selected=category,q=request.args.get("q",""),total=len(ITEMS))


@app.route("/item/<slug>")
@login_required
def detail(slug):
    item=next((x for x in ITEMS if x["slug"]==slug),None)
    if item is None: abort(404)
    return render_template("detail.html",item=item)


@app.errorhandler(404)
def missing(error): return render_template("404.html"),404


init_db()

if __name__=="__main__":
    app.run(debug=True)
