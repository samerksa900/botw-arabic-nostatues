# زيلدا BotW بالعربي على Cemu (مفتوح المصدر)

مود للنسخة الأوروبية (Wii U، تحديث v208) على محاكي Cemu 2.6: تعريب، وحذف التماثيل والجنيات الكبيرة، وتغيير الكلمات الدينية.

## التحميل والتثبيت
1. حمل `BotW_Arabic_Installer.exe` من صفحة [Releases](https://github.com/samerksa900/botw-arabic-nostatues/releases/latest).
2. أغلق Cemu، وافتح التطبيق، واضغط تثبيت.
3. لو ما لقى اللعبة لحاله، اختر المجلد اللي فيه اللعبة والتحديث.

**لازم يكون عندك:** نسختك من اللعبة الأوروبية مع تحديث v208، وملفاتها مفكوكة (مجلدات `code` و`content` و`meta`) وغير معدلة. ملفات WUA وWUX ما تشتغل. إضافة DLC اختيارية.

التطبيق ما فيه ملفات من اللعبة: فيه الفروقات فقط، ويركبها على نسختك.

## المحتوى
- `installer/installer.py`: كود تطبيق التثبيت.
- `installer/patchlib.py` و`make_patch.py`: تركيب الفروقات وتجهيزها.
- `build_app.bat`: يبني التطبيق (exe).
- `arabic_nostatues_build/build_hesham.py` و`build.sh`: بناء النصوص العربية.
- `arabic_nostatues_build/rules*.py`: قواعد تغيير الكلمات. عدلها لو تبي كلمات ثانية.
- `arabic_nostatues_build/patch_ArabicNumbers.asm`: باتش Cemu يصلح الأرقام المعكوسة.
- `arabic_nostatues_build/tools/`:
  - `round5_all_idols.py`: يحذف التماثيل وتصادمها وذكرى التمثال.
  - `round6_no_fairies.py`: يخفي الجنيات الكبيرة ومالانيا.
  - `round8_open_cursed_statue.py`: يحذف تمثال حصن هاتينو ويخلي القبو مفتوحا (يحتاج DLC).
  - `bonfire_sword.py`: نار وسيف مكان محطات الترقية.
  - `gerudo_free_entry.py`: دخول مدينة الجرودو بأي ملابس.
  - `religion_scan.py` و`tagaudit.py`: فحص النصوص.
  - الباقي سكربتات قديمة أو للفحص. بعضها يكتب على الحزمة المركبة في Cemu مباشرة، فاقرأ السكربت قبل ما تشغله.

## المتطلبات
- ويندوز، وPython 3.11، وffmpeg، ثم `pip install -r requirements.txt`.
- نسختك أنت من اللعبة (Game + Update + DLC).
- حزمة المود نفسها. ثبتها بالتطبيق وانسخها من `graphicPacks` في مجلد Cemu.
- لبناء النصوص من الصفر: ملف ترجمة هشام، وحزمة التعريب القديمة، وحزمة No Statues (المسارات في `build.sh`).

## ترتيب المجلدات
```
BOTW_ROOT/
  games/   مجلدات اللعبة، بأسمائها الأصلية من Cemu
  mods/    محتوى هذا المستودع
```
أو حدد المجلد بمتغير البيئة `BOTW_ROOT`.

## البناء
شغل الأوامر من داخل `arabic_nostatues_build`:
1. `bash build.sh`، ولازم ينتهي بـ `leftover 0`.
2. انسخ `hesham_out/Bootup_EUen.pack` إلى `content/Pack` في الحزمة.
3. لو غيرت سكربتات التماثيل أو الجنيات، شغلها على الحزمة بهذا الترتيب:
   - `python tools/round5_all_idols.py مسار_الحزمة`
   - `python tools/round6_no_fairies.py مسار_الحزمة`
   - `python tools/round8_open_cursed_statue.py مسار_الحزمة`
4. حط الحزمة في `installer/payload/BreathOfTheWild_Arabic_NoStatues` وشغل `build_app.bat`.

## الحقوق
- الكود برخصة MIT (ملف `LICENSE`): استخدمه وعدله وانشره.
- الرخصة ما تشمل الترجمة ولا اللعبة. الترجمة الأصلية لهشام، واللعبة وملفاتها ملك Nintendo.
- التطبيق فيه فروقات فقط. لا تنشر الحزمة الجاهزة نفسها، لأن فيها ملفات معدلة من اللعبة.
