#!/usr/bin/env python3
"""Build Viyad teacher/student accounts data and per-class credential pages."""
import html
import json
import os
import re
import sys

SRC = "/home/negan/Downloads/school-credentials/send_teacher"
OUT = "/home/negan/Viyad_account"
PASSWORD = "123456"

# نگاشت خوانای فارسی -> انگلیسی برای همهٔ اجزای نام‌های موجود در فایل‌های مدرسه.
NAMES = {
    "آبکار": "abkar", "آراد": "arad", "آراز": "araz", "آرتا": "arta", "آرتین": "artin",
    "آرش": "arash", "آرشام": "arsham", "آرمان": "arman", "آرمین": "armin", "آریا": "aria",
    "آسایش": "asayesh", "آقا": "agha", "آل": "al", "آوش": "avash", "ئی": "ei",
    "ابراهیمی": "ebrahimi", "احمدخانی": "ahmadkhani", "ادبی": "adabi", "اربابی": "arababi",
    "اردلان": "ardalan", "ارسلان": "arsalan", "ارشیا": "arshia", "ارمیا": "ermia",
    "استادی": "ostadi", "اسحقی": "eshaghi", "اسدی": "asadi", "اسماعیل": "esmaeil",
    "اشکان": "ashkan", "اصدیق": "asdigh", "اصغری": "asghari", "اصفهانیان": "isfahanian",
    "اصل": "asl", "ال": "al", "الاسلامی": "aleslami", "اله": "elah", "امید": "omid",
    "امیدرضا": "omidreza", "امیر": "amir", "امیراشکان": "amirashkan", "امیرحسین": "amirhossein",
    "امیررضا": "amirreza", "امیرسالارموسوی": "amirsalarmousavi", "امیرعباس": "amirabbas",
    "امیرعلی": "amirali", "امیرکیان": "amirkeyan", "امیری": "amiri", "اکبرشریف": "akbarsharif",
    "اکبری": "akbari", "ایازی": "ayazi", "باراد": "barad", "باقری": "bagheri",
    "بختیاری": "bakhtiari", "بردیا": "bardia", "بزرگواری": "bozorgvari", "بنیامین": "binyamin",
    "بهراد": "behrad", "بهره": "behre", "بهمنی": "bahmani", "بیجندی": "bijandi",
    "بیدگلی": "bidgoli", "بیرام": "biram", "بیک": "bik", "بیگی": "beigi",
    "جباری": "jabari", "جعفرپور": "jafarpour", "جمشید": "jamshid", "جندقی": "jondaghi",
    "جنگی": "jangi", "حاجی": "haji", "حسام": "hesam", "حسن": "hasan", "حسنی": "hasani",
    "حسین": "hossein", "حسینی": "hosseini", "حلوایی": "halvaei", "حیدر": "heidar",
    "خان": "khan", "خطیبی": "khatibi", "خلیلی": "khalili", "خواه": "khah",
    "دارابی": "darabi", "داغی": "daghi", "دانیال": "danial", "دریایی": "daryaei",
    "دهقانی": "dehghani", "دوست": "doust", "ذاکری": "zakeri", "راد": "rad",
    "رادمان": "radman", "رادوین": "radvin", "رادین": "radin", "راستین": "rastin",
    "رجایی": "rajaee", "رجبی": "rajabi", "رحمتی": "rahmati", "رزاقی": "razaqi",
    "رشید": "rashid", "رضاقلی": "rezagholi", "رضایی": "rezaei", "رضوان": "rezvan",
    "رفیعی": "rafiei", "رهام": "roham", "زاده": "zadeh", "زادگان": "zadegan",
    "زاهدی": "zahedi", "زرگران": "zargaran", "زرین": "zarin", "زند": "zand",
    "زندی": "zandi", "زندیه": "zandieh", "سادات": "sadat", "ساز": "saz", "سام": "sam",
    "سامان": "saman", "سامیار": "samyar", "سراجی": "saraji", "سرت": "serat",
    "سعادتمند": "saadatmand", "سلطانی": "soltani", "سلیمیان": "salimian", "سهیل": "soheil",
    "سپاهی": "sepahi", "سید": "seyed", "سیدعلی": "seyedali",
    "سیدمحمدطاهارشید": "seyedmohammadtaharashid", "سیدکیان": "seyedkeyan", "سیدی": "seyedi",
    "سیف": "seif", "شاه": "shah", "شاکری": "shakeri", "شایان": "shayan", "شجری": "shajari",
    "شروین": "shervin", "شعرباف": "shahrbaf", "شفیعی": "shafiei", "شهریار": "shahriar",
    "شور": "shour", "شیرخوان": "shirkhvan", "صابری": "saberi", "صامتی": "sameti",
    "صدیق": "sedigh", "صفایی": "safaei", "صفری": "safari", "صمدی": "samadi",
    "طالبی": "talebi", "طاهری": "taheri", "عابدی": "abedi", "عباسی": "abbasi",
    "عبدالحسینی": "abdolhosseini", "عبدالهی": "abdollahi", "عرشیا": "arshia",
    "عرفان": "erfan", "عطایی": "ataei", "علی": "ali", "علیرضا": "alireza",
    "علیزاده": "alizadeh", "غفاری": "ghafari", "غلامحسینی": "gholamhosseini",
    "غلامزاده": "gholamzadeh", "غلامی": "gholami", "فدوی": "fadavi", "فراهانی": "farahani",
    "فرجی": "faraji", "فرهاد": "farhad", "فرهادلو": "farhadloo", "فروغی": "foroughi",
    "فهیمی": "fahimi", "فکر": "fekr", "فکوری": "fakouri", "فیروز": "firouz",
    "قانی": "ghani", "قراباغی": "gharabaghi", "قربان": "ghorban", "قره": "ghareh",
    "قمی": "qomi", "لی": "li", "مالکی": "maleki", "مانیار": "maniyar", "متین": "matin",
    "مجد": "majd", "مجید": "majid", "محبعلی": "mohbeali", "محمد": "mohammad",
    "محمدآرش": "mohammadarash", "محمداحسان": "mohammadahsan", "محمدامین": "mohammadamin",
    "محمدحسین": "mohammadhossein", "محمدرادین": "mohammadradin", "محمدرضا": "mohammadreza",
    "محمدزاده": "mohammadzadeh", "محمدسعادتمند": "mohammadsaadatmand", "محمدسین": "mohammadsin",
    "محمدشایان": "mohammadshayan", "محمدصالح": "mohammadsaleh", "محمدطاها": "mohammadtaha",
    "محمدقاسم": "mohammadghasem", "محمدمحسن": "mohammadmohsen", "محمدمعین": "mohammadmoein",
    "محمدمهدی": "mohammadmahdi", "محمدمهراد": "mohammadmehrad", "محمدنیکان": "mohammadnikan",
    "محمدپرهام": "mohammadparham", "محمدکیان": "mohammadkeyan", "محمدی": "mohammadi",
    "محمدیاسین": "mohammadyasin", "محممدعرفان": "mohammaderfan", "محمود": "mahmoud",
    "مختار": "mokhtar", "مرادی": "moradi", "مردانی": "mardani", "مشائی": "mashaei",
    "مطلق": "motlagh", "معماریان": "memarian", "معین": "moein", "ملائی": "malaei",
    "ملاغلام": "malagholam", "مند": "mand", "منش": "manesh", "مهدی": "mahdi",
    "مهدیار": "mahdiyar", "مهراد": "mehrad", "مهران": "mehran", "مهرداد": "mehrdad",
    "مهره": "mohre", "مهیار": "mahyar", "موسوی": "mousavi", "مولایی": "molaei",
    "مومن": "momen", "میر": "mir", "میرزا": "mirza", "میرزائی": "mirzaei", "نادی": "nadi",
    "ناطقی": "nateghi", "نبودی": "naboudi", "نجفی": "najafi", "نسب": "nasab",
    "نعمتی": "nemati", "نوا": "nava", "نوروزی": "norouzi", "نژاد": "nejad",
    "نژادلطفی": "nejadlotfi", "نیا": "nia", "نیهاد": "nihad", "نیک": "nik",
    "نیکان": "nikan", "نیکداد": "nikdad", "هامون": "hamoun", "هانی": "hani",
    "همپایی": "hampaei", "هومن": "houman", "وفائی": "vafaei", "پارسا": "parsa",
    "پارمید": "parmid", "پاک": "pak", "پدرام": "pedram", "پرهام": "parham",
    "پرور": "parvar", "پور": "pour", "پوست": "poust", "چهره": "chehre", "کارن": "karen",
    "کاظمی": "kazemi", "کرمانی": "kermani", "کریمی": "karimi", "کسری": "kasra",
    "کلامی": "kalami", "کوروش": "kourosh", "کچوئی": "kachouei", "کیارش": "kiarash",
    "کیانمهر": "kianmehr", "گزلخانی": "gozalkhani", "یاری": "yari", "یاسین": "yasin",
    "یزدی": "yazdi", "یعقوبی": "yaghoubi", "یوسف": "yousef", "یونا": "yona",
}

# ترتیب حلقه‌های کلاس در سایت با کد پوشه.
CLASS_CODES = {}


def parse_students(path):
    src = open(path, encoding="utf-8").read()
    rows = re.findall(r"<tr data-k=\"[^\"]*\">(.*?)</tr>", src, re.S)
    students = []
    for row in rows:
        name_m = re.search(r'<td class="nm"[^>]*>(.*?)<span', row, re.S)
        if not name_m:
            continue
        name = html.unescape(re.sub(r"<[^>]+>", " ", name_m.group(1)))
        name = re.sub(r"\s+", " ", name).strip()
        students.append(name)
    return students


def parse_class_title(src):
    m = re.search(r"📚\s*([^<]+?)\s*<span", src)
    return html.unescape(m.group(1)).strip() if m else ""


def english_name(persian):
    tokens = [t for t in re.split(r"[\s\u200c]+", persian) if t and t != "-"]
    parts = []
    for tok in tokens:
        # نام‌های چسبیده (مثل امیرسالارموسوی) با تقسیم به اجزای شناخته‌شده.
        if tok in NAMES:
            parts.append(NAMES[tok])
            continue
        remaining, buf = tok, []
        while remaining:
            for size in range(len(remaining), 1, -1):
                chunk = remaining[:size]
                if chunk in NAMES:
                    buf.append(NAMES[chunk])
                    remaining = remaining[size:]
                    break
            else:
                buf.append(remaining[0])
                remaining = remaining[1:]
        parts.append("".join(buf))
    return ".".join(parts)


def main():
    os.makedirs(OUT, exist_ok=True)
    folders = [
        f for f in sorted(os.listdir(SRC))
        if f != "معلم" and os.path.isdir(os.path.join(SRC, f))
    ]
    teacher_usernames = set()
    parsed = []
    for folder in folders:
        code, _, rest = folder.partition("-")
        username, _, full_name = rest.partition("-")
        username = username.strip().lower()
        teacher_usernames.add(username)
        full = os.path.join(SRC, folder)
        src = open(os.path.join(full, "شماره-اولیا.html"), encoding="utf-8").read()
        parsed.append({
            "code": code,
            "folder": folder,
            "classTitle": parse_class_title(src),
            "teacherName": (full_name or username).strip(),
            "teacherUsername": username,
            "teacherPassword": PASSWORD,
            "studentNames": parse_students(os.path.join(full, "شماره-اولیا.html")),
        })

    used = set(teacher_usernames)
    for c in parsed:
        students = []
        for persian in c["studentNames"]:
            base = english_name(persian) or "student"
            base = re.sub(r"[^a-z0-9.]+", "", base.lower()).strip(".")
            base = base[:32].strip(".")
            username, n = base, 2
            while username in used:
                username = f"{base}{n}"
                n += 1
            used.add(username)
            students.append({"name": persian, "username": username, "password": PASSWORD})
        c["students"] = students

    data = {"password": PASSWORD, "generatedFrom": SRC, "classes": parsed}
    with open(os.path.join(OUT, "seed-data.json"), "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)

    for c in parsed:
        print(c["code"], c["classTitle"], "|", c["teacherUsername"], "|", len(c["students"]))
        for s in c["students"][:4]:
            print("   ", s["name"], "->", s["username"])
    print("total", sum(len(c["students"]) for c in parsed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
