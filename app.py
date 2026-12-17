from datetime import datetime
from io import BytesIO

import mysql.connector
from flask import Flask, flash, make_response, redirect, render_template, request, session, url_for
from mysql.connector import Error
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_RIGHT, TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from xml.sax.saxutils import escape

import settings

app = Flask(__name__)
app.secret_key = settings.SECRET_KEY

LANGUAGES = {"en": "English", "hi": "हिन्दी", "mr": "मराठी", "gu": "ગુજરાતી"}
WORDS = {
 "hi": {"WORKSPACE":"कार्यस्थान","CURRENT SHOP":"वर्तमान दुकान","Open shop":"दुकान खोलें","Delete this shop":"यह दुकान हटाएँ","＋ Add another shop":"＋ दूसरी दुकान जोड़ें","MENU":"मेनू","Overview":"अवलोकन","New bill":"नया बिल","Products":"उत्पाद","Customers":"ग्राहक","Bill history":"बिल इतिहास","Manage shops":"दुकानें प्रबंधित करें","Shop owner":"दुकान मालिक","Local workspace":"स्थानीय कार्यस्थान","MySQL database":"MySQL डेटाबेस","No shop selected":"कोई दुकान नहीं चुनी गई","YOUR BUSINESS AT A GLANCE":"आपके व्यवसाय की झलक","Shop overview":"दुकान का विवरण","Review today's sales and recent bills for this workspace.":"इस कार्यस्थान की आज की बिक्री और हाल के बिल देखें।","＋ Create a bill":"＋ बिल बनाएँ","SALES TODAY":"आज की बिक्री","BILLS TODAY":"आज के बिल","Receipts created today":"आज बनाए गए बिल","Today's recorded sales":"आज की दर्ज बिक्री","Items in this catalogue":"इस सूची में उत्पाद","LOW STOCK":"कम स्टॉक","Products with 5 or fewer left":"5 या उससे कम बचे उत्पाद","Recent bills":"हाल के बिल","Latest sales from the selected shop.":"चुनी गई दुकान की हाल की बिक्री।","View all bills →":"सभी बिल देखें →","No bills yet. Create your first bill.":"अभी कोई बिल नहीं। अपना पहला बिल बनाएँ।","Quick actions":"त्वरित कार्य","Common tasks for this shop.":"इस दुकान के सामान्य कार्य।","Create a bill":"बिल बनाएँ","Record a customer sale":"ग्राहक की बिक्री दर्ज करें","Add a product":"उत्पाद जोड़ें","Manage shop catalogue":"दुकान की सूची प्रबंधित करें","Enable, disable, or remove shops":"दुकान चालू, बंद या हटाएँ","CATALOGUE":"उत्पाद सूची","Add products and manage the selected shop's stock.":"चुनी गई दुकान के उत्पाद और स्टॉक प्रबंधित करें।","Product name":"उत्पाद का नाम","Price (₹)":"कीमत (₹)","Opening stock":"शुरुआती स्टॉक","＋ Add product":"＋ उत्पाद जोड़ें","This shop is disabled. Enable it in Manage shops before changing its products.":"यह दुकान बंद है। उत्पाद बदलने के लिए दुकानें प्रबंधित करें में इसे चालू करें।","PRICE":"कीमत","STOCK":"स्टॉक","STATUS":"स्थिति","Low stock":"कम स्टॉक","In stock":"स्टॉक उपलब्ध","Remove":"हटाएँ","No products in this shop yet.":"इस दुकान में अभी उत्पाद नहीं हैं।","CUSTOMER RECORDS":"ग्राहक रिकॉर्ड","Customer records belong to the currently selected shop.":"ग्राहक रिकॉर्ड चुनी गई दुकान के हैं।","Name":"नाम","Phone":"फ़ोन","Email":"ईमेल","Address":"पता","＋ Add customer":"＋ ग्राहक जोड़ें","No customers saved for this shop yet.":"इस दुकान के लिए अभी ग्राहक दर्ज नहीं हैं।","SALES":"बिक्री","Choose a customer and products from this shop. Add up to five product lines.":"इस दुकान के ग्राहक और उत्पाद चुनें। अधिकतम पाँच उत्पाद जोड़ें।","Customer":"ग्राहक","OPTIONAL":"वैकल्पिक","Walk-in customer":"सीधे आए ग्राहक","Choose a product":"उत्पाद चुनें","Qty":"मात्रा","Save sale":"बिक्री सहेजें","The bill uses products and customers from this shop only. Stock is reduced after saving.":"बिल में केवल इस दुकान के उत्पाद और ग्राहक होंगे। सहेजने के बाद स्टॉक घटेगा।","Save bill":"बिल सहेजें","View bill history":"बिल इतिहास देखें","Add or view customers":"ग्राहक जोड़ें या देखें","This shop is disabled. Enable it in Manage shops before creating bills.":"यह दुकान बंद है। बिल बनाने से पहले दुकानें प्रबंधित करें में इसे चालू करें।","Create a shop workspace before creating a bill.":"बिल बनाने से पहले दुकान का कार्यस्थान बनाएँ।","SALES RECORDS":"बिक्री रिकॉर्ड","Every sale recorded in the selected shop workspace.":"चुनी गई दुकान की सभी बिक्री।","Download PDF":"PDF डाउनलोड करें","ITEM":"उत्पाद","QTY":"मात्रा","SUBTOTAL":"उप-योग","Total":"कुल","No bills yet for this shop.":"इस दुकान के लिए अभी बिल नहीं हैं।","Disable a workspace while keeping its records, or permanently delete it.":"कार्यस्थान बंद करके रिकॉर्ड रखें, या स्थायी रूप से हटाएँ।","＋ Add another shop":"＋ दूसरी दुकान जोड़ें","SHOP":"दुकान","OWNER":"मालिक","ACTIONS":"कार्य","Enabled":"चालू","Disabled":"बंद","Disable":"बंद करें","Enable":"चालू करें","Delete":"हटाएँ","No shops yet. Add a shop workspace to begin.":"अभी दुकानें नहीं हैं। शुरू करने के लिए दुकान जोड़ें।","NEW WORKSPACE":"नया कार्यस्थान","Add another shop":"दूसरी दुकान जोड़ें","Each shop has its own products, bills, and history.":"हर दुकान के अपने उत्पाद, बिल और इतिहास होते हैं।","Shop name":"दुकान का नाम","Owner name":"मालिक का नाम","Create shop workspace":"दुकान का कार्यस्थान बनाएँ","DELETE WORKSPACE":"कार्यस्थान हटाएँ","This permanently deletes the shop, its products, bills, and bill history from MySQL.":"इससे दुकान, उसके उत्पाद, बिल और इतिहास MySQL से स्थायी रूप से हटेंगे।","Yes, delete this shop and its records":"हाँ, दुकान और उसके रिकॉर्ड हटाएँ","Keep shop":"दुकान रखें"},
 "mr": {}, "gu": {}
}
WORDS["mr"] = {"WORKSPACE":"कार्यस्थान","CURRENT SHOP":"सध्याचे दुकान","Open shop":"दुकान उघडा","Delete this shop":"हे दुकान हटवा","＋ Add another shop":"＋ दुसरे दुकान जोडा","MENU":"मेनू","Overview":"आढावा","New bill":"नवीन बिल","Products":"उत्पादने","Customers":"ग्राहक","Bill history":"बिल इतिहास","Manage shops":"दुकाने व्यवस्थापित करा","Shop owner":"दुकान मालक","MySQL database":"MySQL डेटाबेस","Shop overview":"दुकानाचा आढावा","＋ Create a bill":"＋ बिल तयार करा","SALES TODAY":"आजची विक्री","BILLS TODAY":"आजची बिले","Recent bills":"अलीकडील बिले","View all bills →":"सर्व बिले पहा →","Quick actions":"जलद कृती","Create a bill":"बिल तयार करा","Add a product":"उत्पादन जोडा","CATALOGUE":"उत्पादन सूची","Product name":"उत्पादनाचे नाव","Price (₹)":"किंमत (₹)","Opening stock":"प्रारंभिक साठा","＋ Add product":"＋ उत्पादन जोडा","CUSTOMER RECORDS":"ग्राहक नोंदी","Customer":"ग्राहक","Name":"नाव","Phone":"फोन","Email":"ईमेल","Address":"पत्ता","＋ Add customer":"＋ ग्राहक जोडा","SALES":"विक्री","Choose a product":"उत्पादन निवडा","Qty":"प्रमाण","Save sale":"विक्री जतन करा","Save bill":"बिल जतन करा","View bill history":"बिल इतिहास पहा","SALES RECORDS":"विक्री नोंदी","Download PDF":"PDF डाउनलोड करा","ITEM":"उत्पादन","QTY":"प्रमाण","Total":"एकूण","SHOP":"दुकान","OWNER":"मालक","ACTIONS":"कृती","Enabled":"सुरू","Disabled":"बंद","Disable":"बंद करा","Enable":"सुरू करा","Delete":"हटवा","NEW WORKSPACE":"नवीन कार्यस्थान","Add another shop":"दुसरे दुकान जोडा","Shop name":"दुकानाचे नाव","Owner name":"मालकाचे नाव","Create shop workspace":"दुकान कार्यस्थान तयार करा","DELETE WORKSPACE":"कार्यस्थान हटवा","Yes, delete this shop and its records":"होय, हे दुकान आणि नोंदी हटवा","Keep shop":"दुकान ठेवा"}
WORDS["gu"] = {"WORKSPACE":"કાર્યસ્થળ","CURRENT SHOP":"વર્તમાન દુકાન","Open shop":"દુકાન ખોલો","Delete this shop":"આ દુકાન કાઢી નાખો","＋ Add another shop":"＋ બીજી દુકાન ઉમેરો","MENU":"મેનુ","Overview":"ઝાંખી","New bill":"નવું બિલ","Products":"ઉત્પાદનો","Customers":"ગ્રાહકો","Bill history":"બિલ ઇતિહાસ","Manage shops":"દુકાનો સંચાલિત કરો","Shop owner":"દુકાન માલિક","MySQL database":"MySQL ડેટાબેઝ","Shop overview":"દુકાનની ઝાંખી","＋ Create a bill":"＋ બિલ બનાવો","SALES TODAY":"આજનું વેચાણ","BILLS TODAY":"આજના બિલ","Recent bills":"તાજેતરના બિલ","View all bills →":"બધા બિલ જુઓ →","Quick actions":"ઝડપી કાર્યો","Create a bill":"બિલ બનાવો","Add a product":"ઉત્પાદન ઉમેરો","CATALOGUE":"ઉત્પાદન યાદી","Product name":"ઉત્પાદનનું નામ","Price (₹)":"કિંમત (₹)","Opening stock":"શરૂઆતનો જથ્થો","＋ Add product":"＋ ઉત્પાદન ઉમેરો","CUSTOMER RECORDS":"ગ્રાહક રેકોર્ડ","Customer":"ગ્રાહક","Name":"નામ","Phone":"ફોન","Email":"ઈમેલ","Address":"સરનામું","＋ Add customer":"＋ ગ્રાહક ઉમેરો","SALES":"વેચાણ","Choose a product":"ઉત્પાદન પસંદ કરો","Qty":"જથ્થો","Save sale":"વેચાણ સાચવો","Save bill":"બિલ સાચવો","View bill history":"બિલ ઇતિહાસ જુઓ","SALES RECORDS":"વેચાણ રેકોર્ડ","Download PDF":"PDF ડાઉનલોડ કરો","ITEM":"ઉત્પાદન","QTY":"જથ્થો","Total":"કુલ","SHOP":"દુકાન","OWNER":"માલિક","ACTIONS":"ક્રિયાઓ","Enabled":"ચાલુ","Disabled":"બંધ","Disable":"બંધ કરો","Enable":"ચાલુ કરો","Delete":"કાઢી નાખો","NEW WORKSPACE":"નવું કાર્યસ્થળ","Add another shop":"બીજી દુકાન ઉમેરો","Shop name":"દુકાનનું નામ","Owner name":"માલિકનું નામ","Create shop workspace":"દુકાન કાર્યસ્થળ બનાવો","DELETE WORKSPACE":"કાર્યસ્થળ કાઢી નાખો","Yes, delete this shop and its records":"હા, દુકાન અને રેકોર્ડ કાઢી નાખો","Keep shop":"દુકાન રાખો"}
WORDS["hi"].update({"⚠ Low stock in ":"⚠ कम स्टॉक: ","These products have fewer than 10 units left:":"इन उत्पादों की 10 से कम इकाइयाँ बची हैं:","Review products":"उत्पाद देखें","Dismiss":"बंद करें","Products below 10 units":"10 से कम इकाइयों वाले उत्पाद"})
WORDS["mr"].update({"⚠ Low stock in ":"⚠ कमी साठा: ","These products have fewer than 10 units left:":"या उत्पादनांचा साठा 10 युनिटपेक्षा कमी आहे:","Review products":"उत्पादने पहा","Dismiss":"बंद करा","Products below 10 units":"10 युनिटपेक्षा कमी साठा"})
WORDS["gu"].update({"⚠ Low stock in ":"⚠ ઓછો જથ્થો: ","These products have fewer than 10 units left:":"આ ઉત્પાદનોના 10 કરતાં ઓછા એકમ બાકી છે:","Review products":"ઉત્પાદનો જુઓ","Dismiss":"બંધ કરો","Products below 10 units":"10 કરતાં ઓછા એકમવાળા ઉત્પાદનો"})

@app.context_processor
def language_context():
    lang = session.get("language", "en")
    def t(text):
        return WORDS.get(lang, {}).get(text, text)
    return {"t": t, "languages": LANGUAGES, "current_language": lang}

@app.post("/language")
def set_language():
    language = request.form.get("language", "en")
    if language in LANGUAGES:
        session["language"] = language
    target = request.form.get("next", "/")
    if not target.startswith("/") or target.startswith("//"):
        target = "/"
    return redirect(target)

@app.after_request
def translate_page(response):
    lang = session.get("language", "en")
    if lang != "en" and response.mimetype == "text/html":
        page = response.get_data(as_text=True)
        for source, translated in WORDS.get(lang, {}).items():
            page = page.replace(source, translated)
        response.set_data(page)
    return response


def server_connection():
    return mysql.connector.connect(
        host=settings.MYSQL_HOST,
        port=settings.MYSQL_PORT,
        user=settings.MYSQL_USER,
        password=settings.MYSQL_PASSWORD,
    )


def connect():
    return mysql.connector.connect(
        host=settings.MYSQL_HOST,
        port=settings.MYSQL_PORT,
        user=settings.MYSQL_USER,
        password=settings.MYSQL_PASSWORD,
        database=settings.MYSQL_DATABASE,
    )


def initialize_database():
    # Create the configured database if it does not already exist.
    cnx = server_connection()
    cur = cnx.cursor()
    cur.execute(
        f"CREATE DATABASE IF NOT EXISTS `{settings.MYSQL_DATABASE}` "
        "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
    )
    cur.close()
    cnx.close()

    cnx = connect()
    cur = cnx.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS shops (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(160) NOT NULL,
        owner VARCHAR(160) NOT NULL DEFAULT '',
        address VARCHAR(255) NOT NULL DEFAULT '',
        phone VARCHAR(80) NOT NULL DEFAULT '',
        active TINYINT(1) NOT NULL DEFAULT 1,
        created_at DATETIME NOT NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")
    cur.execute("""CREATE TABLE IF NOT EXISTS products (
        id INT AUTO_INCREMENT PRIMARY KEY,
        shop_id INT NOT NULL,
        name VARCHAR(180) NOT NULL,
        price DECIMAL(12,2) NOT NULL,
        stock INT NOT NULL DEFAULT 0,
        CONSTRAINT fk_products_shop FOREIGN KEY (shop_id) REFERENCES shops(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")
    cur.execute("""CREATE TABLE IF NOT EXISTS customers (
        id INT AUTO_INCREMENT PRIMARY KEY,
        shop_id INT NOT NULL,
        name VARCHAR(180) NOT NULL,
        phone VARCHAR(80) NULL,
        email VARCHAR(180) NOT NULL DEFAULT '',
        address VARCHAR(255) NOT NULL DEFAULT '',
        created_at DATETIME NOT NULL,
        INDEX idx_customers_shop_name (shop_id,name),
        CONSTRAINT fk_customers_shop FOREIGN KEY (shop_id) REFERENCES shops(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")
    cur.execute("""CREATE TABLE IF NOT EXISTS bills (
        id INT AUTO_INCREMENT PRIMARY KEY,
        shop_id INT NOT NULL,
        shop_bill_number INT NOT NULL,
        customer VARCHAR(180) NOT NULL,
        total DECIMAL(12,2) NOT NULL,
        created_at DATETIME NOT NULL,
        UNIQUE KEY uq_bills_shop_number (shop_id,shop_bill_number),
        CONSTRAINT fk_bills_shop FOREIGN KEY (shop_id) REFERENCES shops(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")
    cur.execute("""CREATE TABLE IF NOT EXISTS bill_items (
        id INT AUTO_INCREMENT PRIMARY KEY,
        bill_id INT NOT NULL,
        product_name VARCHAR(180) NOT NULL,
        quantity INT NOT NULL,
        price DECIMAL(12,2) NOT NULL,
        CONSTRAINT fk_items_bill FOREIGN KEY (bill_id) REFERENCES bills(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")
    cur.execute("SHOW COLUMNS FROM bills LIKE 'customer_id'")
    if not cur.fetchone():
        cur.execute("ALTER TABLE bills ADD COLUMN customer_id INT NULL AFTER shop_id")
        cur.execute("ALTER TABLE bills ADD CONSTRAINT fk_bills_customer FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE SET NULL")
    cur.execute("SHOW COLUMNS FROM bills LIKE 'shop_bill_number'")
    if not cur.fetchone():
        cur.execute("ALTER TABLE bills ADD COLUMN shop_bill_number INT NULL")
        cur.execute("SELECT id FROM shops ORDER BY id")
        for (shop_id,) in cur.fetchall():
            cur.execute("SELECT id FROM bills WHERE shop_id=%s ORDER BY id", (shop_id,))
            for number, (bill_id,) in enumerate(cur.fetchall(), start=1):
                cur.execute("UPDATE bills SET shop_bill_number=%s WHERE id=%s", (number, bill_id))
        cur.execute("ALTER TABLE bills MODIFY shop_bill_number INT NOT NULL")
        cur.execute("ALTER TABLE bills ADD UNIQUE KEY uq_bills_shop_number (shop_id,shop_bill_number)")
    cnx.commit()
    cur.execute("SELECT COUNT(*) FROM shops")
    if cur.fetchone()[0] == 0:
        cur.execute(
            "INSERT INTO shops(name, owner, address, created_at) VALUES (%s,%s,%s,%s)",
            ("My First Shop", "Shop owner", "Add your address", datetime.now()),
        )
        shop_id = cur.lastrowid
        cur.executemany(
            "INSERT INTO products(shop_id,name,price,stock) VALUES (%s,%s,%s,%s)",
            [(shop_id, "Notebook", 45, 32), (shop_id, "Blue pen", 12, 80), (shop_id, "Water bottle", 180, 14)],
        )
        cnx.commit()
    cur.close()
    cnx.close()


def rows(sql, params=()):
    cnx = connect()
    cur = cnx.cursor(dictionary=True)
    cur.execute(sql, params)
    result = cur.fetchall()
    cur.close()
    cnx.close()
    return result


def one(sql, params=()):
    result = rows(sql, params)
    return result[0] if result else None


def execute(sql, params=()):
    cnx = connect()
    cur = cnx.cursor()
    cur.execute(sql, params)
    inserted_id = cur.lastrowid
    cnx.commit()
    cur.close()
    cnx.close()
    return inserted_id


def shop_list():
    return rows("SELECT id,name,owner,active FROM shops ORDER BY id")


def selected_shop():
    shops = shop_list()
    requested = request.values.get("shop_id") or session.get("shop_id")
    shop = next((s for s in shops if str(s["id"]) == str(requested)), None)
    if shop is None and shops:
        shop = shops[0]
    if shop:
        session["shop_id"] = shop["id"]
    return shops, shop


def require_active_shop(shop_id):
    shop = one("SELECT * FROM shops WHERE id=%s", (shop_id,))
    if not shop:
        flash("Shop not found.", "error")
        return None
    if not shop["active"]:
        flash("This shop is disabled. Enable it from Manage shops first.", "error")
        return None
    return shop


@app.context_processor
def shared_template_data():
    shops, current = selected_shop()
    low_stock = rows("SELECT id,name,stock FROM products WHERE shop_id=%s AND stock<10 ORDER BY stock,name", (current["id"],)) if current else []
    dismissed = set(session.get("dismissed_stock_warnings", []))
    warning_key = lambda product: f"{current['id']}:{product['id']}:{product['stock']}"
    visible_warnings = [p for p in low_stock if warning_key(p) not in dismissed]
    return {"shops": shops, "current_shop": current, "low_stock_warnings": visible_warnings}


@app.post("/stock-warnings/dismiss")
def dismiss_stock_warnings():
    shop_id = int(request.form.get("shop_id", 0))
    dismissed = set(session.get("dismissed_stock_warnings", []))
    for product in rows("SELECT id,stock FROM products WHERE shop_id=%s AND stock<10", (shop_id,)):
        dismissed.add(f"{shop_id}:{product['id']}:{product['stock']}")
    session["dismissed_stock_warnings"] = list(dismissed)
    target = request.form.get("next", "/")
    if not target.startswith("/") or target.startswith("//"):
        target = "/"
    return redirect(target)


@app.get("/")
def dashboard():
    shops, shop = selected_shop()
    if not shop:
        return render_template("dashboard.html", stats={"sales": 0, "bills": 0, "products": 0, "low": 0}, recent=[])
    stats = one("""SELECT
        COALESCE(SUM(CASE WHEN DATE(created_at)=CURDATE() THEN total ELSE 0 END),0) sales,
        SUM(CASE WHEN DATE(created_at)=CURDATE() THEN 1 ELSE 0 END) bills
        FROM bills WHERE shop_id=%s""", (shop["id"],)) or {"sales": 0, "bills": 0}
    stats["products"] = one("SELECT COUNT(*) n FROM products WHERE shop_id=%s", (shop["id"],))["n"]
    stats["low"] = one("SELECT COUNT(*) n FROM products WHERE shop_id=%s AND stock<10", (shop["id"],))["n"]
    recent = rows("SELECT * FROM bills WHERE shop_id=%s ORDER BY id DESC LIMIT 6", (shop["id"],))
    for bill in recent:
        bill["item_count"] = one("SELECT COALESCE(SUM(quantity),0) n FROM bill_items WHERE bill_id=%s", (bill["id"],))["n"]
    return render_template("dashboard.html", stats=stats, recent=recent)


@app.post("/shops/select")
def select_shop():
    session["shop_id"] = int(request.form["shop_id"])
    return redirect(url_for("dashboard"))


@app.route("/shops/add", methods=["GET", "POST"])
def add_shop():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        owner = request.form.get("owner", "").strip()
        if not name or not owner:
            flash("Enter both a shop name and the owner's real name.", "error")
        else:
            shop_id = execute(
                "INSERT INTO shops(name,owner,address,phone,created_at) VALUES (%s,%s,%s,%s,%s)",
                (name, owner, request.form.get("address", "").strip(), request.form.get("phone", "").strip(), datetime.now()),
            )
            session["shop_id"] = shop_id
            flash("Shop workspace created.", "success")
            return redirect(url_for("dashboard"))
    return render_template("shop_form.html")


@app.get("/shops/manage")
def manage_shops():
    return render_template("manage_shops.html", shop_rows=shop_list())


@app.post("/shops/<int:shop_id>/owner")
def update_shop_owner(shop_id):
    owner = request.form.get("owner", "").strip()
    if not owner:
        flash("Enter the owner's real name.", "error")
    elif not one("SELECT id FROM shops WHERE id=%s", (shop_id,)):
        flash("Shop not found.", "error")
    else:
        execute("UPDATE shops SET owner=%s WHERE id=%s", (owner, shop_id))
        flash("Shop owner name updated.", "success")
    return redirect(url_for("manage_shops"))


@app.post("/shops/<int:shop_id>/toggle")
def toggle_shop(shop_id):
    shop = one("SELECT active FROM shops WHERE id=%s", (shop_id,))
    if not shop:
        flash("Shop not found.", "error")
    else:
        execute("UPDATE shops SET active=%s WHERE id=%s", (0 if shop["active"] else 1, shop_id))
        flash("Shop status updated.", "success")
    return redirect(url_for("manage_shops"))


@app.get("/shops/<int:shop_id>/delete")
def confirm_delete_shop(shop_id):
    shop = one("SELECT * FROM shops WHERE id=%s", (shop_id,))
    if not shop:
        flash("Shop not found.", "error")
        return redirect(url_for("manage_shops"))
    return render_template("confirm_delete.html", shop=shop)


@app.post("/shops/<int:shop_id>/delete")
def delete_shop(shop_id):
    shop = one("SELECT id FROM shops WHERE id=%s", (shop_id,))
    if shop:
        execute("DELETE FROM shops WHERE id=%s", (shop_id,))
        if str(session.get("shop_id")) == str(shop_id):
            session.pop("shop_id", None)
        flash("Shop and its products, bills, and history were deleted.", "success")
    else:
        flash("Shop not found.", "error")
    return redirect(url_for("manage_shops"))


@app.get("/products")
def products_page():
    shops, shop = selected_shop()
    products = rows("SELECT * FROM products WHERE shop_id=%s ORDER BY name", (shop["id"],)) if shop else []
    return render_template("products.html", products=products)


@app.get("/customers")
def customers_page():
    shops, shop = selected_shop()
    customers = rows("SELECT * FROM customers WHERE shop_id=%s ORDER BY name", (shop["id"],)) if shop else []
    return render_template("customers.html", customers=customers)


@app.post("/customers/add")
def add_customer():
    shop_id = int(request.form.get("shop_id", 0))
    shop = require_active_shop(shop_id)
    name = request.form.get("name", "").strip()
    if not name:
        flash("Enter a customer name.", "error")
        return redirect(url_for("customers_page"))
    if shop:
        phone = request.form.get("phone", "").strip() or None
        email = request.form.get("email", "").strip()
        address = request.form.get("address", "").strip()
        execute("INSERT INTO customers(shop_id,name,phone,email,address,created_at) VALUES (%s,%s,%s,%s,%s,%s)",
                (shop_id, name, phone, email, address, datetime.now()))
        flash("Customer added to this shop.", "success")
    return redirect(url_for("customers_page"))


@app.post("/products/add")
def add_product():
    shop_id = int(request.form.get("shop_id", 0))
    shop = require_active_shop(shop_id)
    try:
        name = request.form.get("name", "").strip()
        price = float(request.form.get("price", ""))
        stock = int(request.form.get("stock", "0"))
        if not name or price < 0 or stock < 0:
            raise ValueError
    except ValueError:
        flash("Enter a product name, a valid non-negative price, and stock quantity.", "error")
        return redirect(url_for("products_page"))
    if shop:
        execute("INSERT INTO products(shop_id,name,price,stock) VALUES (%s,%s,%s,%s)", (shop_id, name, price, stock))
        flash("Product added.", "success")
    return redirect(url_for("products_page"))


@app.post("/products/<int:product_id>/delete")
def delete_product(product_id):
    shop_id = int(request.form.get("shop_id", 0))
    shop = require_active_shop(shop_id)
    if shop:
        execute("DELETE FROM products WHERE id=%s AND shop_id=%s", (product_id, shop_id))
        flash("Product removed.", "success")
    return redirect(url_for("products_page"))


@app.get("/billing")
def billing_page():
    shops, shop = selected_shop()
    products = rows("SELECT * FROM products WHERE shop_id=%s AND stock>0 ORDER BY name", (shop["id"],)) if shop else []
    customers = rows("SELECT * FROM customers WHERE shop_id=%s ORDER BY name", (shop["id"],)) if shop else []
    return render_template("billing.html", products=products, customers=customers)


@app.post("/billing/create")
def create_bill():
    shop_id = int(request.form.get("shop_id", 0))
    shop = require_active_shop(shop_id)
    if not shop:
        return redirect(url_for("billing_page"))
    selections = []
    for i in range(1, 6):
        product_id = request.form.get(f"product_{i}", "")
        quantity = request.form.get(f"quantity_{i}", "1")
        if product_id:
            try:
                quantity = int(quantity)
                if quantity < 1:
                    raise ValueError
            except ValueError:
                flash("Quantities must be whole numbers greater than zero.", "error")
                return redirect(url_for("billing_page"))
            selections.append((int(product_id), quantity))
    if not selections:
        flash("Choose at least one product.", "error")
        return redirect(url_for("billing_page"))

    cnx = connect()
    cur = cnx.cursor(dictionary=True)
    try:
        cur.execute("SELECT id,active FROM shops WHERE id=%s FOR UPDATE", (shop_id,))
        locked_shop = cur.fetchone()
        if not locked_shop or not locked_shop["active"]:
            raise ValueError("This shop is disabled or no longer exists.")
        cur.execute("SELECT COALESCE(MAX(shop_bill_number),0)+1 AS next_number FROM bills WHERE shop_id=%s", (shop_id,))
        shop_bill_number = cur.fetchone()["next_number"]
        total = 0
        line_items = []
        for product_id, quantity in selections:
            cur.execute("SELECT * FROM products WHERE id=%s AND shop_id=%s FOR UPDATE", (product_id, shop_id))
            product = cur.fetchone()
            if not product or product["stock"] < quantity:
                raise ValueError(f"Not enough stock for {product['name'] if product else 'a selected product'}.")
            total += float(product["price"]) * quantity
            line_items.append((product, quantity))
        customer_id = request.form.get("customer_id", "").strip() or None
        customer_name = "Walk-in customer"
        if customer_id:
            cur.execute("SELECT id,name FROM customers WHERE id=%s AND shop_id=%s", (int(customer_id), shop_id))
            customer = cur.fetchone()
            if not customer:
                raise ValueError("Choose a customer from this shop.")
            customer_name = customer["name"]
        cur.execute("INSERT INTO bills(shop_id,shop_bill_number,customer_id,customer,total,created_at) VALUES (%s,%s,%s,%s,%s,%s)",
                    (shop_id, shop_bill_number, customer_id, customer_name, total, datetime.now()))
        bill_id = cur.lastrowid
        for product, quantity in line_items:
            cur.execute("INSERT INTO bill_items(bill_id,product_name,quantity,price) VALUES (%s,%s,%s,%s)",
                        (bill_id, product["name"], quantity, product["price"]))
            cur.execute("UPDATE products SET stock=stock-%s WHERE id=%s", (quantity, product["id"]))
        cnx.commit()
        flash(f"Bill #{shop_bill_number:04d} saved and stock updated.", "success")
    except ValueError as exc:
        cnx.rollback()
        flash(str(exc), "error")
    except Error:
        cnx.rollback()
        flash("The bill could not be saved. Check the MySQL server and try again.", "error")
    finally:
        cur.close()
        cnx.close()
    return redirect(url_for("history"))


@app.get("/history")
def history():
    shops, shop = selected_shop()
    bills = rows("SELECT * FROM bills WHERE shop_id=%s ORDER BY id DESC", (shop["id"],)) if shop else []
    for bill in bills:
        bill["items"] = rows("SELECT * FROM bill_items WHERE bill_id=%s ORDER BY id", (bill["id"],))
    return render_template("history.html", bills=bills)


@app.get("/bills/<int:bill_id>/pdf")
def bill_pdf(bill_id):
    shops, shop = selected_shop()
    if not shop:
        flash("Select a shop to download its bill.", "error")
        return redirect(url_for("history"))
    bill = one("SELECT * FROM bills WHERE id=%s AND shop_id=%s", (bill_id, shop["id"]))
    if not bill:
        flash("That bill does not belong to the selected shop.", "error")
        return redirect(url_for("history"))
    items = rows("SELECT * FROM bill_items WHERE bill_id=%s ORDER BY id", (bill_id,))
    shop_details = one("SELECT name,address,phone FROM shops WHERE id=%s", (shop["id"],))

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm,
                            topMargin=18*mm, bottomMargin=18*mm)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ShopName", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=21, leading=25, textColor=colors.HexColor("#1f7653"), alignment=0, spaceAfter=4))
    styles.add(ParagraphStyle(name="SmallMuted", parent=styles["Normal"], fontSize=9, leading=12, textColor=colors.HexColor("#66736b")))
    styles.add(ParagraphStyle(name="BillTitle", parent=styles["Heading2"], fontSize=15, leading=19, textColor=colors.HexColor("#18251f"), spaceBefore=14, spaceAfter=8))
    styles.add(ParagraphStyle(name="RightSmall", parent=styles["SmallMuted"], alignment=TA_RIGHT))
    styles.add(ParagraphStyle(name="CenterMuted", parent=styles["SmallMuted"], alignment=TA_CENTER))
    story = [Paragraph(escape(shop_details["name"]), styles["ShopName"])]
    if shop_details.get("address"):
        story.append(Paragraph(escape(shop_details["address"]), styles["SmallMuted"]))
    if shop_details.get("phone"):
        story.append(Paragraph("Phone: " + escape(shop_details["phone"]), styles["SmallMuted"]))
    story.append(Spacer(1, 9*mm))
    story.append(Table([[Paragraph(f"Bill #{bill['shop_bill_number']:04d}", styles["BillTitle"]),
                         Paragraph(bill["created_at"].strftime("%d %b %Y, %I:%M %p"), styles["RightSmall"])]],
                       colWidths=[105*mm, 61*mm], style=TableStyle([("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LEFTPADDING",(0,0),(-1,-1),0),("RIGHTPADDING",(0,0),(-1,-1),0)])))
    story.append(Paragraph("Customer: " + escape(bill["customer"]), styles["Normal"]))
    story.append(Spacer(1, 8*mm))
    data = [["ITEM", "QTY", "PRICE", "AMOUNT"]]
    for item in items:
        data.append([Paragraph(escape(item["product_name"]), styles["Normal"]), str(item["quantity"]),
                     f"Rs. {float(item['price']):,.2f}", f"Rs. {float(item['price'])*item['quantity']:,.2f}"])
    table = Table(data, colWidths=[86*mm, 16*mm, 32*mm, 32*mm], repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#edf4ef")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.HexColor("#435148")),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"), ("FONTSIZE",(0,0),(-1,-1),9),
        ("ALIGN",(1,0),(-1,-1),"RIGHT"), ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("LEFTPADDING",(0,0),(-1,-1),7), ("RIGHTPADDING",(0,0),(-1,-1),7),
        ("TOPPADDING",(0,0),(-1,-1),8), ("BOTTOMPADDING",(0,0),(-1,-1),8),
        ("LINEBELOW",(0,0),(-1,0),0.6,colors.HexColor("#dce7df")),
        ("LINEBELOW",(0,1),(-1,-1),0.4,colors.HexColor("#e8eeea")),
    ]))
    story.extend([table, Spacer(1, 5*mm)])
    total = Table([["", "", Paragraph("TOTAL", styles["RightSmall"]), f"Rs. {float(bill['total']):,.2f}"]], colWidths=[86*mm,16*mm,32*mm,32*mm])
    total.setStyle(TableStyle([("ALIGN",(2,0),(-1,-1),"RIGHT"),("FONTNAME",(2,0),(-1,-1),"Helvetica-Bold"),("FONTSIZE",(2,0),(-1,-1),12),("TOPPADDING",(0,0),(-1,-1),8)]))
    story.extend([total, Spacer(1, 16*mm), Paragraph("Thank you for your purchase", styles["CenterMuted"])])
    doc.build(story)
    response = make_response(buffer.getvalue())
    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = f"attachment; filename=shop-{shop['id']}-bill-{bill['shop_bill_number']:04d}.pdf"
    return response


@app.errorhandler(Error)
def database_error(error):
    app.logger.error("MySQL connection/database error: %s", error)
    return render_template("database_error.html"), 500


if __name__ == "__main__":
    try:
        initialize_database()
    except Error as exc:
        print("Could not connect to MySQL. Check settings.py and make sure MySQL Server is running.")
        print(exc)
        raise SystemExit(1)
    # Allow other devices on the same trusted LAN to open the app.
    # Keep debug mode off when listening beyond localhost.
    app.run(host="0.0.0.0", port=5000, debug=False)
