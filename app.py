"""东方木品家居 · 品牌独立站
对照「网站建设」岗位 JD 实现：
- 整体架构：Flask + SQLite，页面/数据/后台分层
- 前端 + 后端：响应式页面、产品筛选、联系表单、后台内容管理
- SEO：语义化 HTML、独立 meta、Open Graph、JSON-LD、sitemap.xml、robots.txt
- 性能与兼容：无外部依赖、图片懒加载、移动端适配
- 运营与数据分析：后台可增删改产品、查看留言、访问统计看板
"""
import os
import sqlite3
from datetime import datetime
from functools import wraps

from flask import (Flask, Response, abort, flash, g, redirect,
                   render_template, request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dongfang-dev-key-change-me")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "site.db")
ADMIN_PASSWORD_HASH = generate_password_hash("admin123")  # 演示账号 admin / admin123，上线务必修改

CATEGORIES = ["客厅", "卧室", "餐厅", "书房"]


# ---------------- 数据库 ----------------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS products(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL,
        summary TEXT NOT NULL,
        description TEXT NOT NULL,
        material TEXT NOT NULL,
        dimensions TEXT NOT NULL,
        image TEXT NOT NULL,
        featured INTEGER DEFAULT 0,
        created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS messages(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        contact TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS visits(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        path TEXT NOT NULL,
        ua TEXT,
        created_at TEXT NOT NULL);
    """)
    if db.execute("SELECT COUNT(*) c FROM products").fetchone()[0] == 0:
        seed = [
            ("云栖沙发", "客厅", 4680, "三人位实木布艺沙发，坐感偏硬护脊",
             "北美黑胡桃木框架，高回弹海绵坐垫，棉麻混纺面料可拆洗。线条取自明式家具的‘束腰’结构，去繁就简。",
             "北美黑胡桃木 / 棉麻", "2160 × 880 × 760 mm", "sofa.svg", 1),
            ("拾光茶几", "客厅", 1280, "整板白蜡木茶几，保留自然边",
             "选用 FAS 级白蜡木整板，木蜡油涂装，保留木材原始纹理与自然边。每一处结疤都是时间的签名。",
             "白蜡木整板", "1200 × 600 × 420 mm", "table.svg", 1),
            ("山形电视柜", "客厅", 2380, "悬浮式设计，藏线于无形",
             "柜体离地 18cm，扫地机器人自由通行。背部预留走线槽，告别杂乱电源线。",
             "黑胡桃木 / 钢化玻璃", "1800 × 400 × 450 mm", "cabinet.svg", 0),
            ("栖木床", "卧室", 5280, "无床头软包设计，靠感舒适",
             "床头 105° 微倾，内置高密度海绵软包。床板采用静音排骨架，翻身无异响。",
             "黑胡桃木 / 头层牛皮", "1800 × 2000 × 950 mm", "bed.svg", 1),
            ("月下床头柜", "卧室", 860, "小体积大收纳，带隐藏抽屉",
             "双层开放式置物 + 底部隐藏抽屉，台面围边设计防止物品滑落。",
             "白蜡木", "450 × 400 × 520 mm", "cabinet.svg", 0),
            ("知味餐桌", "餐厅", 3980, "可伸缩设计，4 人秒变 8 人",
             "桌面两端暗藏伸缩板，日常 1.4m，待客展开 2.0m。桌腿外八字结构，稳固不晃。",
             "白蜡木", "1400-2000 × 850 × 750 mm", "table.svg", 1),
            ("温莎餐椅", "餐厅", 680, "经典温莎椅的现代演绎",
             "蒸汽弯曲木靠背，贴合脊背曲线。座面微凹，久坐不累。",
             "白蜡木", "480 × 520 × 980 mm", "chair.svg", 0),
            ("半盏餐边柜", "餐厅", 2980, "洞石台面，杯盘有了归宿",
             "上层开放格展示心爱杯碟，下层封闭柜收纳囤货。台面选用米黄洞石，防水防烫。",
             "白蜡木 / 洞石", "1500 × 420 × 900 mm", "cabinet.svg", 0),
            ("观山书桌", "书房", 2680, "1.6m 大桌面，双显示器无压力",
             "桌板厚 28mm，底部穿线孔 + 隐藏理线架。桌角手工倒圆，手肘久放不硌。",
             "黑胡桃木", "1600 × 700 × 750 mm", "table.svg", 0),
            ("入定书椅", "书房", 1580, "一把愿意久坐的木椅",
             "座高五档可调，靠背随坐姿微弹。椅面软包可拆洗，冬暖夏凉。",
             "黑胡桃木 / 棉麻", "520 × 560 × 1080 mm", "chair.svg", 0),
            ("叠翠书架", "书房", 3280, "五层开放格，承重 200kg",
             "层板 25mm 加厚，整面书墙不弯。背部 X 形拉撑，稳如泰山。",
             "白蜡木", "900 × 320 × 1900 mm", "cabinet.svg", 0),
            ("伴读落地灯", "书房", 980, "一盏灯，划定阅读结界",
             "实木灯杆 + 亚麻灯罩，3000K 暖光无频闪，光线经亚麻漫反射后柔和不刺眼。",
             "白蜡木 / 亚麻", "直径 380 × 高 1600 mm", "lamp.svg", 0),
        ]
        db.executemany(
            """INSERT INTO products(name, category, price, summary, description,
               material, dimensions, image, featured, created_at)
               VALUES(?,?,?,?,?,?,?,?,?,?)""",
            [(*p, datetime.now().isoformat()) for p in seed])
    db.commit()
    db.close()


init_db()


# ---------------- 访问统计（JD：分析网站访问数据） ----------------
@app.before_request
def log_visit():
    if request.path.startswith(("/static", "/admin", "/robots.txt")):
        return
    db = get_db()
    db.execute("INSERT INTO visits(path, ua, created_at) VALUES(?,?,?)",
               (request.path, request.user_agent.string[:200],
                datetime.now().isoformat()))
    db.commit()


# ---------------- 前台 ----------------
@app.route("/")
def index():
    db = get_db()
    featured = db.execute(
        "SELECT * FROM products WHERE featured=1 ORDER BY id LIMIT 4").fetchall()
    return render_template("index.html", featured=featured)


@app.route("/products")
def products():
    category = request.args.get("category", "")
    keyword = request.args.get("q", "").strip()
    sql, params = "SELECT * FROM products WHERE 1=1", []
    if category in CATEGORIES:
        sql += " AND category=?"
        params.append(category)
    if keyword:
        sql += " AND (name LIKE ? OR summary LIKE ?)"
        params += [f"%{keyword}%", f"%{keyword}%"]
    items = get_db().execute(sql + " ORDER BY id", params).fetchall()
    return render_template("products.html", items=items,
                           categories=CATEGORIES, category=category, keyword=keyword)


@app.route("/product/<int:pid>")
def product_detail(pid):
    p = get_db().execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
    if not p:
        abort(404)
    related = get_db().execute(
        "SELECT * FROM products WHERE category=? AND id!=? LIMIT 3",
        (p["category"], pid)).fetchall()
    return render_template("product.html", p=p, related=related)


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form["name"].strip()
        contact_info = request.form["contact"].strip()
        content = request.form["content"].strip()
        if name and contact_info and content:
            db = get_db()
            db.execute("INSERT INTO messages(name, contact, content, created_at) VALUES(?,?,?,?)",
                       (name, contact_info, content, datetime.now().isoformat()))
            db.commit()
            flash("留言已收到，我们会尽快联系你！", "ok")
            return redirect(url_for("contact"))
        flash("请把三项都填写完整")
    return render_template("contact.html")


# ---------------- SEO ----------------
@app.route("/robots.txt")
def robots():
    return Response("User-agent: *\nDisallow: /admin\nSitemap: "
                    + request.host_url + "sitemap.xml\n", mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap():
    db = get_db()
    urls = [request.host_url + p for p in ["/", "/products", "/about", "/contact"]]
    urls += [request.host_url + f"/product/{r['id']}"
             for r in db.execute("SELECT id FROM products").fetchall()]
    body = "".join(f"<url><loc>{u}</loc></url>" for u in urls)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
           + body + "</urlset>")
    return Response(xml, mimetype="application/xml")


# ---------------- 后台（JD：维护日常运营、更新内容模块） ----------------
def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return wrapper


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if check_password_hash(ADMIN_PASSWORD_HASH, request.form.get("password", "")):
            session["admin"] = True
            return redirect(url_for("admin_products"))
        flash("密码错误")
    return render_template("admin/login.html")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("index"))


@app.route("/admin")
@admin_required
def admin_products():
    items = get_db().execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    return render_template("admin/products.html", items=items)


@app.route("/admin/edit/<int:pid>", methods=["GET", "POST"])
@app.route("/admin/new", methods=["GET", "POST"], defaults={"pid": None})
@admin_required
def admin_edit(pid):
    db = get_db()
    p = db.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone() if pid else None
    if request.method == "POST":
        fields = {k: request.form.get(k, "").strip() for k in
                  ["name", "category", "summary", "description", "material", "dimensions", "image"]}
        price = request.form.get("price", type=float) or 0
        featured = 1 if request.form.get("featured") else 0
        if not fields["name"] or not fields["category"]:
            flash("名称和分类必填")
        else:
            if pid:
                db.execute("""UPDATE products SET name=?,category=?,price=?,summary=?,
                    description=?,material=?,dimensions=?,image=?,featured=? WHERE id=?""",
                    (fields["name"], fields["category"], price, fields["summary"],
                     fields["description"], fields["material"], fields["dimensions"],
                     fields["image"] or "table.svg", featured, pid))
            else:
                db.execute("""INSERT INTO products(name,category,price,summary,description,
                    material,dimensions,image,featured,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)""",
                    (fields["name"], fields["category"], price, fields["summary"],
                     fields["description"], fields["material"], fields["dimensions"],
                     fields["image"] or "table.svg", featured, datetime.now().isoformat()))
            db.commit()
            flash("已保存", "ok")
            return redirect(url_for("admin_products"))
    return render_template("admin/edit.html", p=p, categories=CATEGORIES)


@app.route("/admin/delete/<int:pid>", methods=["POST"])
@admin_required
def admin_delete(pid):
    db = get_db()
    db.execute("DELETE FROM products WHERE id=?", (pid,))
    db.commit()
    flash("已删除", "ok")
    return redirect(url_for("admin_products"))


@app.route("/admin/messages")
@admin_required
def admin_messages():
    msgs = get_db().execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
    return render_template("admin/messages.html", msgs=msgs)


@app.route("/admin/stats")
@admin_required
def admin_stats():
    db = get_db()
    total = db.execute("SELECT COUNT(*) c FROM visits").fetchone()["c"]
    today = db.execute(
        "SELECT COUNT(*) c FROM visits WHERE date(created_at)=date('now','localtime')"
    ).fetchone()["c"]
    top_pages = db.execute(
        "SELECT path, COUNT(*) c FROM visits GROUP BY path ORDER BY c DESC LIMIT 8"
    ).fetchall()
    daily = db.execute(
        """SELECT date(created_at) d, COUNT(*) c FROM visits
           WHERE created_at >= datetime('now','localtime','-6 days')
           GROUP BY d ORDER BY d""").fetchall()
    max_daily = max([r["c"] for r in daily], default=1)
    return render_template("admin/stats.html", total=total, today=today,
                           top_pages=top_pages, daily=daily, max_daily=max_daily)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port, debug=False)
