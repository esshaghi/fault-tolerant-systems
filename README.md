<div dir="rtl">

# سیستم‌های تحمل‌پذیر خطا (Fault-Tolerant Systems)

مخزن آموزشی درس **سیستم‌های تحمل‌پذیر خطا** برای دانشجویان کارشناسی ارشد و دکتری الکترونیک دیجیتال و معماری کامپیوتر.
هدف این مخزن آن است که هر مبحث نظری درس، همراه با **مثال‌های حل‌شده، شکل، کد قابل اجرا و ابزار تعاملی** ارائه شود تا دانشجو بتواند پارامترها را تغییر دهد و اثر آن را بر قابلیت اطمینان و دسترس‌پذیری سیستم ببیند.

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/esshaghi/fault-tolerant-systems/blob/main/01-CTMC/notebooks/00_CTMC_Basics.ipynb)
[![Interactive Lab](https://img.shields.io/badge/Interactive%20Lab-GitHub%20Pages-2b5d8a)](https://esshaghi.github.io/fault-tolerant-systems/)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT%20%2F%20CC%20BY%204.0-lightgrey)

> زبان توضیحات فارسی است؛ مثال‌ها، کدها و نمودارها به انگلیسی نوشته شده‌اند.

## سرفصل‌ها

| فصل | موضوع | وضعیت |
|:---:|---|:---:|
| ۱ | [زنجیره‌های مارکوف زمان-پیوسته (CTMC) و ماتریس نرخ گذار](01-CTMC/README.md) | ✅ آماده |
| ۲ | مفاهیم پایه: خطا، اشکال، خرابی و معیارهای اتکاپذیری | به‌زودی |
| ۳ | افزونگی سخت‌افزاری: NMR، افزونگی پویا و ترکیبی | به‌زودی |
| ۴ | کدهای تشخیص و تصحیح خطا | به‌زودی |
| ۵ | افزونگی اطلاعات در حافظه و ذخیره‌سازی (RAID) | به‌زودی |
| ۶ | افزونگی زمانی و نرم‌افزاری | به‌زودی |
| ۷ | تخصیص افزونگی (RAP) و بهینه‌سازی قابلیت اطمینان | به‌زودی |

## فصل ۱ در یک نگاه

- **درسنامه:** [`01-CTMC/README.md`](01-CTMC/README.md) — تعریف CTMC، ساخت ماتریس $\mathbf{Q}$، معادلات کولموگروف، قابلیت اطمینان، دسترس‌پذیری، MTTF و ماتریس بنیادی.
- **مثال‌های حل‌شده:** [`01-CTMC/EXAMPLES.md`](01-CTMC/EXAMPLES.md) — نُه مثال با نمودار حالت، ماتریس $\mathbf{Q}$، حل تحلیلی و نتایج عددی؛ شامل راهبردهای **فعال (داغ)**، **آماده‌به‌کار (سرد و گرم)** و **ترکیبی (هیبرید)**.
- **نوت‌بوک‌های تعاملی:** پوشه‌ی [`01-CTMC/notebooks`](01-CTMC/notebooks) — با لغزنده‌های `ipywidgets` برای تغییر $\lambda$، $\mu$، $c$ و $\lambda_s$.
- **آزمایشگاه تحت وب:** [`docs/index.html`](docs/index.html) — بدون نیاز به نصب، در مرورگر و از طریق GitHub Pages.

| نوت‌بوک | محتوا | Colab |
|---|---|:---:|
| `00_CTMC_Basics.ipynb` | مفاهیم پایه، مثال ۱، ساخت $\mathbf{Q}$ دلخواه | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/esshaghi/fault-tolerant-systems/blob/main/01-CTMC/notebooks/00_CTMC_Basics.ipynb) |
| `01_Active_Redundancy.ipynb` | مثال‌های ۲ تا ۴ (موازی داغ، TMR، موازی با تعمیر) | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/esshaghi/fault-tolerant-systems/blob/main/01-CTMC/notebooks/01_Active_Redundancy.ipynb) |
| `02_Standby_Redundancy.ipynb` | مثال‌های ۵ تا ۷ (آماده‌به‌کار سرد، گرم، با تعمیر) | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/esshaghi/fault-tolerant-systems/blob/main/01-CTMC/notebooks/02_Standby_Redundancy.ipynb) |
| `03_Mixed_Redundancy.ipynb` | مثال‌های ۸ و ۹ (ترکیبی) و مقایسه‌ی همه‌ی راهبردها | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/esshaghi/fault-tolerant-systems/blob/main/01-CTMC/notebooks/03_Mixed_Redundancy.ipynb) |

## اجرای محلی

</div>

```bash
git clone https://github.com/esshaghi/fault-tolerant-systems.git
cd fault-tolerant-systems
pip install -r requirements.txt
jupyter lab 01-CTMC/notebooks
```

<div dir="rtl">

برای اطمینان از درستی پاسخ‌ها، همه‌ی نتایج عددی با پاسخ‌های بسته (closed-form) مقایسه می‌شوند:

</div>

```bash
python -m pytest -q                 # numeric results vs. closed-form solutions
python scripts/generate_figures.py  # regenerate every figure in 01-CTMC/figures
```

<div dir="rtl">

## ساختار مخزن

</div>

```text
fault-tolerant-systems/
├── ftsys/                  # Python toolkit (CTMC solver, models, diagrams, widgets)
│   ├── ctmc.py             #   transient / steady-state / MTTF / MUT-MDT
│   ├── models.py           #   the 9 course examples, defined symbolically (SymPy)
│   ├── diagram.py          #   state-transition diagrams and plots
│   └── widgets.py          #   ipywidgets front-end for the notebooks
├── 01-CTMC/
│   ├── README.md           # lecture notes (Persian)
│   ├── EXAMPLES.md         # worked examples with figures and solutions
│   ├── figures/            # generated figures
│   └── notebooks/          # interactive Jupyter notebooks
├── docs/                   # interactive web lab (GitHub Pages)
├── scripts/                # generate_figures.py, build_web_data.py
└── tests/                  # verification against closed-form results
```

<div dir="rtl">

## راه‌اندازی آزمایشگاه تحت وب

در صفحه‌ی مخزن به مسیر **Settings → Pages** بروید و گزینه‌ی *Deploy from a branch* را با شاخه‌ی `main` و پوشه‌ی `/docs` انتخاب کنید. پس از چند دقیقه، آزمایشگاه در نشانی زیر در دسترس خواهد بود:

`https://esshaghi.github.io/fault-tolerant-systems/`

## مجوز

کدها تحت مجوز MIT و محتوای آموزشی (متن و شکل‌ها) تحت مجوز CC BY 4.0 منتشر شده‌اند. استفاده با ذکر منبع آزاد است.

</div>
