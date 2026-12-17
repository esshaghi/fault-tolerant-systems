<div dir="rtl">

# مثال‌های حل‌شده‌ی فصل ۱ — CTMC

[درسنامه](README.md) · [نوت‌بوک‌ها](notebooks) · [آزمایشگاه تعاملی](https://esshaghi.github.io/fault-tolerant-systems/)

در همه‌ی مثال‌ها واحدها یکسان‌اند، زمان‌ها برحسب ساعت است و مقادیر عددی پیش‌فرض عبارت‌اند از:
$\lambda = 10^{-3}\ \mathrm{h^{-1}}$، $\mu = 0.1\ \mathrm{h^{-1}}$، $c=0.95$ و $\lambda_s = 2\times 10^{-4}\ \mathrm{h^{-1}}$.
در نمودارهای حالت، حالت‌های سبز **سالم** و حالت‌های قرمز **خراب**‌اند؛ کمان‌های آبی گذارهای تعمیر را نشان می‌دهند.
ترتیب سطرها و ستون‌های $\mathbf{Q}$ همان ترتیب حالت‌ها از چپ به راست در نمودار است و سیستم همیشه از چپ‌ترین حالت شروع می‌کند.

| راهبرد | مثال‌ها |
|---|---|
| پایه | [۱](#ex1) |
| فعال (داغ) | [۲](#ex2) · [۳](#ex3) · [۴](#ex4) |
| آماده‌به‌کار (سرد و گرم) | [۵](#ex5) · [۶](#ex6) · [۷](#ex7) |
| ترکیبی (هیبرید) | [۸](#ex8) · [۹](#ex9) |
| جمع‌بندی | [مقایسه‌ی راهبردها](#compare) |

---

<a id="ex1"></a>
## مثال ۱ — یک جزء قابل تعمیر

</div>

> **Example 1 (Single repairable component).** A processor board fails at a constant rate $\lambda$ and is repaired at a constant rate $\mu$. It is working at $t=0$. Find the point availability $A(t)$, the steady-state availability $A_{ss}$, and the expected downtime per year for $\lambda = 10^{-3}\,\mathrm{h^{-1}}$ and $\mu = 0.1\,\mathrm{h^{-1}}$.

<div dir="rtl">

**آنچه معلوم است:** نرخ خرابی $\lambda$، نرخ تعمیر $\mu$ و سالم بودن جزء در لحظه‌ی صفر.
**آنچه مجهول است:** $A(t)$، $A_{ss}$ و زمان خرابی سالانه.

![Ex1 state diagram](figures/ex1_diagram.png)

**ماتریس نرخ گذار** (ترتیب: $1, 0$):

$$
\mathbf{Q} = \begin{bmatrix} -\lambda & \lambda \\ \mu & -\mu \end{bmatrix} \tag{1.1}
$$

**حل.** با $\mathbf{p}(0)=[1,\ 0]$ و تبدیل لاپلاس رابطه‌ی $\mathbf{P}(s)=\mathbf{p}(0)(s\mathbf{I}-\mathbf{Q})^{-1}$:

$$
P_1(s) = \frac{s+\mu}{s\,(s+\lambda+\mu)} = \frac{\mu/(\lambda+\mu)}{s} + \frac{\lambda/(\lambda+\mu)}{s+\lambda+\mu} \tag{1.2}
$$

$$
A(t) = p_1(t) = \frac{\mu}{\lambda+\mu} + \frac{\lambda}{\lambda+\mu}\, e^{-(\lambda+\mu)t} \tag{1.3}
$$

$$
A_{ss} = \lim_{t\to\infty} A(t) = \frac{\mu}{\lambda+\mu} = \frac{\mathrm{MTTF}}{\mathrm{MTTF}+\mathrm{MTTR}} \tag{1.4}
$$

ثابت زمانی همگرایی $1/(\lambda+\mu) \approx 9.9\ \mathrm{h}$ است؛ یعنی پس از چند ده ساعت، $A(t)$ عملاً به مقدار ماندگار می‌رسد.

**نتایج عددی**

| کمیت | مقدار |
|---|---:|
| $A(10\ \mathrm{h})$ | 0.993705 |
| $A_{ss}$ | 0.990099 |
| MTTF = MUT | 1000 h |
| MDT | 10 h |
| زمان خرابی سالانه، $(1-A_{ss})\times 8760$ | 86.7 h |

![Ex1 curves](figures/ex1_curves.png)

---

<a id="ex2"></a>
## مثال ۲ — افزونگی فعال: دو واحد موازی داغ بدون تعمیر

</div>

> **Example 2 (Active parallel, no repair).** Two identical units operate simultaneously; the system works as long as at least one unit works. Each unit fails at rate $\lambda$ and there is no repair. Build the CTMC, and find $R(t)$, the MTTF, and $R(1000\,\mathrm{h})$.

<div dir="rtl">

**آنچه معلوم است:** دو واحد فعال با نرخ خرابی $\lambda$، بدون تعمیر، ساختار موازی (1-out-of-2).
**آنچه مجهول است:** $R(t)$، MTTF و $R(1000)$.

حالت‌ها برابر با تعداد واحدهای سالم‌اند. در حالت ۲، **هر دو واحد روشن‌اند** و هرکدام می‌تواند خراب شود، پس نرخ خروج $2\lambda$ است.

![Ex2 state diagram](figures/ex2_diagram.png)

$$
\mathbf{Q} = \begin{bmatrix} -2\lambda & 2\lambda & 0 \\ 0 & -\lambda & \lambda \\ 0 & 0 & 0 \end{bmatrix} \tag{2.1}
$$

**حل.** از معادلات کولموگروف:

$$
\frac{dp_2}{dt} = -2\lambda p_2 \ \Rightarrow\ p_2(t) = e^{-2\lambda t} \tag{2.2}
$$

$$
\frac{dp_1}{dt} = 2\lambda p_2 - \lambda p_1 \ \Rightarrow\ p_1(t) = 2\left(e^{-\lambda t} - e^{-2\lambda t}\right) \tag{2.3}
$$

$$
R(t) = p_2(t) + p_1(t) = 2e^{-\lambda t} - e^{-2\lambda t} \tag{2.4}
$$

برای MTTF، ماتریس بنیادی را تشکیل می‌دهیم:

$$
\mathbf{N} = \left(-\mathbf{Q}_{UU}\right)^{-1} = \begin{bmatrix} 2\lambda & -2\lambda \\ 0 & \lambda \end{bmatrix}^{-1} = \begin{bmatrix} \frac{1}{2\lambda} & \frac{1}{\lambda} \\ 0 & \frac{1}{\lambda} \end{bmatrix} \tag{2.5}
$$

$$
\mathrm{MTTF} = [1\ \ 0]\,\mathbf{N}\,\mathbf{1} = \frac{1}{2\lambda} + \frac{1}{\lambda} = \frac{3}{2\lambda} \tag{2.6}
$$

سطر اول $\mathbf{N}$ نشان می‌دهد که سیستم به‌طور متوسط $1/(2\lambda)$ ساعت در حالت ۲ و $1/\lambda$ ساعت در حالت ۱ می‌ماند. افزودن واحد دوم، MTTF را فقط ۵۰٪ افزایش می‌دهد، چون واحد دوم از ابتدا در حال فرسوده شدن است.

**نتایج عددی**

| کمیت | سیستم موازی | یک واحد |
|---|---:|---:|
| $R(100)$ | 0.990944 | 0.904837 |
| $R(1000)$ | 0.600424 | 0.367879 |
| MTTF | 1500 h | 1000 h |

![Ex2 curves](figures/ex2_curves.png)

---

<a id="ex3"></a>
## مثال ۳ — افزونگی فعال: TMR (رأی‌گیری ۲ از ۳)

</div>

> **Example 3 (TMR).** A triple modular redundant (TMR) system has three identical active modules and a perfect majority voter; it works while at least two modules work. Each module fails at rate $\lambda$, with no repair. Find $R(t)$ and the MTTF, compare them with a single module (simplex), and find the mission time beyond which TMR is *less* reliable than simplex.

<div dir="rtl">

**آنچه معلوم است:** سه ماژول فعال با نرخ $\lambda$، رأی‌دهنده‌ی ایده‌آل، بدون تعمیر.
**آنچه مجهول است:** $R(t)$، MTTF و زمان تقاطع با سیستم تک‌واحدی.

با دومین خرابی، رأی اکثریت از دست می‌رود؛ پس همه‌ی حالت‌های «یک یا صفر ماژول سالم» در یک حالت جاذب $F$ تجمیع می‌شوند.

![Ex3 state diagram](figures/ex3_diagram.png)

$$
\mathbf{Q} = \begin{bmatrix} -3\lambda & 3\lambda & 0 \\ 0 & -2\lambda & 2\lambda \\ 0 & 0 & 0 \end{bmatrix} \tag{3.1}
$$

**حل.** مشابه مثال ۲:

$$
p_3(t) = e^{-3\lambda t}, \qquad p_2(t) = 3\left(e^{-2\lambda t} - e^{-3\lambda t}\right) \tag{3.2}
$$

$$
R_{\mathrm{TMR}}(t) = 3e^{-2\lambda t} - 2e^{-3\lambda t}, \qquad \mathrm{MTTF} = \frac{1}{3\lambda} + \frac{1}{2\lambda} = \frac{5}{6\lambda} \tag{3.3}
$$

برای زمان تقاطع، با $x = e^{-\lambda t}$ قرار می‌دهیم $R_{\mathrm{TMR}} = R_{\mathrm{simplex}}$:

$$
3x^{2} - 2x^{3} = x \ \Rightarrow\ 2x^{2} - 3x + 1 = 0 \ \Rightarrow\ x = \tfrac{1}{2} \ \Rightarrow\ t^{*} = \frac{\ln 2}{\lambda} \approx 693\ \mathrm{h} \tag{3.4}
$$

**نکته‌ی کلیدی:** MTTF سیستم TMR از یک ماژول منفرد **کمتر** است ($833 < 1000$)، اما برای مأموریت‌های کوتاه ($t < t^*$) قابلیت اطمینان بسیار بالاتری دارد. به همین دلیل TMR برای مأموریت‌های کوتاه و بحرانی (مانند پرواز یا سامانه‌های فضایی) یا همراه با تعمیر و یدک (مثال ۹) به کار می‌رود.

**نتایج عددی**

| کمیت | TMR | یک واحد |
|---|---:|---:|
| $R(100)$ | 0.974556 | 0.904837 |
| $R(500)$ | 0.657378 | 0.606531 |
| $R(1000)$ | 0.306432 | 0.367879 |
| MTTF | 833.3 h | 1000 h |

![Ex3 curves](figures/ex3_curves.png)

---

<a id="ex4"></a>
## مثال ۴ — افزونگی فعال با تعمیر

</div>

> **Example 4 (Active parallel with repair).** The system of Example 2 now has a single repair crew that repairs one failed unit at a time with rate $\mu$. Find the steady-state availability, the MTTF (time to the first system failure), the MUT and MDT, and explain why MUT differs from MTTF.

<div dir="rtl">

**آنچه معلوم است:** دو واحد فعال موازی، نرخ خرابی $\lambda$، یک تیم تعمیر با نرخ $\mu$.
**آنچه مجهول است:** $A_{ss}$، MTTF، MUT و MDT.

![Ex4 state diagram](figures/ex4_diagram.png)

$$
\mathbf{Q} = \begin{bmatrix} -2\lambda & 2\lambda & 0 \\ \mu & -(\lambda+\mu) & \lambda \\ 0 & \mu & -\mu \end{bmatrix} \tag{4.1}
$$

**حل — دسترس‌پذیری.** زنجیره از نوع **تولد-مرگ** است؛ بنابراین جریان احتمال از هر برش بین دو حالت مجاور در حالت ماندگار متوازن است:

$$
2\lambda\,\pi_2 = \mu\,\pi_1, \qquad \lambda\,\pi_1 = \mu\,\pi_0 \tag{4.2}
$$

$$
A_{ss} = \pi_2 + \pi_1 = \frac{\mu\,(\mu + 2\lambda)}{\mu^{2} + 2\lambda\mu + 2\lambda^{2}} \tag{4.3}
$$

**حل — MTTF.** حالت ۰ را جاذب می‌کنیم و از تحلیل گام اول، رابطه‌ی (16) درسنامه، استفاده می‌کنیم:

$$
T_2 = \frac{1}{2\lambda} + T_1, \qquad T_1 = \frac{1}{\lambda+\mu} + \frac{\mu}{\lambda+\mu}\,T_2 \tag{4.4}
$$

$$
T_1 = \frac{2\lambda+\mu}{2\lambda^{2}}, \qquad \mathrm{MTTF} = T_2 = \frac{3\lambda+\mu}{2\lambda^{2}} \tag{4.5}
$$

ریشه‌های چندجمله‌ای مشخصه‌ی $\mathbf{Q}_{UU}$، یعنی $s^{2}+(3\lambda+\mu)s+2\lambda^{2}=0$، پاسخ بسته‌ی قابلیت اطمینان را می‌دهند:

$$
R(t) = \frac{s_1 e^{s_2 t} - s_2 e^{s_1 t}}{s_1 - s_2}, \qquad s_{1,2} = \frac{-(3\lambda+\mu) \pm \sqrt{\lambda^{2}+6\lambda\mu+\mu^{2}}}{2} \tag{4.6}
$$

**چرا $\mathrm{MUT} \ne \mathrm{MTTF}$؟** پس از هر خرابی سیستم، تعمیر آن را از حالت ۰ به حالت ۱ (یک واحد سالم) برمی‌گرداند، نه به حالت ۲. پس $\mathrm{MUT} = T_1 = 51{,}000\ \mathrm{h}$، در حالی که $\mathrm{MTTF} = T_2 = 51{,}500\ \mathrm{h}$. همچنین $\mathrm{MDT} = 1/\mu = 10\ \mathrm{h}$.

**نتایج عددی**

| کمیت | مقدار |
|---|---:|
| $A_{ss}$ | 0.999804 |
| MTTF | 51,500 h |
| MUT / MDT | 51,000 h / 10 h |
| $R(1000)$ | 0.980951 |
| زمان خرابی سالانه | 1.72 h |

مقایسه با مثال ۲ نشان می‌دهد که تعمیر، MTTF را از ۱۵۰۰ ساعت به ۵۱٬۵۰۰ ساعت (حدود ۳۴ برابر) می‌رساند.

![Ex4 curves](figures/ex4_curves.png)

---

<a id="ex5"></a>
## مثال ۵ — آماده‌به‌کار سرد با سوئیچ ناقص

</div>

> **Example 5 (Cold standby with coverage).** A primary unit is backed by an identical unpowered (cold) spare, which cannot fail while dormant. When the primary fails, the failure is detected and the spare is switched in successfully with probability $c$ (the *coverage*). Find $R(t)$ and the MTTF, and quantify the loss caused by $c = 0.95$ instead of $c = 1$.

<div dir="rtl">

**آنچه معلوم است:** یک واحد فعال و یک یدک سرد ($\lambda_s=0$)، پوشش $c$، بدون تعمیر.
**آنچه مجهول است:** $R(t)$، MTTF و اثر پوشش ناقص.

نرخ خرابی واحد اصلی $\lambda$ به دو شاخه تقسیم می‌شود: با احتمال $c$ سوئیچ موفق است (نرخ $c\lambda$) و با احتمال $1-c$ سیستم مستقیماً خراب می‌شود (نرخ $(1-c)\lambda$).

![Ex5 state diagram](figures/ex5_diagram.png)

$$
\mathbf{Q} = \begin{bmatrix} -\lambda & c\lambda & (1-c)\lambda \\ 0 & -\lambda & \lambda \\ 0 & 0 & 0 \end{bmatrix} \tag{5.1}
$$

**حل.**

$$
p_2(t) = e^{-\lambda t}, \qquad \frac{dp_1}{dt} = c\lambda\,p_2 - \lambda p_1 \ \Rightarrow\ p_1(t) = c\lambda t\, e^{-\lambda t} \tag{5.2}
$$

$$
R(t) = e^{-\lambda t}\left(1 + c\lambda t\right), \qquad \mathrm{MTTF} = \frac{1}{\lambda} + \frac{c}{\lambda} = \frac{1+c}{\lambda} \tag{5.3}
$$

با $c=1$، یدک سرد MTTF را **دو برابر** می‌کند ($2/\lambda$)، در حالی که یدک داغ (مثال ۲) آن را فقط به $1.5/\lambda$ می‌رساند. اما هر ۱٪ کاهش در پوشش، ۱٪ از MTTF یک واحد را از بین می‌برد؛ به همین دلیل طراحی مدار آشکارسازی و سوئیچ در افزونگی آماده‌به‌کار حیاتی است.

**نتایج عددی**

| کمیت | $c=0.95$ | $c=1$ |
|---|---:|---:|
| $R(1000)$ | 0.717365 | 0.735759 |
| MTTF | 1950 h | 2000 h |

![Ex5 curves](figures/ex5_curves.png)

---

<a id="ex6"></a>
## مثال ۶ — آماده‌به‌کار گرم

</div>

> **Example 6 (Warm standby).** The spare of Example 5 is now kept partially powered (warm) so that it can take over faster; while dormant it fails at rate $\lambda_s$ with $0 \le \lambda_s \le \lambda$. Assume perfect switching. Find $R(t)$ and the MTTF, and show that the model reduces to cold standby when $\lambda_s = 0$ and to hot (active) redundancy when $\lambda_s = \lambda$.

<div dir="rtl">

**آنچه معلوم است:** یک واحد فعال ($\lambda$) و یک یدک گرم ($\lambda_s$)، سوئیچ ایده‌آل، بدون تعمیر.
**آنچه مجهول است:** $R(t)$، MTTF و حالت‌های حدی.

در حالت ۲، هر یک از دو رخداد «خرابی واحد فعال» یا «خرابی یدک خاموش» سیستم را به حالت ۱ می‌برد؛ پس نرخ خروج $\lambda + \lambda_s$ است.

![Ex6 state diagram](figures/ex6_diagram.png)

$$
\mathbf{Q} = \begin{bmatrix} -(\lambda+\lambda_s) & \lambda+\lambda_s & 0 \\ 0 & -\lambda & \lambda \\ 0 & 0 & 0 \end{bmatrix} \tag{6.1}
$$

**حل.**

$$
p_2(t) = e^{-(\lambda+\lambda_s)t}, \qquad p_1(t) = \frac{\lambda+\lambda_s}{\lambda_s}\left(e^{-\lambda t} - e^{-(\lambda+\lambda_s)t}\right) \tag{6.2}
$$

$$
R(t) = e^{-\lambda t} + \frac{\lambda}{\lambda_s}\left(e^{-\lambda t} - e^{-(\lambda+\lambda_s)t}\right) \tag{6.3}
$$

$$
\mathrm{MTTF} = \frac{1}{\lambda+\lambda_s} + \frac{1}{\lambda} = \frac{2\lambda+\lambda_s}{\lambda\,(\lambda+\lambda_s)} \tag{6.4}
$$

**حالت‌های حدی:** با $\lambda_s \to 0$، رابطه‌ی (6.3) به $e^{-\lambda t}(1+\lambda t)$ می‌رسد (سرد ایده‌آل، $\mathrm{MTTF}=2/\lambda$) و با $\lambda_s = \lambda$ به $2e^{-\lambda t}-e^{-2\lambda t}$ (موازی داغ، $\mathrm{MTTF}=1.5/\lambda$). بنابراین آماده‌به‌کار گرم پلی میان دو راهبرد دیگر است.

**نتایج عددی** ($\lambda_s = 0.2\lambda$)

| کمیت | مقدار |
|---|---:|
| $R(500)$ | 0.895126 |
| $R(1000)$ | 0.701306 |
| MTTF | 1833.3 h |

![Ex6 curves](figures/ex6_curves.png)

---

<a id="ex7"></a>
## مثال ۷ — آماده‌به‌کار سرد با تعمیر

</div>

> **Example 7 (Cold standby with repair).** A cold-standby pair with perfect switching has one repair crew (rate $\mu$). A failed unit is repaired and then becomes the new cold spare. Find $A_{ss}$, the MTTF, and the yearly downtime, and compare them with the active pair of Example 4.

<div dir="rtl">

**آنچه معلوم است:** یک واحد فعال و یک یدک سرد، سوئیچ ایده‌آل، یک تیم تعمیر با نرخ $\mu$.
**آنچه مجهول است:** $A_{ss}$، MTTF و زمان خرابی سالانه.

![Ex7 state diagram](figures/ex7_diagram.png)

$$
\mathbf{Q} = \begin{bmatrix} -\lambda & \lambda & 0 \\ \mu & -(\lambda+\mu) & \lambda \\ 0 & \mu & -\mu \end{bmatrix} \tag{7.1}
$$

**حل.** تنها تفاوت با مثال ۴ این است که نرخ خروج از حالت ۲ به جای $2\lambda$ برابر $\lambda$ است (یدک خاموش خراب نمی‌شود). از معادلات برش:

$$
\lambda\,\pi_2 = \mu\,\pi_1, \qquad \lambda\,\pi_1 = \mu\,\pi_0 \ \Rightarrow\ A_{ss} = \frac{\mu\,(\lambda+\mu)}{\lambda^{2}+\lambda\mu+\mu^{2}} \tag{7.2}
$$

$$
T_2 = \frac{1}{\lambda} + T_1, \quad T_1 = \frac{1}{\lambda+\mu} + \frac{\mu}{\lambda+\mu}\,T_2 \ \Rightarrow\ \mathrm{MTTF} = \frac{2\lambda+\mu}{\lambda^{2}} \tag{7.3}
$$

پاسخ بسته‌ی $R(t)$ همان شکل رابطه‌ی (4.6) را دارد، با چندجمله‌ای مشخصه‌ی $s^{2}+(2\lambda+\mu)s+\lambda^{2}=0$.

**نتایج عددی و مقایسه با مثال ۴**

| کمیت | سرد + تعمیر | داغ + تعمیر (مثال ۴) |
|---|---:|---:|
| $A_{ss}$ | 0.999901 | 0.999804 |
| MTTF | 102,000 h | 51,500 h |
| MUT / MDT | 101,000 h / 10 h | 51,000 h / 10 h |
| زمان خرابی سالانه | 0.87 h | 1.72 h |

![Ex7 curves](figures/ex7_curves.png)

---

<a id="ex8"></a>
## مثال ۸ — افزونگی ترکیبی: دو واحد فعال و یک یدک گرم

</div>

> **Example 8 (Mixed: active pair + warm spare).** Two active units work in parallel (the system needs at least one), and a third identical unit waits as a warm spare with dormant failure rate $\lambda_s$. When an active unit fails while the spare is available, the spare is switched in with coverage $c$; an uncovered switch-over loses the spare but the surviving active unit keeps the system up. Find the MTTF and $R(1000\,\mathrm{h})$, and check the result for $c=1$, $\lambda_s=0$.

<div dir="rtl">

**آنچه معلوم است:** دو واحد فعال ($\lambda$)، یک یدک گرم ($\lambda_s$)، پوشش $c$، بدون تعمیر.
**آنچه مجهول است:** MTTF، $R(1000)$ و درستی‌آزمایی در حالت حدی.

**حالت‌ها:** S3 = دو واحد فعال + یدک، S2 = دو واحد فعال بدون یدک، S1 = یک واحد فعال، F = خرابی سیستم.
از S3 سه رخداد ممکن است: خرابی یک واحد فعال با سوئیچ موفق ($2c\lambda$، رفتن به S2)، خرابی یدک خاموش ($\lambda_s$، رفتن به S2) و خرابی یک واحد فعال با سوئیچ ناموفق ($2(1-c)\lambda$، رفتن به S1).

![Ex8 state diagram](figures/ex8_diagram.png)

$$
\mathbf{Q} = \begin{bmatrix} -(2\lambda+\lambda_s) & 2c\lambda+\lambda_s & 2(1-c)\lambda & 0 \\ 0 & -2\lambda & 2\lambda & 0 \\ 0 & 0 & -\lambda & \lambda \\ 0 & 0 & 0 & 0 \end{bmatrix} \tag{8.1}
$$

**حل.** با تحلیل گام اول از انتهای زنجیره:

$$
T_{S1} = \frac{1}{\lambda}, \qquad T_{S2} = \frac{1}{2\lambda} + T_{S1} = \frac{3}{2\lambda} \tag{8.2}
$$

$$
T_{S3} = \frac{1}{2\lambda+\lambda_s} + \frac{2c\lambda+\lambda_s}{2\lambda+\lambda_s}\,T_{S2} + \frac{2(1-c)\lambda}{2\lambda+\lambda_s}\,T_{S1} \tag{8.3}
$$

$$
\mathrm{MTTF} = T_{S3} = \frac{2c\lambda + 6\lambda + 3\lambda_s}{2\lambda\,(2\lambda+\lambda_s)} \tag{8.4}
$$

**درستی‌آزمایی:** با $c=1$ و $\lambda_s=0$، رابطه‌ی (8.4) برابر $8\lambda/(4\lambda^{2}) = 2/\lambda$ می‌شود که با جمع زمان‌های اقامت $\tfrac{1}{2\lambda}+\tfrac{1}{2\lambda}+\tfrac{1}{\lambda}$ سازگار است. $R(t)$ از رابطه‌ی $\mathbf{p}(0)e^{\mathbf{Q}t}$ به‌صورت عددی محاسبه می‌شود؛ پاسخ نمادین آن در نوت‌بوک ۰۳ با SymPy به دست آمده است.

**تفسیر:** این سیستم سه واحد دارد، اما MTTF آن (۱۹۳۲ ساعت) بین سه واحد موازی داغ ($\tfrac{11}{6\lambda} \approx 1833$ ساعت) و سه واحد آماده‌به‌کار سرد ایده‌آل ($3/\lambda = 3000$ ساعت) قرار می‌گیرد. مزیت اصلی آن MTTF نیست، بلکه این است که اولین خرابی **بدون هیچ سوئیچی** توسط زوج فعال پوشانده می‌شود و پوشش ناقص فقط یدک را از دست می‌دهد، نه کل سیستم را.

**نتایج عددی**

| کمیت | مقدار |
|---|---:|
| $R(500)$ | 0.945897 |
| $R(1000)$ | 0.774406 |
| MTTF | 1931.8 h |

![Ex8 curves](figures/ex8_curves.png)

---

<a id="ex9"></a>
## مثال ۹ — افزونگی ترکیبی: TMR با یک یدک سرد و تعمیر

</div>

> **Example 9 (Hybrid redundancy with repair).** A TMR core (2-out-of-3 voting) is backed by one cold spare that replaces the first failed module (perfect switching). One repair crew restores failed modules at rate $\mu$. The system is down when fewer than two modules are active. Find $A_{ss}$, the MTTF, the MUT and MDT, and the yearly downtime.

<div dir="rtl">

**آنچه معلوم است:** سه ماژول فعال با رأی‌گیری ۲ از ۳، یک یدک سرد، سوئیچ ایده‌آل، یک تیم تعمیر با نرخ $\mu$.
**آنچه مجهول است:** $A_{ss}$، MTTF، MUT، MDT و زمان خرابی سالانه.

**حالت‌ها:** S4 = سه ماژول فعال + یدک، S3 = سه ماژول فعال بدون یدک، S2 = دو ماژول فعال (رأی‌گیری هنوز برقرار است)، F = کمتر از دو ماژول (سیستم خراب).

![Ex9 state diagram](figures/ex9_diagram.png)

$$
\mathbf{Q} = \begin{bmatrix} -3\lambda & 3\lambda & 0 & 0 \\ \mu & -(3\lambda+\mu) & 3\lambda & 0 \\ 0 & \mu & -(2\lambda+\mu) & 2\lambda \\ 0 & 0 & \mu & -\mu \end{bmatrix} \tag{9.1}
$$

**حل — دسترس‌پذیری.** زنجیره باز هم تولد-مرگ است:

$$
3\lambda\,\pi_{S4} = \mu\,\pi_{S3}, \qquad 3\lambda\,\pi_{S3} = \mu\,\pi_{S2}, \qquad 2\lambda\,\pi_{S2} = \mu\,\pi_{F} \tag{9.2}
$$

$$
A_{ss} = 1 - \pi_F = \frac{\mu\left(\mu^{2} + 3\lambda\mu + 9\lambda^{2}\right)}{\mu^{3} + 3\lambda\mu^{2} + 9\lambda^{2}\mu + 18\lambda^{3}} \tag{9.3}
$$

**حل — MTTF.** با جاذب کردن $F$ و حل دستگاه سه‌معادله‌ای گام اول (یا رابطه‌ی $\mathbf{p}_U(0)\mathbf{N}\mathbf{1}$):

$$
\mathrm{MTTF} = \frac{21\lambda^{2} + 5\lambda\mu + \mu^{2}}{18\lambda^{3}} \tag{9.4}
$$

**نتایج عددی**

| کمیت | مقدار |
|---|---:|
| $A_{ss}$ | 0.9999825 |
| MTTF | 584,500 h (≈ 66.7 سال) |
| MUT / MDT | 572,722 h / 10 h |
| زمان خرابی سالانه | 0.153 h (≈ 9.2 دقیقه) |

ترکیب پوشاندن فوری TMR، یدک سرد و تعمیر، زمان خرابی سالانه را نسبت به یک جزء منفرد (مثال ۱) حدود ۵۷۰ برابر کاهش می‌دهد.

![Ex9 curves](figures/ex9_curves.png)

---

<a id="compare"></a>
## جمع‌بندی: مقایسه‌ی راهبردهای بدون تعمیر

همه‌ی منحنی‌ها با نرخ خرابی یکسان $\lambda = 10^{-3}\ \mathrm{h^{-1}}$ برای هر واحد فعال رسم شده‌اند.

![Reliability comparison](figures/compare_reliability.png)

![MTTF comparison](figures/compare_mttf.png)

- **TMR** برای مأموریت‌های کوتاه بهترین است، اما MTTF آن از یک واحد کمتر است.
- **یدک سرد** بیشترین MTTF را به ازای دو واحد دارد، به شرط آنکه پوشش نزدیک به یک باشد.
- **یدک گرم** میان سرد و داغ قرار می‌گیرد و $\lambda_s$ جای آن را در این بازه تعیین می‌کند.
- **ترکیبی** پوشاندن بدون تأخیر را با عمر طولانی‌تر حفظ می‌کند و حساسیت سیستم به پوشش ناقص را کم می‌کند.

برای تغییر پارامترها و مشاهده‌ی اثر آن‌ها، از [نوت‌بوک‌ها](notebooks) یا [آزمایشگاه تعاملی](https://esshaghi.github.io/fault-tolerant-systems/) استفاده کنید.

</div>
