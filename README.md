![Banner](screenshots/repo_banner.png)

# Mega Man X4 — Arabic Localization (تعريب ميجا مان إكس 4)

[![Release](https://img.shields.io/github/v/release/gn754061-design/mega-man-x4-arabic?label=Download%20BPS%20Patch&color=blue)](https://github.com/gn754061-design/mega-man-x4-arabic/releases/latest)
[![Platform](https://img.shields.io/badge/Platform-PS1-informational.svg)]()
[![Language: Arabic](https://img.shields.io/badge/Language-Arabic%20%D8%A7%D9%84%D8%B9%D8%B1%D8%A8%D9%8A%D8%A9-gold.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

تعريب عربي متكامل وهندسة عكسية للنسخة الأصلية من لعبة **Mega Man X4** لجهاز **PlayStation 1 (PS1 — SLUS-00561)** — *ليست نسخة الـ Recomp* — يتضمن ترجمة عربية احترافية كاملة لحملتي **X** و **Zero** (**104** رسالة)، خط عربي متصل واضح بدقة **16×16** مع تظليل 4bpp أصيل وترتيب nibbles مطابق لعتاد PS1 وحفظ كامل للخط الإنجليزي للقوائم (`0x40..0x8D`)، محرك عرض عربي أصيل من اليمين إلى اليسار (**Native MIPS RTL**) مدمج داخل `SLUS_005.61`، ورقعة **BPS1** قانونية قياسية (**45.7 KB** فقط) متحقّق منها بايتاً ببايت.

Comprehensive Arabic fan translation, crisp 16×16 shaded cursive Arabic font atlas (hardware-accurate PS1 4bpp nibble order, preserving the original English font range `0x40..0x8D` for menus/HUD), native MIPS RTL dialogue engine patch in `SLUS_005.61`, full localization & verification tooling, and a spec-compliant legal **BPS1** delta patch (**45.7 KB**) for the original PlayStation 1 release of *Mega Man X4* (USA, `SLUS-00561`).

---

## 📸 معاينات الخط والحوار العربي / Font Atlas & RTL Dialogue Previews

| أطلس الخط العربي 16×16 (`LOAD_U.ARC`) | محاكاة صندوق الحوار — حملة X |
|:---:|:---:|
| <img src="previews/live_atlas_preview.png" width="320" alt="أطلس الخط العربي 16x16" /><br><sub>**أطلس الخط العربي الكامل (PS1 4bpp):** حفظ 100% لأيقونات الأزرار والإنجليزية (`0x00..0x8D`) + 120 شكلاً عربياً واضحاً ومظللاً في الخانات الآمنة (`0x8E..0xFE` و `0x39..0x3F`)</sub> | <img src="previews/simulated_rtl_msg00_p00.png" width="380" alt="معاينة حوار الغابة الممطرة" /><br><sub>**الغابة الممطرة:** عرض عربي أصيل من اليمين لليسار بخط متصل واضح مع تظليل 4bpp متطابق مع أسلوب Capcom</sub> |

| محاكاة حوار المقر الرئيسي + أرقام LTR | محاكاة حوار الفضاء الرقمي (`step = -10px`) |
|:---:|:---:|
| <img src="previews/simulated_rtl_msg30_p00.png" width="380" alt="معاينة حوار المقر الرئيسي" /><br><sub>**المقر الرئيسي:** أرقام إنجليزية حادة وواضحة تماماً (`5567`) بترتيب LTR الصحيح داخل النص العربي دون أي تداخل</sub> | <img src="previews/simulated_rtl_msg01_p00.png" width="380" alt="معاينة حوار الفضاء الرقمي" /><br><sub>**خطوة العرض `-10px`:** تباعد متوازن مع ضبط عرض الحروف العريضة (`س ش ص ض ف ق ي`) ونقاط واضحة 100%</sub> |

---

## 🌟 مميزات المشروع / Project Highlights

1. **النسخة الأصلية لـ PlayStation 1 (`SLUS-00561`) — وليست نسخة Recomp:**
   - يعمل الباتش مباشرة على صورة القرص الأصلية (`Megaman X4.bin`) ويمكن تشغيله على أي محاكي PS1 قياسي مثل **DuckStation** أو **RetroArch** أو **PCSX-Redux** أو على الجهاز الأصلي.
2. **محرك RTL أصيل بلغة MIPS داخل `SLUS_005.61`:**
   - تعديل 4 تعليمات MIPS في ملف التشغيل الرئيسي ليبدأ رسم الحوار من يمين الإطار (`X = 104` / `0x0068`) ويتحرك نحو اليسار بمقدار `-10` بكسل (`0xFFF6`) لكل حرف، مما يمنح الحروف العربية والأرقام الإنجليزية (`5567`) مساحة مريحة بلا تداخل، مع الحفاظ التام على أعلام التحكم الأصلية (`0x0800` boxLow، `0x4000` سطر جديد، `0x2000` صفحة جديدة، `0x8000` نهاية الرسالة).
3. **خط عربي متصل 16×16 بترميز PS1 4bpp أصيل وحفظ كامل للقوائم الإنجليزية:**
   - حقن 120 شكلاً عربياً واضحاً (`Tahoma Bold 11`) مع تظليل 4bpp + ظل سفلي `1px` وترتيب nibbles مطابق تماماً لعتاد PS1 (`even x = low nibble`, `odd x = high nibble`) داخل `ARC/LOAD_U.ARC` (العضو `0x00010001`)، مع إبقاء نطاق الإنجليزية والأرقام والأيقونات (`0x00..0x8D`) سليماً **100%**.
4. **ترجمة عربية احترافية كاملة للحملتين (`104` رسالة):**
   - تعريب جميع حوارات حملة **X** (`ARC/PL00_U.ARC` — 55 رسالة) وحملة **Zero** (`ARC/PL01_U.ARC` — 49 رسالة) بفصحى سلسة وموحّدة المصطلحات، مع عكس تلقائي للأرقام المضمّنة لتُقرأ بشكل سليم من اليسار لليمين.
5. **رقعة BPS1 قانونية صغيرة ومتحقّق منها (`46,820` بايت):**
   - تُنتج أداة `tools/generate_bps.py` رقعة **BPS1** قياسية بحجم **45.7 KB** متحقّق منها عكسياً بايتاً ببايت عبر القرص البالغ 592 ميجابايت.

---

## 🎯 التحقق من القرص الأصلي وتطبيق الباتش / Patching Guide

الرقعة المرفقة متوفرة بصيغة **BPS1 (Beat Patch System)** القياسية وتحتوي حصراً على فروقات بايتات ثنائية (45.7 KB) دون أي ملفات قرص أو بيانات محمية بحقوق النشر.

### 1. بيانات القرص الأصلي النظيف (USA Base Disc — `SLUS-00561`):
- **الملف:** `Mega Man X4 (USA).bin` (`Megaman X4.bin`)
- **الحجم:** `592,217,136` بايت
- **CRC-32:** `84774766`
- **SHA-1:** `26FFE24A79384B24AF7571674251EE575E889B38`
- **SHA-256:** `3CEAB06AC99ADD4035F912188BCBF5B16C02056F46A33D38FF0C8DBCE6CB613B`

### 2. طريقة تطبيق الباتش:
1. استخدم برنامج **Floating IPS (FLIPS)** أو **Rom Patcher JS** (في المتصفح).
2. اختر ملف القرص الأصلي النظيف (`Megaman X4.bin` — CRC-32 `84774766`).
3. طبّق الباتش: [patches/MegaManX4_Arabic.bps](patches/MegaManX4_Arabic.bps) (أو حمّله من صفحة [Releases](../../releases)).
4. سينتج القرص المعرّب النهائي (احتفظ بملف `.cue` الأصلي بجانبه للتشغيل على المحاكي):
   - **الحجم:** `592,217,136` بايت (مطابق تماماً)
   - **CRC-32:** `CB030B1B`
   - **SHA-1:** `3933D159D49971B5B442E753C02B9663A33ADF42`
   - **SHA-256:** `C1E34244418C26439AAD8B58AB3BB93142C589539076FF5D3ACAE7BD4F16EBD1`

---

## 🛠️ هيكلية المستودع / Repository Layout

```text
mega-man-x4-arabic/
├── data/                 # جداول الترميز، خرائط الجليفات، ودفعات الترجمة
├── docs/                 # التوثيق الفني (CODEC.md, FONT.md, GLOSSARY.md, QA_REPORT.md, ...)
├── patches/              # رقعة BPS1 القياسية المتحقّق منها (MegaManX4_Arabic.bps — 44.4 KB)
├── previews/             # أطلس الخط العربي 16×16 ومعاينات محاكاة الحوارات RTL
├── scripts/              # سكربتات بناء الكتالوج وتشكيل العربية
├── tools/                # أدوات بناء الخط والحوارات، تعديل SLUS_005.61، توليد BPS1، والتحقق
├── translation/          # كتالوج الترجمة العربية (104 رسالة بدون النصوص الإنجليزية الأصلية)
├── DELIVERY.md           # ملاحظات التسليم الفني
├── STATUS.md             # الحالة النهائية وبصمات التحقق
├── LICENSE               # ترخيص MIT للمشروع
├── README.md
└── requirements.txt      # متطلبات بايثون
```

---

## ⚖️ إخلاء مسؤولية قانوني / Legal Disclaimer

هذا المشروع عبارة عن عمل تعريب غير تجاري ومفتوح المصدر موجّه لهواة ومجتمع ألعاب الريترو.
**المستودع لا يحتوي على أي صور أقراص (`.bin` / `.iso`) أو ملفات تشغيل أصلية أو أصول من نسخة Recomp أو مواد محمية بحقوق النشر.**
جميع الحقوق والعلامات التجارية للعبة *Mega Man X4* مملوكة لشركة **Capcom**. لاستخدام الباتش يجب أن تمتلك نسختك القانونية الأصلية من اللعبة.

---

## 📜 الترخيص / License

جميع الأدوات البرمجية، السكربتات، وملفات الترجمة المنشأة في هذا المستودع مرخصة تحت ترخيص **MIT License** (انظر [LICENSE](LICENSE)).
