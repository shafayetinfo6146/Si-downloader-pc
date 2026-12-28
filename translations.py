"""Interface texts. Every language has the same lines and the same "|" places as KEYS.
Apart from Bengali these are machine translations that no native speaker has checked yet."""

KEYS = """Tasks|File|Downloads|View|Help
Add URL|Open folder|Quit|Open|Progress|Resume|Stop|Remove|Move to vault|Stop all|Start queue|Stop queue|New queue|Delete queue|Remove finished|Vault|Scheduler|Options|Add to browser|Keyboard shortcuts|Report a problem|About|Delete|Delete finished|Add to queue|Remove from queue|Move up|Move down|Copy address
All downloads|Video|Music|Programs|Compressed|Documents|Torrents|Other|Unfinished|Finished|Main queue
File name|Size|Status|Time left|Transfer rate|Added
Queued|Waiting|Scheduled|Downloading|Stopped|Done|Failed|In vault|Already downloaded
Address|Video quality|Audio language|Whole playlist|Queue|Download now|Download later|Cancel|Open .torrent|Download|Choose files
The address must start with http://, https:// or ftp://
Remove {n} from the list? Files stay on the PC.
Name of the queue:|Select a queue on the left first (not the main one)|Delete this queue? Its downloads stay in the list.
Save to|Speed limit KB/s (0 = none)|Connections per file (1-16)|Queue: files at once (1-8)|Torrent: share for minutes after finishing|Browse|Default video quality|Start with Windows|Theme|Same as Windows|Light|Dark|Limit speed only while I use the PC|Language (after restart)|Show a progress window when a download starts|Check the numbers|OK
Use the schedule|Start download at (HH:MM)|Stop download at (empty = never)|Date for Once (YYYY-MM-DD)|Daily on:|Once|Mon|Tue|Wed|Thu|Fri|Sat|Sun|When the queue finishes|Nothing|Shut down|Sleep|Hibernate|Exit|Apply|Check the times, the date and the days|Queue finished|{action} in {n} seconds
New password (if forgotten, files are lost):|Vault password:|Type it again:|Passwords do not match|Wrong password|Select finished downloads first|Move back to downloads
{n} downloads|Queue running|Open / Progress|Select all|Move up / Move down|Right-click menu|Move between parts|Close a window|Show
Close|Connections|Parts|Files|Peers|Trackers|Pieces|Downloaded|Speed|Has|Down|Up|Program|Set
Toolbar|Categories|Status bar|Columns|Language|Restart the app to change the language."""

TABLES = {}

TABLES["bn"] = """কাজ|ফাইল|ডাউনলোড|দেখুন|সাহায্য
লিংক যোগ|ফোল্ডার খুলুন|বন্ধ করুন|খুলুন|অগ্রগতি|আবার শুরু|থামান|সরান|ভল্টে রাখুন|সব থামান|কিউ চালু|কিউ বন্ধ|নতুন কিউ|কিউ মুছুন|শেষ হওয়া সরান|ভল্ট|শিডিউল|সেটিংস|ব্রাউজারে যোগ করুন|কিবোর্ড শর্টকাট|সমস্যা জানান|পরিচিতি|মুছুন|শেষ হওয়া মুছুন|কিউতে দিন|কিউ থেকে সরান|ওপরে নিন|নিচে নিন|লিংক কপি
সব ডাউনলোড|ভিডিও|গান|প্রোগ্রাম|জিপ ফাইল|ডকুমেন্ট|টরেন্ট|অন্যান্য|অসমাপ্ত|সম্পন্ন|মূল কিউ
ফাইলের নাম|সাইজ|অবস্থা|বাকি সময়|গতি|যোগের সময়
কিউতে|অপেক্ষায়|শিডিউল করা|নামছে|থামানো|সম্পন্ন|ব্যর্থ|ভল্টে|আগেই নামানো হয়েছে
লিংক|ভিডিওর মান|অডিওর ভাষা|পুরো প্লেলিস্ট|কিউ|এখনই নামান|পরে নামান|বাতিল|.torrent খুলুন|নামান|ফাইল বাছুন
লিংক http://, https:// বা ftp:// দিয়ে শুরু হতে হবে
তালিকা থেকে {n}টা সরাবেন? ফাইল পিসিতে থাকবে।
কিউর নাম:|আগে বাঁ দিক থেকে কিউ বাছুন (মূল কিউ নয়)|কিউটা মুছবেন? ডাউনলোডগুলো তালিকায় থাকবে।
সেভ হবে|গতির সীমা KB/s (0 = নেই)|প্রতি ফাইলে সংযোগ (1-16)|কিউ: একসাথে কয়টা (1-8)|টরেন্ট: শেষে কত মিনিট শেয়ার|বাছুন|ডিফল্ট ভিডিওর মান|Windows-এর সাথে চালু|রং|Windows-এর মতো|সাদা|ডার্ক|শুধু আমি পিসিতে থাকলে গতি সীমিত করুন|ভাষা (আবার চালু করলে)|ডাউনলোড শুরু হলে অগ্রগতির জানালা দেখাও|সংখ্যাগুলো দেখুন|ঠিক আছে
শিডিউল ব্যবহার করুন|শুরুর সময় (HH:MM)|থামার সময় (খালি = থামবে না)|একবারের তারিখ (YYYY-MM-DD)|প্রতি সপ্তাহে:|একবার|সোম|মঙ্গল|বুধ|বৃহঃ|শুক্র|শনি|রবি|কিউ শেষ হলে|কিছু না|পিসি বন্ধ|স্লিপ|হাইবারনেট|অ্যাপ বন্ধ|প্রয়োগ করুন|সময়, তারিখ আর দিন দেখুন|কিউ শেষ|{n} সেকেন্ডে {action}
নতুন পাসওয়ার্ড (ভুলে গেলে ফাইল হারাবে):|ভল্টের পাসওয়ার্ড:|আবার লিখুন:|পাসওয়ার্ড মিলছে না|ভুল পাসওয়ার্ড|আগে শেষ হওয়া ডাউনলোড বাছুন|ডাউনলোডে ফিরিয়ে আনুন
{n}টা ডাউনলোড|কিউ চলছে|খোলা / অগ্রগতি|সব বাছুন|ওপরে / নিচে নিন|ডান-ক্লিক মেনু|এক অংশ থেকে আরেক অংশে|জানালা বন্ধ|দেখান
বন্ধ|সংযোগ|অংশ|ফাইল|পিয়ার|ট্র্যাকার|টুকরো|নেমেছে|গতি|আছে|নামছে|উঠছে|প্রোগ্রাম|সেট
টুলবার|বিভাগ|স্ট্যাটাস বার|কলাম|ভাষা|ভাষা বদলাতে অ্যাপটা আবার চালু করুন।"""

TABLES["hi"] = """कार्य|फ़ाइल|डाउनलोड|देखें|सहायता
URL जोड़ें|फ़ोल्डर खोलें|बाहर निकलें|खोलें|प्रगति|फिर शुरू करें|रोकें|हटाएँ|तिजोरी में रखें|सब रोकें|कतार शुरू करें|कतार रोकें|नई कतार|कतार मिटाएँ|पूरे हुए हटाएँ|तिजोरी|शेड्यूलर|विकल्प|ब्राउज़र में जोड़ें|कीबोर्ड शॉर्टकट|समस्या बताएँ|परिचय|मिटाएँ|पूरे हुए मिटाएँ|कतार में जोड़ें|कतार से हटाएँ|ऊपर ले जाएँ|नीचे ले जाएँ|पता कॉपी करें
सभी डाउनलोड|वीडियो|संगीत|प्रोग्राम|संपीड़ित|दस्तावेज़|टोरेंट|अन्य|अधूरे|पूरे|मुख्य कतार
फ़ाइल का नाम|आकार|स्थिति|शेष समय|गति|जोड़ा गया
कतार में|प्रतीक्षा में|निर्धारित|डाउनलोड हो रहा है|रुका हुआ|पूरा|विफल|तिजोरी में|पहले ही डाउनलोड हो चुका
पता|वीडियो गुणवत्ता|ऑडियो भाषा|पूरी प्लेलिस्ट|कतार|अभी डाउनलोड करें|बाद में डाउनलोड करें|रद्द करें|.torrent खोलें|डाउनलोड करें|फ़ाइलें चुनें
पता http://, https:// या ftp:// से शुरू होना चाहिए
सूची से {n} हटाएँ? फ़ाइलें PC पर रहेंगी।
कतार का नाम:|पहले बाईं ओर कोई कतार चुनें (मुख्य नहीं)|यह कतार मिटाएँ? इसके डाउनलोड सूची में रहेंगे।
यहाँ सहेजें|गति सीमा KB/s (0 = कोई नहीं)|प्रति फ़ाइल कनेक्शन (1-16)|कतार: एक साथ फ़ाइलें (1-8)|टोरेंट: पूरा होने पर कितने मिनट साझा करें|चुनें|डिफ़ॉल्ट वीडियो गुणवत्ता|Windows के साथ शुरू करें|थीम|Windows जैसा|हल्का|गहरा|गति केवल तब सीमित करें जब मैं PC पर हूँ|भाषा (पुनः चालू करने पर)|डाउनलोड शुरू होने पर प्रगति विंडो दिखाएँ|संख्याएँ जाँचें|ठीक है
शेड्यूल का उपयोग करें|डाउनलोड शुरू करें (HH:MM)|डाउनलोड रोकें (खाली = कभी नहीं)|एक बार की तारीख (YYYY-MM-DD)|हर सप्ताह:|एक बार|सोम|मंगल|बुध|गुरु|शुक्र|शनि|रवि|कतार पूरी होने पर|कुछ नहीं|बंद करें|स्लीप|हाइबरनेट|ऐप बंद करें|लागू करें|समय, तारीख और दिन जाँचें|कतार पूरी हुई|{n} सेकंड में {action}
नया पासवर्ड (भूलने पर फ़ाइलें खो जाएँगी):|तिजोरी का पासवर्ड:|दोबारा लिखें:|पासवर्ड मेल नहीं खाते|गलत पासवर्ड|पहले पूरे हुए डाउनलोड चुनें|डाउनलोड में वापस लाएँ
{n} डाउनलोड|कतार चल रही है|खोलें / प्रगति|सब चुनें|ऊपर / नीचे ले जाएँ|राइट-क्लिक मेनू|हिस्सों के बीच जाएँ|विंडो बंद करें|दिखाएँ
बंद करें|कनेक्शन|भाग|फ़ाइलें|पीयर|ट्रैकर|टुकड़े|डाउनलोड हुआ|गति|पास है|डाउन|अप|प्रोग्राम|सेट करें
टूलबार|श्रेणियाँ|स्थिति पट्टी|कॉलम|भाषा|भाषा बदलने के लिए ऐप पुनः चालू करें।"""

TABLES["ur"] = """کام|فائل|ڈاؤن لوڈز|منظر|مدد
لنک شامل کریں|فولڈر کھولیں|بند کریں|کھولیں|پیش رفت|دوبارہ شروع کریں|روکیں|ہٹائیں|تجوری میں رکھیں|سب روکیں|قطار شروع کریں|قطار روکیں|نئی قطار|قطار مٹائیں|مکمل ہٹائیں|تجوری|شیڈولر|ترتیبات|براؤزر میں شامل کریں|کی بورڈ شارٹ کٹس|مسئلہ بتائیں|تعارف|مٹائیں|مکمل مٹائیں|قطار میں ڈالیں|قطار سے نکالیں|اوپر لے جائیں|نیچے لے جائیں|پتہ کاپی کریں
تمام ڈاؤن لوڈز|ویڈیو|موسیقی|پروگرام|کمپریسڈ|دستاویزات|ٹورنٹ|دیگر|نامکمل|مکمل|مرکزی قطار
فائل کا نام|سائز|حالت|باقی وقت|رفتار|شامل ہوا
قطار میں|انتظار میں|طے شدہ|ڈاؤن لوڈ ہو رہا ہے|رکا ہوا|مکمل|ناکام|تجوری میں|پہلے ہی ڈاؤن لوڈ ہو چکا
پتہ|ویڈیو کا معیار|آڈیو کی زبان|پوری پلے لسٹ|قطار|ابھی ڈاؤن لوڈ کریں|بعد میں ڈاؤن لوڈ کریں|منسوخ|.torrent کھولیں|ڈاؤن لوڈ کریں|فائلیں چنیں
پتہ http://، https:// یا ftp:// سے شروع ہونا چاہیے
فہرست سے {n} ہٹائیں؟ فائلیں PC پر رہیں گی۔
قطار کا نام:|پہلے بائیں طرف سے قطار چنیں (مرکزی نہیں)|یہ قطار مٹائیں؟ اس کے ڈاؤن لوڈز فہرست میں رہیں گے۔
یہاں محفوظ کریں|رفتار کی حد KB/s (0 = کوئی نہیں)|فی فائل کنکشن (1-16)|قطار: ایک ساتھ فائلیں (1-8)|ٹورنٹ: مکمل ہونے کے بعد کتنے منٹ شیئر کریں|چنیں|پہلے سے طے ویڈیو معیار|Windows کے ساتھ شروع کریں|تھیم|Windows جیسا|روشن|گہرا|رفتار صرف تب محدود کریں جب میں PC پر ہوں|زبان (دوبارہ چلانے پر)|ڈاؤن لوڈ شروع ہونے پر پیش رفت کی ونڈو دکھائیں|اعداد چیک کریں|ٹھیک ہے
شیڈول استعمال کریں|ڈاؤن لوڈ شروع کریں (HH:MM)|ڈاؤن لوڈ روکیں (خالی = کبھی نہیں)|ایک بار کی تاریخ (YYYY-MM-DD)|ہر ہفتے:|ایک بار|پیر|منگل|بدھ|جمعرات|جمعہ|ہفتہ|اتوار|قطار مکمل ہونے پر|کچھ نہیں|PC بند کریں|سلیپ|ہائبرنیٹ|ایپ بند کریں|لاگو کریں|وقت، تاریخ اور دن چیک کریں|قطار مکمل|{n} سیکنڈ میں {action}
نیا پاس ورڈ (بھول گئے تو فائلیں ضائع):|تجوری کا پاس ورڈ:|دوبارہ لکھیں:|پاس ورڈ میل نہیں کھاتے|غلط پاس ورڈ|پہلے مکمل ڈاؤن لوڈز چنیں|ڈاؤن لوڈز میں واپس لائیں
{n} ڈاؤن لوڈز|قطار چل رہی ہے|کھولیں / پیش رفت|سب چنیں|اوپر / نیچے لے جائیں|دائیں کلک مینو|حصوں کے درمیان جائیں|ونڈو بند کریں|دکھائیں
بند کریں|کنکشن|حصے|فائلیں|پیئرز|ٹریکرز|ٹکڑے|ڈاؤن لوڈ شدہ|رفتار|موجود|ڈاؤن|اپ|پروگرام|مقرر کریں
ٹول بار|زمرے|اسٹیٹس بار|کالم|زبان|زبان بدلنے کے لیے ایپ دوبارہ چلائیں۔"""

TABLES["ar"] = """المهام|ملف|التنزيلات|عرض|مساعدة
إضافة رابط|فتح المجلد|خروج|فتح|التقدم|استئناف|إيقاف|إزالة|نقل إلى الخزنة|إيقاف الكل|بدء قائمة الانتظار|إيقاف قائمة الانتظار|قائمة جديدة|حذف القائمة|إزالة المكتملة|الخزنة|المجدول|الخيارات|إضافة إلى المتصفح|اختصارات لوحة المفاتيح|الإبلاغ عن مشكلة|حول|حذف|حذف المكتملة|إضافة إلى الانتظار|إزالة من الانتظار|تحريك لأعلى|تحريك لأسفل|نسخ العنوان
كل التنزيلات|فيديو|موسيقى|برامج|ملفات مضغوطة|مستندات|تورنت|أخرى|غير مكتملة|مكتملة|القائمة الرئيسية
اسم الملف|الحجم|الحالة|الوقت المتبقي|السرعة|أضيف في
في الانتظار|قيد الانتظار|مجدول|جارٍ التنزيل|متوقف|تم|فشل|في الخزنة|تم تنزيله مسبقًا
العنوان|جودة الفيديو|لغة الصوت|قائمة التشغيل كاملة|قائمة الانتظار|نزّل الآن|نزّل لاحقًا|إلغاء|فتح ‎.torrent|تنزيل|اختيار الملفات
يجب أن يبدأ العنوان بـ http://‎ أو https://‎ أو ftp://‎
إزالة {n} من القائمة؟ تبقى الملفات على الحاسوب.
اسم القائمة:|اختر قائمة من الجانب أولًا (غير الرئيسية)|حذف هذه القائمة؟ تبقى تنزيلاتها في السجل.
الحفظ في|حد السرعة KB/s (0 = بلا حد)|الاتصالات لكل ملف (1-16)|الانتظار: ملفات معًا (1-8)|التورنت: دقائق المشاركة بعد الانتهاء|استعراض|جودة الفيديو الافتراضية|التشغيل مع Windows|السمة|مثل Windows|فاتح|داكن|تقييد السرعة فقط أثناء استخدامي للحاسوب|اللغة (بعد إعادة التشغيل)|إظهار نافذة التقدم عند بدء التنزيل|تحقق من الأرقام|موافق
استخدام الجدول|بدء التنزيل في (HH:MM)|إيقاف التنزيل في (فارغ = أبدًا)|تاريخ المرة الواحدة (YYYY-MM-DD)|أسبوعيًا في:|مرة واحدة|الاثنين|الثلاثاء|الأربعاء|الخميس|الجمعة|السبت|الأحد|عند انتهاء القائمة|لا شيء|إيقاف التشغيل|سكون|إسبات|إغلاق التطبيق|تطبيق|تحقق من الأوقات والتاريخ والأيام|انتهت القائمة|{action} خلال {n} ثانية
كلمة مرور جديدة (إذا نسيتها ضاعت الملفات):|كلمة مرور الخزنة:|اكتبها مجددًا:|كلمتا المرور غير متطابقتين|كلمة مرور خاطئة|اختر تنزيلات مكتملة أولًا|إعادة إلى التنزيلات
{n} تنزيلات|القائمة تعمل|فتح / التقدم|تحديد الكل|تحريك لأعلى / لأسفل|قائمة النقر الأيمن|التنقل بين الأجزاء|إغلاق النافذة|إظهار
إغلاق|الاتصالات|الأجزاء|الملفات|الأقران|المتتبعات|القطع|المنزّل|السرعة|لديه|تنزيل|رفع|البرنامج|تعيين
شريط الأدوات|الفئات|شريط الحالة|الأعمدة|اللغة|أعد تشغيل التطبيق لتغيير اللغة."""

TABLES["fa"] = """کارها|پرونده|دانلودها|نما|راهنما
افزودن نشانی|باز کردن پوشه|خروج|باز کردن|پیشرفت|ادامه|توقف|برداشتن|انتقال به گاوصندوق|توقف همه|آغاز صف|توقف صف|صف تازه|حذف صف|برداشتن تمام‌شده‌ها|گاوصندوق|زمان‌بند|تنظیمات|افزودن به مرورگر|میان‌برهای صفحه‌کلید|گزارش مشکل|درباره|حذف|حذف تمام‌شده‌ها|افزودن به صف|برداشتن از صف|بالا بردن|پایین بردن|رونوشت نشانی
همهٔ دانلودها|ویدیو|موسیقی|برنامه‌ها|فشرده|اسناد|تورنت|دیگر|ناتمام|تمام‌شده|صف اصلی
نام پرونده|اندازه|وضعیت|زمان باقی‌مانده|سرعت|افزوده‌شده
در صف|در انتظار|زمان‌بندی‌شده|در حال دانلود|متوقف|انجام شد|ناموفق|در گاوصندوق|قبلاً دانلود شده
نشانی|کیفیت ویدیو|زبان صدا|کل فهرست پخش|صف|اکنون دانلود کن|بعداً دانلود کن|لغو|باز کردن ‎.torrent|دانلود|انتخاب پرونده‌ها
نشانی باید با http://‎ یا https://‎ یا ftp://‎ آغاز شود
{n} مورد از فهرست برداشته شود؟ پرونده‌ها روی رایانه می‌مانند.
نام صف:|نخست از کنار یک صف برگزینید (نه صف اصلی)|این صف حذف شود؟ دانلودهایش در فهرست می‌مانند.
ذخیره در|محدودیت سرعت KB/s (۰ = بدون)|اتصال برای هر پرونده (1-16)|صف: چند پرونده هم‌زمان (1-8)|تورنت: چند دقیقه پس از پایان هم‌رسانی|مرور|کیفیت پیش‌فرض ویدیو|اجرا همراه Windows|پوسته|مانند Windows|روشن|تیره|سرعت فقط هنگام کار من با رایانه محدود شود|زبان (پس از اجرای دوباره)|هنگام آغاز دانلود پنجرهٔ پیشرفت نشان بده|عددها را بررسی کنید|تأیید
استفاده از زمان‌بندی|آغاز دانلود در (HH:MM)|توقف دانلود در (خالی = هرگز)|تاریخِ یک‌باره (YYYY-MM-DD)|هر هفته در:|یک بار|دوشنبه|سه‌شنبه|چهارشنبه|پنجشنبه|جمعه|شنبه|یکشنبه|پس از پایان صف|هیچ|خاموش کردن|خواب|خواب زمستانی|بستن برنامه|اعمال|ساعت، تاریخ و روزها را بررسی کنید|صف تمام شد|{action} تا {n} ثانیهٔ دیگر
گذرواژهٔ تازه (اگر فراموش شود پرونده‌ها از دست می‌روند):|گذرواژهٔ گاوصندوق:|دوباره بنویسید:|گذرواژه‌ها یکسان نیستند|گذرواژه نادرست است|نخست دانلودهای تمام‌شده را برگزینید|بازگرداندن به دانلودها
{n} دانلود|صف در حال اجراست|باز کردن / پیشرفت|انتخاب همه|بالا / پایین بردن|منوی کلیک راست|جابه‌جایی میان بخش‌ها|بستن پنجره|نمایش
بستن|اتصال‌ها|بخش‌ها|پرونده‌ها|همتاها|ردیاب‌ها|قطعه‌ها|دانلودشده|سرعت|دارد|دریافت|ارسال|برنامه|ثبت
نوار ابزار|دسته‌ها|نوار وضعیت|ستون‌ها|زبان|برای تغییر زبان برنامه را دوباره اجرا کنید."""

TABLES["es"] = """Tareas|Archivo|Descargas|Ver|Ayuda
Añadir URL|Abrir carpeta|Salir|Abrir|Progreso|Reanudar|Detener|Quitar|Mover a la caja fuerte|Detener todo|Iniciar cola|Detener cola|Nueva cola|Eliminar cola|Quitar terminadas|Caja fuerte|Programador|Opciones|Añadir al navegador|Atajos de teclado|Informar de un problema|Acerca de|Eliminar|Eliminar terminadas|Añadir a la cola|Quitar de la cola|Subir|Bajar|Copiar dirección
Todas las descargas|Vídeo|Música|Programas|Comprimidos|Documentos|Torrents|Otros|Sin terminar|Terminadas|Cola principal
Nombre del archivo|Tamaño|Estado|Tiempo restante|Velocidad|Añadido
En cola|En espera|Programada|Descargando|Detenida|Completada|Error|En la caja fuerte|Ya descargado
Dirección|Calidad de vídeo|Idioma del audio|Lista completa|Cola|Descargar ahora|Descargar después|Cancelar|Abrir .torrent|Descargar|Elegir archivos
La dirección debe empezar por http://, https:// o ftp://
¿Quitar {n} de la lista? Los archivos siguen en el PC.
Nombre de la cola:|Elige primero una cola a la izquierda (no la principal)|¿Eliminar esta cola? Sus descargas siguen en la lista.
Guardar en|Límite de velocidad KB/s (0 = sin límite)|Conexiones por archivo (1-16)|Cola: archivos a la vez (1-8)|Torrent: minutos compartiendo al terminar|Examinar|Calidad de vídeo predeterminada|Iniciar con Windows|Tema|Igual que Windows|Claro|Oscuro|Limitar la velocidad solo mientras uso el PC|Idioma (tras reiniciar)|Mostrar el progreso al empezar una descarga|Revisa los números|Aceptar
Usar la programación|Iniciar descarga a las (HH:MM)|Detener a las (vacío = nunca)|Fecha para una vez (AAAA-MM-DD)|Cada semana:|Una vez|Lun|Mar|Mié|Jue|Vie|Sáb|Dom|Al terminar la cola|Nada|Apagar|Suspender|Hibernar|Cerrar la aplicación|Aplicar|Revisa las horas, la fecha y los días|Cola terminada|{action} en {n} segundos
Nueva contraseña (si la olvidas, pierdes los archivos):|Contraseña de la caja fuerte:|Escríbela otra vez:|Las contraseñas no coinciden|Contraseña incorrecta|Selecciona antes descargas terminadas|Devolver a descargas
{n} descargas|Cola en marcha|Abrir / Progreso|Seleccionar todo|Subir / Bajar|Menú contextual|Cambiar de zona|Cerrar ventana|Mostrar
Cerrar|Conexiones|Partes|Archivos|Pares|Rastreadores|Piezas|Descargado|Velocidad|Tiene|Bajada|Subida|Programa|Fijar
Barra de herramientas|Categorías|Barra de estado|Columnas|Idioma|Reinicia la aplicación para cambiar el idioma."""

TABLES["fr"] = """Tâches|Fichier|Téléchargements|Affichage|Aide
Ajouter une URL|Ouvrir le dossier|Quitter|Ouvrir|Progression|Reprendre|Arrêter|Retirer|Mettre au coffre|Tout arrêter|Lancer la file|Arrêter la file|Nouvelle file|Supprimer la file|Retirer les terminés|Coffre|Planificateur|Options|Ajouter au navigateur|Raccourcis clavier|Signaler un problème|À propos|Supprimer|Supprimer les terminés|Ajouter à la file|Retirer de la file|Monter|Descendre|Copier l'adresse
Tous les téléchargements|Vidéo|Musique|Programmes|Archives|Documents|Torrents|Autres|Inachevés|Terminés|File principale
Nom du fichier|Taille|État|Temps restant|Vitesse|Ajouté le
Dans la file|En attente|Planifié|Téléchargement|Arrêté|Terminé|Échec|Au coffre|Déjà téléchargé
Adresse|Qualité vidéo|Langue audio|Toute la playlist|File|Télécharger maintenant|Télécharger plus tard|Annuler|Ouvrir un .torrent|Télécharger|Choisir les fichiers
L'adresse doit commencer par http://, https:// ou ftp://
Retirer {n} de la liste ? Les fichiers restent sur le PC.
Nom de la file :|Choisissez d'abord une file à gauche (pas la principale)|Supprimer cette file ? Ses téléchargements restent dans la liste.
Enregistrer dans|Limite de vitesse Ko/s (0 = aucune)|Connexions par fichier (1-16)|File : fichiers à la fois (1-8)|Torrent : minutes de partage après la fin|Parcourir|Qualité vidéo par défaut|Démarrer avec Windows|Thème|Comme Windows|Clair|Sombre|Limiter la vitesse seulement quand j'utilise le PC|Langue (après redémarrage)|Afficher la progression au début d'un téléchargement|Vérifiez les nombres|OK
Utiliser la planification|Démarrer à (HH:MM)|Arrêter à (vide = jamais)|Date pour une fois (AAAA-MM-JJ)|Chaque semaine :|Une fois|Lun|Mar|Mer|Jeu|Ven|Sam|Dim|Quand la file est finie|Rien|Éteindre|Mettre en veille|Veille prolongée|Fermer l'application|Appliquer|Vérifiez les heures, la date et les jours|File terminée|{action} dans {n} secondes
Nouveau mot de passe (oublié = fichiers perdus) :|Mot de passe du coffre :|Saisissez-le à nouveau :|Les mots de passe diffèrent|Mot de passe incorrect|Sélectionnez d'abord des téléchargements terminés|Remettre dans les téléchargements
{n} téléchargements|File en cours|Ouvrir / Progression|Tout sélectionner|Monter / Descendre|Menu contextuel|Changer de zone|Fermer la fenêtre|Afficher
Fermer|Connexions|Parties|Fichiers|Pairs|Trackers|Morceaux|Téléchargé|Vitesse|Possède|Réception|Envoi|Programme|Définir
Barre d'outils|Catégories|Barre d'état|Colonnes|Langue|Redémarrez l'application pour changer la langue."""

TABLES["de"] = """Aufgaben|Datei|Downloads|Ansicht|Hilfe
URL hinzufügen|Ordner öffnen|Beenden|Öffnen|Fortschritt|Fortsetzen|Anhalten|Entfernen|In den Tresor|Alle anhalten|Warteschlange starten|Warteschlange anhalten|Neue Warteschlange|Warteschlange löschen|Fertige entfernen|Tresor|Zeitplaner|Einstellungen|Zum Browser hinzufügen|Tastenkürzel|Problem melden|Über|Löschen|Fertige löschen|In die Warteschlange|Aus der Warteschlange|Nach oben|Nach unten|Adresse kopieren
Alle Downloads|Video|Musik|Programme|Archive|Dokumente|Torrents|Sonstige|Unfertig|Fertig|Hauptwarteschlange
Dateiname|Größe|Status|Restzeit|Geschwindigkeit|Hinzugefügt
Eingereiht|Wartet|Geplant|Lädt|Angehalten|Fertig|Fehlgeschlagen|Im Tresor|Bereits geladen
Adresse|Videoqualität|Tonsprache|Ganze Playlist|Warteschlange|Jetzt laden|Später laden|Abbrechen|.torrent öffnen|Herunterladen|Dateien wählen
Die Adresse muss mit http://, https:// oder ftp:// beginnen
{n} aus der Liste entfernen? Die Dateien bleiben auf dem PC.
Name der Warteschlange:|Wähle zuerst links eine Warteschlange (nicht die Hauptschlange)|Warteschlange löschen? Ihre Downloads bleiben in der Liste.
Speichern in|Tempolimit KB/s (0 = keines)|Verbindungen pro Datei (1-16)|Warteschlange: Dateien gleichzeitig (1-8)|Torrent: nach Abschluss Minuten teilen|Durchsuchen|Standard-Videoqualität|Mit Windows starten|Design|Wie Windows|Hell|Dunkel|Tempo nur begrenzen, während ich den PC nutze|Sprache (nach Neustart)|Fortschrittsfenster beim Start anzeigen|Zahlen prüfen|OK
Zeitplan verwenden|Download starten um (HH:MM)|Download anhalten um (leer = nie)|Datum für einmal (JJJJ-MM-TT)|Wöchentlich:|Einmal|Mo|Di|Mi|Do|Fr|Sa|So|Wenn die Warteschlange fertig ist|Nichts|Herunterfahren|Energie sparen|Ruhezustand|App beenden|Übernehmen|Zeiten, Datum und Tage prüfen|Warteschlange fertig|{action} in {n} Sekunden
Neues Passwort (vergessen = Dateien verloren):|Tresor-Passwort:|Noch einmal eingeben:|Passwörter stimmen nicht überein|Falsches Passwort|Zuerst fertige Downloads wählen|Zurück zu den Downloads
{n} Downloads|Warteschlange läuft|Öffnen / Fortschritt|Alles auswählen|Nach oben / unten|Kontextmenü|Zwischen Bereichen wechseln|Fenster schließen|Anzeigen
Schließen|Verbindungen|Teile|Dateien|Peers|Tracker|Stücke|Geladen|Tempo|Hat|Empfang|Senden|Programm|Setzen
Symbolleiste|Kategorien|Statusleiste|Spalten|Sprache|Starte die App neu, um die Sprache zu ändern."""

TABLES["pt"] = """Tarefas|Arquivo|Downloads|Exibir|Ajuda
Adicionar URL|Abrir pasta|Sair|Abrir|Progresso|Retomar|Parar|Remover|Mover para o cofre|Parar tudo|Iniciar fila|Parar fila|Nova fila|Excluir fila|Remover concluídos|Cofre|Agendador|Opções|Adicionar ao navegador|Atalhos de teclado|Relatar um problema|Sobre|Excluir|Excluir concluídos|Adicionar à fila|Remover da fila|Mover para cima|Mover para baixo|Copiar endereço
Todos os downloads|Vídeo|Música|Programas|Compactados|Documentos|Torrents|Outros|Incompletos|Concluídos|Fila principal
Nome do arquivo|Tamanho|Situação|Tempo restante|Velocidade|Adicionado
Na fila|Aguardando|Agendado|Baixando|Parado|Concluído|Falhou|No cofre|Já baixado
Endereço|Qualidade do vídeo|Idioma do áudio|Playlist inteira|Fila|Baixar agora|Baixar depois|Cancelar|Abrir .torrent|Baixar|Escolher arquivos
O endereço deve começar com http://, https:// ou ftp://
Remover {n} da lista? Os arquivos ficam no PC.
Nome da fila:|Escolha antes uma fila à esquerda (não a principal)|Excluir esta fila? Os downloads continuam na lista.
Salvar em|Limite de velocidade KB/s (0 = sem)|Conexões por arquivo (1-16)|Fila: arquivos ao mesmo tempo (1-8)|Torrent: minutos compartilhando ao terminar|Procurar|Qualidade de vídeo padrão|Iniciar com o Windows|Tema|Igual ao Windows|Claro|Escuro|Limitar a velocidade só enquanto uso o PC|Idioma (após reiniciar)|Mostrar o progresso quando um download começar|Verifique os números|OK
Usar o agendamento|Iniciar download às (HH:MM)|Parar download às (vazio = nunca)|Data para uma vez (AAAA-MM-DD)|Toda semana:|Uma vez|Seg|Ter|Qua|Qui|Sex|Sáb|Dom|Quando a fila terminar|Nada|Desligar|Suspender|Hibernar|Fechar o aplicativo|Aplicar|Verifique os horários, a data e os dias|Fila concluída|{action} em {n} segundos
Nova senha (se esquecer, perde os arquivos):|Senha do cofre:|Digite novamente:|As senhas não coincidem|Senha incorreta|Selecione antes downloads concluídos|Devolver aos downloads
{n} downloads|Fila em execução|Abrir / Progresso|Selecionar tudo|Mover para cima / baixo|Menu do botão direito|Mudar de área|Fechar janela|Mostrar
Fechar|Conexões|Partes|Arquivos|Pares|Rastreadores|Peças|Baixado|Velocidade|Possui|Descida|Subida|Programa|Definir
Barra de ferramentas|Categorias|Barra de status|Colunas|Idioma|Reinicie o aplicativo para mudar o idioma."""

TABLES["it"] = """Attività|File|Download|Visualizza|Aiuto
Aggiungi URL|Apri cartella|Esci|Apri|Avanzamento|Riprendi|Ferma|Rimuovi|Sposta in cassaforte|Ferma tutto|Avvia coda|Ferma coda|Nuova coda|Elimina coda|Rimuovi completati|Cassaforte|Pianificazione|Opzioni|Aggiungi al browser|Scorciatoie da tastiera|Segnala un problema|Informazioni|Elimina|Elimina completati|Aggiungi alla coda|Togli dalla coda|Sposta su|Sposta giù|Copia indirizzo
Tutti i download|Video|Musica|Programmi|Compressi|Documenti|Torrent|Altro|Incompleti|Completati|Coda principale
Nome file|Dimensione|Stato|Tempo rimanente|Velocità|Aggiunto
In coda|In attesa|Pianificato|In download|Fermo|Completato|Fallito|In cassaforte|Già scaricato
Indirizzo|Qualità video|Lingua audio|Intera playlist|Coda|Scarica ora|Scarica dopo|Annulla|Apri .torrent|Scarica|Scegli i file
L'indirizzo deve iniziare con http://, https:// o ftp://
Rimuovere {n} dall'elenco? I file restano sul PC.
Nome della coda:|Scegli prima una coda a sinistra (non la principale)|Eliminare questa coda? I download restano nell'elenco.
Salva in|Limite di velocità KB/s (0 = nessuno)|Connessioni per file (1-16)|Coda: file insieme (1-8)|Torrent: minuti di condivisione alla fine|Sfoglia|Qualità video predefinita|Avvia con Windows|Tema|Come Windows|Chiaro|Scuro|Limita la velocità solo mentre uso il PC|Lingua (dopo il riavvio)|Mostra l'avanzamento quando inizia un download|Controlla i numeri|OK
Usa la pianificazione|Avvia il download alle (HH:MM)|Ferma il download alle (vuoto = mai)|Data per una volta (AAAA-MM-GG)|Ogni settimana:|Una volta|Lun|Mar|Mer|Gio|Ven|Sab|Dom|Quando la coda finisce|Niente|Spegni|Sospendi|Iberna|Chiudi l'app|Applica|Controlla orari, data e giorni|Coda terminata|{action} tra {n} secondi
Nuova password (se dimenticata, i file sono persi):|Password della cassaforte:|Riscrivila:|Le password non coincidono|Password errata|Seleziona prima dei download completati|Riporta nei download
{n} download|Coda in corso|Apri / Avanzamento|Seleziona tutto|Sposta su / giù|Menu contestuale|Passa tra le aree|Chiudi finestra|Mostra
Chiudi|Connessioni|Parti|File|Peer|Tracker|Pezzi|Scaricato|Velocità|Possiede|Ricezione|Invio|Programma|Imposta
Barra degli strumenti|Categorie|Barra di stato|Colonne|Lingua|Riavvia l'app per cambiare lingua."""

TABLES["ru"] = """Задачи|Файл|Загрузки|Вид|Справка
Добавить ссылку|Открыть папку|Выход|Открыть|Ход загрузки|Возобновить|Остановить|Убрать|В сейф|Остановить все|Запустить очередь|Остановить очередь|Новая очередь|Удалить очередь|Убрать завершённые|Сейф|Планировщик|Настройки|Добавить в браузер|Горячие клавиши|Сообщить о проблеме|О программе|Удалить|Удалить завершённые|Добавить в очередь|Убрать из очереди|Выше|Ниже|Копировать адрес
Все загрузки|Видео|Музыка|Программы|Архивы|Документы|Торренты|Прочее|Незавершённые|Завершённые|Основная очередь
Имя файла|Размер|Состояние|Осталось|Скорость|Добавлен
В очереди|Ожидание|Запланирована|Загружается|Остановлена|Готово|Ошибка|В сейфе|Уже загружено
Адрес|Качество видео|Язык звука|Весь плейлист|Очередь|Скачать сейчас|Скачать позже|Отмена|Открыть .torrent|Скачать|Выбор файлов
Адрес должен начинаться с http://, https:// или ftp://
Убрать из списка: {n}? Файлы останутся на ПК.
Название очереди:|Сначала выберите очередь слева (не основную)|Удалить эту очередь? Загрузки останутся в списке.
Сохранять в|Ограничение скорости КБ/с (0 = нет)|Соединений на файл (1-16)|Очередь: файлов сразу (1-8)|Торрент: сколько минут раздавать после загрузки|Обзор|Качество видео по умолчанию|Запускать вместе с Windows|Тема|Как в Windows|Светлая|Тёмная|Ограничивать скорость, только когда я за ПК|Язык (после перезапуска)|Показывать окно хода при начале загрузки|Проверьте числа|ОК
Использовать расписание|Начать загрузку в (ЧЧ:ММ)|Остановить в (пусто = никогда)|Дата для разового запуска (ГГГГ-ММ-ДД)|Еженедельно:|Один раз|Пн|Вт|Ср|Чт|Пт|Сб|Вс|Когда очередь закончится|Ничего|Выключить ПК|Сон|Гибернация|Закрыть программу|Применить|Проверьте время, дату и дни|Очередь завершена|{action} через {n} с
Новый пароль (если забудете, файлы пропадут):|Пароль сейфа:|Введите ещё раз:|Пароли не совпадают|Неверный пароль|Сначала выберите завершённые загрузки|Вернуть в загрузки
Загрузок: {n}|Очередь работает|Открыть / Ход загрузки|Выбрать все|Выше / Ниже|Контекстное меню|Переход между областями|Закрыть окно|Показать
Закрыть|Соединения|Части|Файлы|Пиры|Трекеры|Фрагменты|Загружено|Скорость|Есть|Приём|Отдача|Программа|Задать
Панель инструментов|Категории|Строка состояния|Столбцы|Язык|Перезапустите программу, чтобы сменить язык."""

TABLES["tr"] = """Görevler|Dosya|İndirmeler|Görünüm|Yardım
Adres ekle|Klasörü aç|Çıkış|Aç|İlerleme|Sürdür|Durdur|Kaldır|Kasaya taşı|Tümünü durdur|Kuyruğu başlat|Kuyruğu durdur|Yeni kuyruk|Kuyruğu sil|Bitenleri kaldır|Kasa|Zamanlayıcı|Ayarlar|Tarayıcıya ekle|Klavye kısayolları|Sorun bildir|Hakkında|Sil|Bitenleri sil|Kuyruğa ekle|Kuyruktan çıkar|Yukarı taşı|Aşağı taşı|Adresi kopyala
Tüm indirmeler|Video|Müzik|Programlar|Sıkıştırılmış|Belgeler|Torrentler|Diğer|Bitmemiş|Bitmiş|Ana kuyruk
Dosya adı|Boyut|Durum|Kalan süre|Hız|Eklenme
Kuyrukta|Bekliyor|Zamanlandı|İndiriliyor|Durduruldu|Tamamlandı|Başarısız|Kasada|Zaten indirilmiş
Adres|Video kalitesi|Ses dili|Tüm oynatma listesi|Kuyruk|Şimdi indir|Sonra indir|İptal|.torrent aç|İndir|Dosya seç
Adres http://, https:// veya ftp:// ile başlamalı
Listeden {n} öğe kaldırılsın mı? Dosyalar bilgisayarda kalır.
Kuyruğun adı:|Önce soldan bir kuyruk seçin (ana kuyruk değil)|Bu kuyruk silinsin mi? İndirmeleri listede kalır.
Kayıt yeri|Hız sınırı KB/s (0 = yok)|Dosya başına bağlantı (1-16)|Kuyruk: aynı anda dosya (1-8)|Torrent: bitince kaç dakika paylaşılsın|Gözat|Varsayılan video kalitesi|Windows ile başlat|Tema|Windows ile aynı|Açık|Koyu|Hızı yalnızca bilgisayarı kullanırken sınırla|Dil (yeniden başlatınca)|İndirme başlarken ilerleme penceresi göster|Sayıları kontrol edin|Tamam
Zamanlamayı kullan|İndirme başlasın (SS:DD)|İndirme dursun (boş = asla)|Bir kerelik tarih (YYYY-AA-GG)|Haftalık:|Bir kez|Pzt|Sal|Çar|Per|Cum|Cmt|Paz|Kuyruk bitince|Hiçbir şey|Kapat|Uyku|Hazırda beklet|Uygulamadan çık|Uygula|Saatleri, tarihi ve günleri kontrol edin|Kuyruk bitti|{n} saniye içinde: {action}
Yeni parola (unutulursa dosyalar kaybolur):|Kasa parolası:|Tekrar yazın:|Parolalar uyuşmuyor|Yanlış parola|Önce biten indirmeleri seçin|İndirmelere geri taşı
{n} indirme|Kuyruk çalışıyor|Aç / İlerleme|Tümünü seç|Yukarı / Aşağı taşı|Sağ tık menüsü|Bölümler arasında geç|Pencereyi kapat|Göster
Kapat|Bağlantılar|Parçalar|Dosyalar|Eşler|İzleyiciler|Bloklar|İndirilen|Hız|Sahip|İniş|Gönderim|Program|Ayarla
Araç çubuğu|Kategoriler|Durum çubuğu|Sütunlar|Dil|Dili değiştirmek için uygulamayı yeniden başlatın."""

TABLES["id"] = """Tugas|Berkas|Unduhan|Tampilan|Bantuan
Tambah URL|Buka folder|Keluar|Buka|Kemajuan|Lanjutkan|Hentikan|Keluarkan|Pindah ke brankas|Hentikan semua|Mulai antrean|Hentikan antrean|Antrean baru|Hapus antrean|Keluarkan yang selesai|Brankas|Penjadwal|Pengaturan|Tambah ke peramban|Pintasan papan ketik|Laporkan masalah|Tentang|Hapus|Hapus yang selesai|Tambah ke antrean|Keluarkan dari antrean|Naikkan|Turunkan|Salin alamat
Semua unduhan|Video|Musik|Program|Terkompresi|Dokumen|Torrent|Lainnya|Belum selesai|Selesai|Antrean utama
Nama berkas|Ukuran|Status|Sisa waktu|Kecepatan|Ditambahkan
Dalam antrean|Menunggu|Terjadwal|Mengunduh|Berhenti|Selesai|Gagal|Di brankas|Sudah diunduh
Alamat|Kualitas video|Bahasa audio|Seluruh daftar putar|Antrean|Unduh sekarang|Unduh nanti|Batal|Buka .torrent|Unduh|Pilih berkas
Alamat harus diawali http://, https:// atau ftp://
Keluarkan {n} dari daftar? Berkas tetap ada di PC.
Nama antrean:|Pilih dulu antrean di samping (bukan yang utama)|Hapus antrean ini? Unduhannya tetap ada di daftar.
Simpan ke|Batas kecepatan KB/s (0 = tanpa)|Koneksi per berkas (1-16)|Antrean: berkas sekaligus (1-8)|Torrent: menit berbagi setelah selesai|Jelajahi|Kualitas video bawaan|Jalankan bersama Windows|Tema|Sama seperti Windows|Terang|Gelap|Batasi kecepatan hanya saat saya memakai PC|Bahasa (setelah mulai ulang)|Tampilkan jendela kemajuan saat unduhan mulai|Periksa angkanya|OK
Gunakan jadwal|Mulai unduh pukul (JJ:MM)|Hentikan pukul (kosong = tidak pernah)|Tanggal sekali jalan (TTTT-BB-HH)|Tiap minggu:|Sekali|Sen|Sel|Rab|Kam|Jum|Sab|Min|Saat antrean selesai|Tidak ada|Matikan|Tidur|Hibernasi|Tutup aplikasi|Terapkan|Periksa jam, tanggal dan hari|Antrean selesai|{action} dalam {n} detik
Kata sandi baru (jika lupa, berkas hilang):|Kata sandi brankas:|Ketik lagi:|Kata sandi tidak sama|Kata sandi salah|Pilih dulu unduhan yang selesai|Kembalikan ke unduhan
{n} unduhan|Antrean berjalan|Buka / Kemajuan|Pilih semua|Naikkan / Turunkan|Menu klik kanan|Pindah antarbagian|Tutup jendela|Tampilkan
Tutup|Koneksi|Bagian|Berkas|Peer|Tracker|Potongan|Terunduh|Kecepatan|Punya|Turun|Naik|Program|Atur
Bilah alat|Kategori|Bilah status|Kolom|Bahasa|Mulai ulang aplikasi untuk mengganti bahasa."""

TABLES["vi"] = """Tác vụ|Tệp|Tải xuống|Xem|Trợ giúp
Thêm liên kết|Mở thư mục|Thoát|Mở|Tiến độ|Tiếp tục|Dừng|Gỡ|Chuyển vào két|Dừng tất cả|Chạy hàng đợi|Dừng hàng đợi|Hàng đợi mới|Xóa hàng đợi|Gỡ mục đã xong|Két|Lập lịch|Tùy chọn|Thêm vào trình duyệt|Phím tắt|Báo lỗi|Giới thiệu|Xóa|Xóa mục đã xong|Thêm vào hàng đợi|Bỏ khỏi hàng đợi|Chuyển lên|Chuyển xuống|Sao chép địa chỉ
Tất cả|Video|Nhạc|Chương trình|Tệp nén|Tài liệu|Torrent|Khác|Chưa xong|Đã xong|Hàng đợi chính
Tên tệp|Kích thước|Trạng thái|Còn lại|Tốc độ|Ngày thêm
Trong hàng đợi|Đang chờ|Đã lên lịch|Đang tải|Đã dừng|Hoàn tất|Thất bại|Trong két|Đã tải trước đó
Địa chỉ|Chất lượng video|Ngôn ngữ âm thanh|Cả danh sách phát|Hàng đợi|Tải ngay|Tải sau|Hủy|Mở .torrent|Tải xuống|Chọn tệp
Địa chỉ phải bắt đầu bằng http://, https:// hoặc ftp://
Gỡ {n} mục khỏi danh sách? Tệp vẫn còn trên máy.
Tên hàng đợi:|Hãy chọn một hàng đợi bên cạnh trước (không phải hàng chính)|Xóa hàng đợi này? Các mục vẫn còn trong danh sách.
Lưu vào|Giới hạn tốc độ KB/s (0 = không)|Số kết nối mỗi tệp (1-16)|Hàng đợi: số tệp cùng lúc (1-8)|Torrent: số phút chia sẻ sau khi xong|Duyệt|Chất lượng video mặc định|Khởi động cùng Windows|Giao diện|Theo Windows|Sáng|Tối|Chỉ giới hạn tốc độ khi tôi đang dùng máy|Ngôn ngữ (sau khi mở lại)|Hiện cửa sổ tiến độ khi bắt đầu tải|Kiểm tra các con số|OK
Dùng lịch|Bắt đầu tải lúc (GG:PP)|Dừng tải lúc (trống = không bao giờ)|Ngày chạy một lần (NNNN-TT-NN)|Hằng tuần:|Một lần|T2|T3|T4|T5|T6|T7|CN|Khi hàng đợi xong|Không làm gì|Tắt máy|Ngủ|Ngủ đông|Đóng ứng dụng|Áp dụng|Kiểm tra giờ, ngày và thứ|Hàng đợi đã xong|{action} sau {n} giây
Mật khẩu mới (quên là mất tệp):|Mật khẩu két:|Nhập lại:|Mật khẩu không khớp|Sai mật khẩu|Hãy chọn mục đã tải xong trước|Đưa về thư mục tải
{n} mục|Hàng đợi đang chạy|Mở / Tiến độ|Chọn tất cả|Chuyển lên / xuống|Menu chuột phải|Chuyển giữa các vùng|Đóng cửa sổ|Hiện
Đóng|Kết nối|Phần|Tệp|Máy ngang hàng|Máy theo dõi|Mảnh|Đã tải|Tốc độ|Có|Nhận|Gửi|Chương trình|Đặt
Thanh công cụ|Danh mục|Thanh trạng thái|Cột|Ngôn ngữ|Hãy mở lại ứng dụng để đổi ngôn ngữ."""

TABLES["zh"] = """任务|文件|下载|查看|帮助
添加链接|打开文件夹|退出|打开|进度|继续|停止|移除|移入保险箱|全部停止|启动队列|停止队列|新建队列|删除队列|移除已完成|保险箱|计划任务|选项|添加到浏览器|键盘快捷键|报告问题|关于|删除|删除已完成|加入队列|移出队列|上移|下移|复制地址
全部下载|视频|音乐|程序|压缩包|文档|种子|其他|未完成|已完成|主队列
文件名|大小|状态|剩余时间|速度|添加时间
排队中|等待中|已计划|下载中|已停止|完成|失败|在保险箱中|已下载过
地址|视频画质|音轨语言|整个播放列表|队列|立即下载|稍后下载|取消|打开 .torrent|下载|选择文件
地址必须以 http://、https:// 或 ftp:// 开头
从列表中移除 {n} 项？文件仍保留在电脑上。
队列名称：|请先在左侧选择一个队列（不能是主队列）|删除此队列？其中的下载仍保留在列表中。
保存到|限速 KB/s（0 = 不限）|每个文件的连接数 (1-16)|队列：同时下载数 (1-8)|种子：完成后做种分钟数|浏览|默认视频画质|随 Windows 启动|主题|跟随 Windows|浅色|深色|仅在我使用电脑时限速|语言（重启后生效）|开始下载时显示进度窗口|请检查数字|确定
启用计划|开始下载时间 (HH:MM)|停止下载时间（留空 = 不停止）|单次日期 (YYYY-MM-DD)|每周：|一次|周一|周二|周三|周四|周五|周六|周日|队列完成后|无操作|关机|睡眠|休眠|退出程序|应用|请检查时间、日期和星期|队列已完成|{n} 秒后{action}
新密码（忘记则文件无法找回）：|保险箱密码：|再输入一次：|两次密码不一致|密码错误|请先选择已完成的下载|移回下载文件夹
共 {n} 项|队列运行中|打开 / 进度|全选|上移 / 下移|右键菜单|在区域间切换|关闭窗口|显示
关闭|连接|分段|文件|节点|Tracker|区块|已下载|速度|拥有|下行|上行|客户端|设置
工具栏|分类|状态栏|列|语言|请重启程序以更改语言。"""

TABLES["ja"] = """タスク|ファイル|ダウンロード|表示|ヘルプ
URL を追加|フォルダーを開く|終了|開く|進行状況|再開|停止|一覧から外す|金庫に移す|すべて停止|キューを開始|キューを停止|新しいキュー|キューを削除|完了分を外す|金庫|スケジューラー|設定|ブラウザーに追加|キーボードショートカット|問題を報告|このアプリについて|削除|完了分を削除|キューに追加|キューから外す|上へ|下へ|アドレスをコピー
すべて|動画|音楽|プログラム|圧縮ファイル|文書|トレント|その他|未完了|完了|メインキュー
ファイル名|サイズ|状態|残り時間|速度|追加日時
キュー待ち|待機中|予約済み|ダウンロード中|停止|完了|失敗|金庫内|ダウンロード済み
アドレス|画質|音声の言語|プレイリスト全体|キュー|今すぐダウンロード|後でダウンロード|キャンセル|.torrent を開く|ダウンロード|ファイルを選択
アドレスは http://、https://、ftp:// のいずれかで始めてください
一覧から {n} 件を外しますか？ファイルは PC に残ります。
キューの名前：|先に左側でキューを選んでください（メイン以外）|このキューを削除しますか？ダウンロードは一覧に残ります。
保存先|速度制限 KB/s（0 = なし）|1 ファイルの接続数 (1-16)|キュー：同時ファイル数 (1-8)|トレント：完了後に共有する分数|参照|既定の画質|Windows と同時に起動|テーマ|Windows に合わせる|ライト|ダーク|PC を使っている間だけ速度を制限|言語（再起動後）|ダウンロード開始時に進行状況を表示|数値を確認してください|OK
スケジュールを使う|開始時刻 (HH:MM)|停止時刻（空欄 = なし）|1 回だけの日付 (YYYY-MM-DD)|毎週：|1 回|月|火|水|木|金|土|日|キュー完了後|何もしない|シャットダウン|スリープ|休止状態|アプリを終了|適用|時刻・日付・曜日を確認してください|キュー完了|{n} 秒後に{action}
新しいパスワード（忘れるとファイルは戻りません）：|金庫のパスワード：|もう一度入力：|パスワードが一致しません|パスワードが違います|先に完了したダウンロードを選んでください|ダウンロードに戻す
{n} 件|キュー実行中|開く / 進行状況|すべて選択|上へ / 下へ|右クリックメニュー|領域の移動|ウィンドウを閉じる|表示
閉じる|接続|パート|ファイル|ピア|トラッカー|ピース|取得済み|速度|保有|下り|上り|クライアント|設定
ツールバー|カテゴリー|ステータスバー|列|言語|言語を変えるにはアプリを再起動してください。"""

TABLES["ko"] = """작업|파일|다운로드|보기|도움말
URL 추가|폴더 열기|종료|열기|진행 상황|이어받기|중지|목록에서 제거|금고로 이동|모두 중지|대기열 시작|대기열 중지|새 대기열|대기열 삭제|완료 항목 제거|금고|예약|설정|브라우저에 추가|키보드 단축키|문제 신고|정보|삭제|완료 항목 삭제|대기열에 추가|대기열에서 빼기|위로|아래로|주소 복사
모든 다운로드|동영상|음악|프로그램|압축 파일|문서|토렌트|기타|미완료|완료|기본 대기열
파일 이름|크기|상태|남은 시간|속도|추가한 때
대기열|대기 중|예약됨|받는 중|중지됨|완료|실패|금고 안|이미 받은 파일
주소|화질|음성 언어|전체 재생목록|대기열|지금 받기|나중에 받기|취소|.torrent 열기|받기|파일 선택
주소는 http://, https:// 또는 ftp://로 시작해야 합니다
목록에서 {n}개를 제거할까요? 파일은 PC에 남습니다.
대기열 이름:|먼저 왼쪽에서 대기열을 선택하세요(기본 제외)|이 대기열을 삭제할까요? 다운로드는 목록에 남습니다.
저장 위치|속도 제한 KB/s (0 = 없음)|파일당 연결 수 (1-16)|대기열: 동시 파일 수 (1-8)|토렌트: 완료 후 공유 시간(분)|찾아보기|기본 화질|Windows 시작 시 실행|테마|Windows와 같게|밝게|어둡게|PC를 사용하는 동안에만 속도 제한|언어(다시 시작 후)|다운로드 시작 시 진행 창 표시|숫자를 확인하세요|확인
예약 사용|시작 시각 (HH:MM)|중지 시각 (비움 = 안 함)|한 번 실행할 날짜 (YYYY-MM-DD)|매주:|한 번|월|화|수|목|금|토|일|대기열이 끝나면|아무것도 안 함|시스템 종료|절전|최대 절전|앱 종료|적용|시각, 날짜, 요일을 확인하세요|대기열 완료|{n}초 후 {action}
새 비밀번호(잊으면 파일을 잃습니다):|금고 비밀번호:|다시 입력:|비밀번호가 일치하지 않습니다|비밀번호가 틀렸습니다|먼저 완료된 다운로드를 선택하세요|다운로드 폴더로 되돌리기
{n}개|대기열 실행 중|열기 / 진행 상황|모두 선택|위로 / 아래로|오른쪽 클릭 메뉴|영역 간 이동|창 닫기|보이기
닫기|연결|부분|파일|피어|트래커|조각|받은 양|속도|보유|내려받기|올리기|프로그램|설정
도구 모음|분류|상태 표시줄|열|언어|언어를 바꾸려면 앱을 다시 시작하세요."""

TABLES["nl"] = """Taken|Bestand|Downloads|Beeld|Help
URL toevoegen|Map openen|Afsluiten|Openen|Voortgang|Hervatten|Stoppen|Verwijderen uit lijst|Naar de kluis|Alles stoppen|Wachtrij starten|Wachtrij stoppen|Nieuwe wachtrij|Wachtrij wissen|Voltooide verwijderen|Kluis|Planner|Opties|Aan browser toevoegen|Sneltoetsen|Probleem melden|Over|Wissen|Voltooide wissen|Aan wachtrij toevoegen|Uit wachtrij halen|Omhoog|Omlaag|Adres kopiëren
Alle downloads|Video|Muziek|Programma's|Gecomprimeerd|Documenten|Torrents|Overig|Onvoltooid|Voltooid|Hoofdwachtrij
Bestandsnaam|Grootte|Status|Resterende tijd|Snelheid|Toegevoegd
In wachtrij|Wachten|Gepland|Downloaden|Gestopt|Klaar|Mislukt|In de kluis|Al gedownload
Adres|Videokwaliteit|Audiotaal|Hele afspeellijst|Wachtrij|Nu downloaden|Later downloaden|Annuleren|.torrent openen|Downloaden|Bestanden kiezen
Het adres moet beginnen met http://, https:// of ftp://
{n} uit de lijst halen? De bestanden blijven op de pc.
Naam van de wachtrij:|Kies eerst links een wachtrij (niet de hoofdwachtrij)|Deze wachtrij wissen? De downloads blijven in de lijst.
Opslaan in|Snelheidslimiet KB/s (0 = geen)|Verbindingen per bestand (1-16)|Wachtrij: bestanden tegelijk (1-8)|Torrent: minuten delen na voltooien|Bladeren|Standaard videokwaliteit|Starten met Windows|Thema|Zoals Windows|Licht|Donker|Snelheid alleen beperken terwijl ik de pc gebruik|Taal (na herstarten)|Voortgangsvenster tonen bij start|Controleer de getallen|OK
Planning gebruiken|Download starten om (UU:MM)|Download stoppen om (leeg = nooit)|Datum voor eenmalig (JJJJ-MM-DD)|Wekelijks op:|Eenmalig|Ma|Di|Wo|Do|Vr|Za|Zo|Als de wachtrij klaar is|Niets|Afsluiten|Slaapstand|Sluimerstand|App sluiten|Toepassen|Controleer tijden, datum en dagen|Wachtrij klaar|{action} over {n} seconden
Nieuw wachtwoord (vergeten = bestanden kwijt):|Wachtwoord van de kluis:|Typ het nogmaals:|Wachtwoorden verschillen|Verkeerd wachtwoord|Kies eerst voltooide downloads|Terug naar downloads
{n} downloads|Wachtrij actief|Openen / Voortgang|Alles selecteren|Omhoog / Omlaag|Rechtsklikmenu|Tussen delen wisselen|Venster sluiten|Tonen
Sluiten|Verbindingen|Delen|Bestanden|Peers|Trackers|Stukken|Gedownload|Snelheid|Heeft|Omlaag|Omhoog|Programma|Instellen
Werkbalk|Categorieën|Statusbalk|Kolommen|Taal|Herstart de app om de taal te wijzigen."""

TABLES["pl"] = """Zadania|Plik|Pobrane|Widok|Pomoc
Dodaj adres|Otwórz folder|Zakończ|Otwórz|Postęp|Wznów|Zatrzymaj|Usuń z listy|Przenieś do sejfu|Zatrzymaj wszystko|Uruchom kolejkę|Zatrzymaj kolejkę|Nowa kolejka|Usuń kolejkę|Usuń ukończone|Sejf|Harmonogram|Opcje|Dodaj do przeglądarki|Skróty klawiszowe|Zgłoś problem|O programie|Usuń|Usuń ukończone pozycje|Dodaj do kolejki|Usuń z kolejki|W górę|W dół|Kopiuj adres
Wszystkie|Wideo|Muzyka|Programy|Archiwa|Dokumenty|Torrenty|Inne|Nieukończone|Ukończone|Kolejka główna
Nazwa pliku|Rozmiar|Stan|Pozostały czas|Szybkość|Dodano
W kolejce|Oczekuje|Zaplanowane|Pobieranie|Zatrzymane|Gotowe|Błąd|W sejfie|Już pobrane
Adres|Jakość wideo|Język dźwięku|Cała playlista|Kolejka|Pobierz teraz|Pobierz później|Anuluj|Otwórz .torrent|Pobierz|Wybierz pliki
Adres musi zaczynać się od http://, https:// lub ftp://
Usunąć {n} z listy? Pliki zostaną na komputerze.
Nazwa kolejki:|Najpierw wybierz kolejkę z lewej (nie główną)|Usunąć tę kolejkę? Pozycje zostaną na liście.
Zapisz w|Limit szybkości KB/s (0 = brak)|Połączenia na plik (1-16)|Kolejka: plików naraz (1-8)|Torrent: minuty udostępniania po zakończeniu|Przeglądaj|Domyślna jakość wideo|Uruchamiaj z Windows|Motyw|Jak w Windows|Jasny|Ciemny|Ograniczaj tylko, gdy używam komputera|Język (po ponownym uruchomieniu)|Pokazuj okno postępu po starcie pobierania|Sprawdź liczby|OK
Używaj harmonogramu|Rozpocznij o (GG:MM)|Zatrzymaj o (puste = nigdy)|Data jednorazowa (RRRR-MM-DD)|Co tydzień:|Raz|Pn|Wt|Śr|Cz|Pt|So|Nd|Gdy kolejka się skończy|Nic|Wyłącz komputer|Uśpij|Hibernuj|Zamknij aplikację|Zastosuj|Sprawdź godziny, datę i dni|Kolejka skończona|{action} za {n} s
Nowe hasło (zapomniane = pliki przepadną):|Hasło sejfu:|Wpisz ponownie:|Hasła się różnią|Złe hasło|Najpierw wybierz ukończone pobrania|Przenieś z powrotem do pobranych
Pozycje: {n}|Kolejka działa|Otwórz / Postęp|Zaznacz wszystko|W górę / W dół|Menu kontekstowe|Przechodzenie między polami|Zamknij okno|Pokaż
Zamknij|Połączenia|Części|Pliki|Peery|Trackery|Kawałki|Pobrano|Szybkość|Ma|Odbiór|Wysyłanie|Program|Ustaw
Pasek narzędzi|Kategorie|Pasek stanu|Kolumny|Język|Uruchom ponownie aplikację, aby zmienić język."""

TABLES["uk"] = """Завдання|Файл|Завантаження|Вигляд|Довідка
Додати посилання|Відкрити папку|Вихід|Відкрити|Перебіг|Продовжити|Зупинити|Прибрати|У сейф|Зупинити все|Запустити чергу|Зупинити чергу|Нова черга|Видалити чергу|Прибрати завершені|Сейф|Планувальник|Налаштування|Додати в браузер|Гарячі клавіші|Повідомити про проблему|Про програму|Видалити|Видалити завершені|Додати в чергу|Прибрати з черги|Вище|Нижче|Копіювати адресу
Усі завантаження|Відео|Музика|Програми|Архіви|Документи|Торенти|Інше|Незавершені|Завершені|Основна черга
Ім'я файлу|Розмір|Стан|Залишилось|Швидкість|Додано
У черзі|Очікує|Заплановано|Завантажується|Зупинено|Готово|Помилка|У сейфі|Уже завантажено
Адреса|Якість відео|Мова звуку|Увесь плейлист|Черга|Завантажити зараз|Завантажити пізніше|Скасувати|Відкрити .torrent|Завантажити|Вибір файлів
Адреса має починатися з http://, https:// або ftp://
Прибрати зі списку: {n}? Файли залишаться на ПК.
Назва черги:|Спершу виберіть чергу ліворуч (не основну)|Видалити цю чергу? Завантаження залишаться у списку.
Зберігати в|Обмеження швидкості КБ/с (0 = немає)|З'єднань на файл (1-16)|Черга: файлів одночасно (1-8)|Торент: хвилин роздавати після завершення|Огляд|Типова якість відео|Запускати разом із Windows|Тема|Як у Windows|Світла|Темна|Обмежувати швидкість, лише коли я за ПК|Мова (після перезапуску)|Показувати вікно перебігу на початку|Перевірте числа|Гаразд
Використовувати розклад|Почати о (ГГ:ХХ)|Зупинити о (порожньо = ніколи)|Дата для разового запуску (РРРР-ММ-ДД)|Щотижня:|Один раз|Пн|Вт|Ср|Чт|Пт|Сб|Нд|Коли черга завершиться|Нічого|Вимкнути ПК|Сон|Гібернація|Закрити програму|Застосувати|Перевірте час, дату й дні|Чергу завершено|{action} через {n} с
Новий пароль (забудете — файли пропадуть):|Пароль сейфа:|Введіть ще раз:|Паролі не збігаються|Хибний пароль|Спершу виберіть завершені завантаження|Повернути в завантаження
Завантажень: {n}|Черга працює|Відкрити / Перебіг|Вибрати все|Вище / Нижче|Контекстне меню|Перехід між областями|Закрити вікно|Показати
Закрити|З'єднання|Частини|Файли|Піри|Трекери|Фрагменти|Завантажено|Швидкість|Має|Прийом|Віддача|Програма|Задати
Панель інструментів|Категорії|Рядок стану|Стовпці|Мова|Перезапустіть програму, щоб змінити мову."""

TABLES["ro"] = """Sarcini|Fișier|Descărcări|Vizualizare|Ajutor
Adaugă adresă|Deschide dosarul|Ieșire|Deschide|Progres|Reia|Oprește|Scoate|Mută în seif|Oprește tot|Pornește coada|Oprește coada|Coadă nouă|Șterge coada|Scoate terminatele|Seif|Planificator|Opțiuni|Adaugă în browser|Scurtături de tastatură|Raportează o problemă|Despre|Șterge|Șterge terminatele|Adaugă în coadă|Scoate din coadă|Mută sus|Mută jos|Copiază adresa
Toate descărcările|Video|Muzică|Programe|Arhive|Documente|Torrente|Altele|Neterminate|Terminate|Coada principală
Nume fișier|Mărime|Stare|Timp rămas|Viteză|Adăugat
În coadă|În așteptare|Planificat|Se descarcă|Oprit|Gata|Eșuat|În seif|Deja descărcat
Adresă|Calitate video|Limba audio|Toată lista|Coadă|Descarcă acum|Descarcă mai târziu|Renunță|Deschide .torrent|Descarcă|Alege fișierele
Adresa trebuie să înceapă cu http://, https:// sau ftp://
Scoți {n} din listă? Fișierele rămân pe PC.
Numele cozii:|Alege întâi o coadă din stânga (nu cea principală)|Ștergi această coadă? Descărcările rămân în listă.
Salvează în|Limită de viteză KB/s (0 = fără)|Conexiuni per fișier (1-16)|Coadă: fișiere deodată (1-8)|Torrent: minute de partajare după final|Răsfoiește|Calitate video implicită|Pornește odată cu Windows|Temă|Ca în Windows|Luminoasă|Întunecată|Limitează viteza doar când folosesc PC-ul|Limbă (după repornire)|Arată progresul când începe o descărcare|Verifică numerele|OK
Folosește programarea|Pornește la (HH:MM)|Oprește la (gol = niciodată)|Data pentru o singură dată (AAAA-LL-ZZ)|Săptămânal:|O dată|Lu|Ma|Mi|Jo|Vi|Sâ|Du|Când coada se termină|Nimic|Închide PC-ul|Repaus|Hibernare|Închide aplicația|Aplică|Verifică orele, data și zilele|Coadă terminată|{action} în {n} secunde
Parolă nouă (uitată = fișiere pierdute):|Parola seifului:|Scrie din nou:|Parolele nu se potrivesc|Parolă greșită|Alege întâi descărcări terminate|Mută înapoi în descărcări
{n} descărcări|Coada rulează|Deschide / Progres|Selectează tot|Mută sus / jos|Meniu contextual|Treci între zone|Închide fereastra|Arată
Închide|Conexiuni|Părți|Fișiere|Parteneri|Trackere|Piese|Descărcat|Viteză|Are|Primire|Trimitere|Program|Fixează
Bara de unelte|Categorii|Bara de stare|Coloane|Limbă|Repornește aplicația pentru a schimba limba."""

TABLES["el"] = """Εργασίες|Αρχείο|Λήψεις|Προβολή|Βοήθεια
Προσθήκη διεύθυνσης|Άνοιγμα φακέλου|Έξοδος|Άνοιγμα|Πρόοδος|Συνέχιση|Διακοπή|Αφαίρεση|Μεταφορά στο θησαυροφυλάκιο|Διακοπή όλων|Έναρξη ουράς|Διακοπή ουράς|Νέα ουρά|Διαγραφή ουράς|Αφαίρεση ολοκληρωμένων|Θησαυροφυλάκιο|Προγραμματισμός|Επιλογές|Προσθήκη στον περιηγητή|Συντομεύσεις πληκτρολογίου|Αναφορά προβλήματος|Σχετικά|Διαγραφή|Διαγραφή ολοκληρωμένων|Προσθήκη στην ουρά|Αφαίρεση από την ουρά|Πάνω|Κάτω|Αντιγραφή διεύθυνσης
Όλες οι λήψεις|Βίντεο|Μουσική|Προγράμματα|Συμπιεσμένα|Έγγραφα|Torrent|Άλλα|Ημιτελείς|Ολοκληρωμένες|Κύρια ουρά
Όνομα αρχείου|Μέγεθος|Κατάσταση|Υπόλοιπος χρόνος|Ταχύτητα|Προστέθηκε
Στην ουρά|Αναμονή|Προγραμματισμένη|Λήψη|Διακόπηκε|Έτοιμο|Απέτυχε|Στο θησαυροφυλάκιο|Έχει ήδη ληφθεί
Διεύθυνση|Ποιότητα βίντεο|Γλώσσα ήχου|Όλη η λίστα|Ουρά|Λήψη τώρα|Λήψη αργότερα|Άκυρο|Άνοιγμα .torrent|Λήψη|Επιλογή αρχείων
Η διεύθυνση πρέπει να αρχίζει με http://, https:// ή ftp://
Αφαίρεση {n} από τη λίστα; Τα αρχεία μένουν στον υπολογιστή.
Όνομα ουράς:|Διαλέξτε πρώτα μια ουρά αριστερά (όχι την κύρια)|Διαγραφή της ουράς; Οι λήψεις μένουν στη λίστα.
Αποθήκευση σε|Όριο ταχύτητας KB/s (0 = κανένα)|Συνδέσεις ανά αρχείο (1-16)|Ουρά: αρχεία μαζί (1-8)|Torrent: λεπτά διαμοιρασμού μετά το τέλος|Αναζήτηση|Προεπιλεγμένη ποιότητα βίντεο|Εκκίνηση με τα Windows|Θέμα|Όπως τα Windows|Φωτεινό|Σκοτεινό|Όριο μόνο όσο χρησιμοποιώ τον υπολογιστή|Γλώσσα (μετά την επανεκκίνηση)|Παράθυρο προόδου στην έναρξη|Ελέγξτε τους αριθμούς|OK
Χρήση προγράμματος|Έναρξη στις (ΩΩ:ΛΛ)|Διακοπή στις (κενό = ποτέ)|Ημερομηνία για μία φορά (ΕΕΕΕ-ΜΜ-ΗΗ)|Κάθε εβδομάδα:|Μία φορά|Δευ|Τρί|Τετ|Πέμ|Παρ|Σάβ|Κυρ|Όταν τελειώσει η ουρά|Τίποτα|Τερματισμός|Αναστολή|Αδρανοποίηση|Κλείσιμο εφαρμογής|Εφαρμογή|Ελέγξτε ώρες, ημερομηνία και ημέρες|Η ουρά τελείωσε|{action} σε {n} δευτερόλεπτα
Νέος κωδικός (αν ξεχαστεί, τα αρχεία χάνονται):|Κωδικός θησαυροφυλακίου:|Πληκτρολογήστε ξανά:|Οι κωδικοί δεν ταιριάζουν|Λάθος κωδικός|Επιλέξτε πρώτα ολοκληρωμένες λήψεις|Επιστροφή στις λήψεις
{n} λήψεις|Η ουρά εκτελείται|Άνοιγμα / Πρόοδος|Επιλογή όλων|Πάνω / Κάτω|Μενού δεξιού κλικ|Μετακίνηση μεταξύ τμημάτων|Κλείσιμο παραθύρου|Εμφάνιση
Κλείσιμο|Συνδέσεις|Μέρη|Αρχεία|Ομότιμοι|Ιχνηλάτες|Κομμάτια|Ληφθέντα|Ταχύτητα|Έχει|Κάτω|Πάνω|Πρόγραμμα|Ορισμός
Γραμμή εργαλείων|Κατηγορίες|Γραμμή κατάστασης|Στήλες|Γλώσσα|Επανεκκινήστε την εφαρμογή για αλλαγή γλώσσας."""

TABLES["th"] = """งาน|ไฟล์|ดาวน์โหลด|มุมมอง|ช่วยเหลือ
เพิ่มลิงก์|เปิดโฟลเดอร์|ออก|เปิด|ความคืบหน้า|ดำเนินการต่อ|หยุด|นำออก|ย้ายเข้าตู้นิรภัย|หยุดทั้งหมด|เริ่มคิว|หยุดคิว|คิวใหม่|ลบคิว|นำรายการที่เสร็จออก|ตู้นิรภัย|ตั้งเวลา|ตัวเลือก|เพิ่มในเบราว์เซอร์|ปุ่มลัด|รายงานปัญหา|เกี่ยวกับ|ลบ|ลบรายการที่เสร็จ|เพิ่มเข้าคิว|นำออกจากคิว|เลื่อนขึ้น|เลื่อนลง|คัดลอกที่อยู่
ดาวน์โหลดทั้งหมด|วิดีโอ|เพลง|โปรแกรม|ไฟล์บีบอัด|เอกสาร|ทอร์เรนต์|อื่น ๆ|ยังไม่เสร็จ|เสร็จแล้ว|คิวหลัก
ชื่อไฟล์|ขนาด|สถานะ|เวลาที่เหลือ|ความเร็ว|เพิ่มเมื่อ
อยู่ในคิว|กำลังรอ|ตั้งเวลาไว้|กำลังดาวน์โหลด|หยุดแล้ว|เสร็จ|ล้มเหลว|อยู่ในตู้นิรภัย|ดาวน์โหลดไว้แล้ว
ที่อยู่|คุณภาพวิดีโอ|ภาษาเสียง|ทั้งเพลย์ลิสต์|คิว|ดาวน์โหลดตอนนี้|ดาวน์โหลดภายหลัง|ยกเลิก|เปิด .torrent|ดาวน์โหลด|เลือกไฟล์
ที่อยู่ต้องขึ้นต้นด้วย http://, https:// หรือ ftp://
นำ {n} รายการออกจากรายชื่อ? ไฟล์ยังอยู่ในเครื่อง
ชื่อคิว:|เลือกคิวทางซ้ายก่อน (ไม่ใช่คิวหลัก)|ลบคิวนี้? รายการดาวน์โหลดยังอยู่
บันทึกที่|จำกัดความเร็ว KB/s (0 = ไม่จำกัด)|การเชื่อมต่อต่อไฟล์ (1-16)|คิว: จำนวนไฟล์พร้อมกัน (1-8)|ทอร์เรนต์: แชร์กี่นาทีหลังเสร็จ|เลือกดู|คุณภาพวิดีโอเริ่มต้น|เริ่มพร้อม Windows|ธีม|ตาม Windows|สว่าง|มืด|จำกัดความเร็วเฉพาะตอนที่ฉันใช้เครื่อง|ภาษา (หลังเปิดใหม่)|แสดงหน้าต่างความคืบหน้าเมื่อเริ่ม|ตรวจสอบตัวเลข|ตกลง
ใช้กำหนดการ|เริ่มดาวน์โหลดเวลา (ชช:นน)|หยุดเวลา (ว่าง = ไม่หยุด)|วันที่สำหรับครั้งเดียว (ปปปป-ดด-วว)|ทุกสัปดาห์:|ครั้งเดียว|จ.|อ.|พ.|พฤ.|ศ.|ส.|อา.|เมื่อคิวเสร็จ|ไม่ทำอะไร|ปิดเครื่อง|พักเครื่อง|ไฮเบอร์เนต|ปิดแอป|ใช้|ตรวจสอบเวลา วันที่ และวัน|คิวเสร็จแล้ว|{action} ใน {n} วินาที
รหัสผ่านใหม่ (ถ้าลืม ไฟล์จะหาย):|รหัสผ่านตู้นิรภัย:|พิมพ์อีกครั้ง:|รหัสผ่านไม่ตรงกัน|รหัสผ่านผิด|เลือกรายการที่เสร็จแล้วก่อน|ย้ายกลับไปที่ดาวน์โหลด
{n} รายการ|คิวกำลังทำงาน|เปิด / ความคืบหน้า|เลือกทั้งหมด|เลื่อนขึ้น / ลง|เมนูคลิกขวา|สลับระหว่างส่วน|ปิดหน้าต่าง|แสดง
ปิด|การเชื่อมต่อ|ส่วน|ไฟล์|เพียร์|แทร็กเกอร์|ชิ้น|ดาวน์โหลดแล้ว|ความเร็ว|มี|รับ|ส่ง|โปรแกรม|ตั้งค่า
แถบเครื่องมือ|หมวดหมู่|แถบสถานะ|คอลัมน์|ภาษา|เปิดแอปใหม่เพื่อเปลี่ยนภาษา"""

TABLES["ms"] = """Tugas|Fail|Muat turun|Paparan|Bantuan
Tambah URL|Buka folder|Keluar|Buka|Kemajuan|Sambung|Henti|Keluarkan|Pindah ke peti|Henti semua|Mula giliran|Henti giliran|Giliran baharu|Padam giliran|Keluarkan yang selesai|Peti|Penjadual|Pilihan|Tambah ke pelayar|Pintasan papan kekunci|Lapor masalah|Perihal|Padam|Padam yang selesai|Tambah ke giliran|Keluarkan dari giliran|Naik|Turun|Salin alamat
Semua muat turun|Video|Muzik|Program|Termampat|Dokumen|Torrent|Lain-lain|Belum selesai|Selesai|Giliran utama
Nama fail|Saiz|Status|Masa berbaki|Kelajuan|Ditambah
Dalam giliran|Menunggu|Dijadualkan|Memuat turun|Berhenti|Siap|Gagal|Dalam peti|Sudah dimuat turun
Alamat|Kualiti video|Bahasa audio|Seluruh senarai main|Giliran|Muat turun sekarang|Muat turun kemudian|Batal|Buka .torrent|Muat turun|Pilih fail
Alamat mesti bermula dengan http://, https:// atau ftp://
Keluarkan {n} daripada senarai? Fail kekal dalam PC.
Nama giliran:|Pilih giliran di tepi dahulu (bukan yang utama)|Padam giliran ini? Muat turunnya kekal dalam senarai.
Simpan ke|Had kelajuan KB/s (0 = tiada)|Sambungan setiap fail (1-16)|Giliran: fail serentak (1-8)|Torrent: minit berkongsi selepas siap|Layari|Kualiti video lalai|Mula bersama Windows|Tema|Ikut Windows|Cerah|Gelap|Hadkan kelajuan hanya semasa saya guna PC|Bahasa (selepas mula semula)|Papar tetingkap kemajuan apabila bermula|Semak nombor|OK
Guna jadual|Mula pada (JJ:MM)|Henti pada (kosong = tidak sekali)|Tarikh sekali sahaja (TTTT-BB-HH)|Setiap minggu:|Sekali|Isn|Sel|Rab|Kha|Jum|Sab|Ahd|Apabila giliran selesai|Tiada|Tutup PC|Tidur|Hibernasi|Tutup aplikasi|Guna|Semak masa, tarikh dan hari|Giliran selesai|{action} dalam {n} saat
Kata laluan baharu (jika lupa, fail hilang):|Kata laluan peti:|Taip sekali lagi:|Kata laluan tidak sepadan|Kata laluan salah|Pilih muat turun yang selesai dahulu|Pindah semula ke muat turun
{n} muat turun|Giliran berjalan|Buka / Kemajuan|Pilih semua|Naik / Turun|Menu klik kanan|Beralih antara bahagian|Tutup tetingkap|Papar
Tutup|Sambungan|Bahagian|Fail|Rakan|Penjejak|Cebisan|Dimuat turun|Kelajuan|Ada|Turun|Naik|Program|Tetapkan
Bar alat|Kategori|Bar status|Lajur|Bahasa|Mulakan semula aplikasi untuk menukar bahasa."""

TABLES["ta"] = """பணிகள்|கோப்பு|பதிவிறக்கங்கள்|காட்சி|உதவி
முகவரி சேர்|கோப்புறையைத் திற|வெளியேறு|திற|முன்னேற்றம்|தொடர்|நிறுத்து|நீக்கு|பெட்டகத்தில் வை|அனைத்தையும் நிறுத்து|வரிசையைத் தொடங்கு|வரிசையை நிறுத்து|புதிய வரிசை|வரிசையை அழி|முடிந்தவற்றை நீக்கு|பெட்டகம்|நேர அட்டவணை|அமைப்புகள்|உலாவியில் சேர்|விசைப்பலகைக் குறுக்குவழிகள்|சிக்கலைத் தெரிவி|பற்றி|அழி|முடிந்தவற்றை அழி|வரிசையில் சேர்|வரிசையிலிருந்து நீக்கு|மேலே நகர்த்து|கீழே நகர்த்து|முகவரியை நகலெடு
அனைத்துப் பதிவிறக்கங்கள்|வீடியோ|இசை|நிரல்கள்|சுருக்கப்பட்டவை|ஆவணங்கள்|டொரண்ட்|மற்றவை|முடியாதவை|முடிந்தவை|முதன்மை வரிசை
கோப்புப் பெயர்|அளவு|நிலை|மீதி நேரம்|வேகம்|சேர்த்த நேரம்
வரிசையில்|காத்திருக்கிறது|அட்டவணையில்|பதிவிறங்குகிறது|நிறுத்தப்பட்டது|முடிந்தது|தோல்வி|பெட்டகத்தில்|ஏற்கனவே பதிவிறக்கப்பட்டது
முகவரி|வீடியோ தரம்|ஒலி மொழி|முழு பிளேலிஸ்ட்|வரிசை|இப்போது பதிவிறக்கு|பிறகு பதிவிறக்கு|ரத்து|.torrent திற|பதிவிறக்கு|கோப்புகளைத் தேர்
முகவரி http://, https:// அல்லது ftp:// எனத் தொடங்க வேண்டும்
பட்டியலிலிருந்து {n} நீக்கவா? கோப்புகள் கணினியில் இருக்கும்.
வரிசையின் பெயர்:|முதலில் இடப்பக்கத்தில் ஒரு வரிசையைத் தேரவும் (முதன்மை அல்ல)|இந்த வரிசையை அழிக்கவா? பதிவிறக்கங்கள் பட்டியலில் இருக்கும்.
சேமிக்கும் இடம்|வேக வரம்பு KB/s (0 = இல்லை)|கோப்புக்கு இணைப்புகள் (1-16)|வரிசை: ஒரே நேரத்தில் கோப்புகள் (1-8)|டொரண்ட்: முடிந்தபின் பகிரும் நிமிடங்கள்|உலாவு|இயல்பு வீடியோ தரம்|Windows உடன் தொடங்கு|தோற்றம்|Windows போல|ஒளிர்|இருள்|நான் கணினியில் இருக்கும்போது மட்டும் வேகத்தைக் குறை|மொழி (மீண்டும் திறந்தபின்)|பதிவிறக்கம் தொடங்கும்போது முன்னேற்றச் சாளரம் காட்டு|எண்களைச் சரிபார்க்கவும்|சரி
அட்டவணையைப் பயன்படுத்து|தொடங்கும் நேரம் (HH:MM)|நிறுத்தும் நேரம் (வெற்று = இல்லை)|ஒருமுறைக்கான தேதி (YYYY-MM-DD)|வாரந்தோறும்:|ஒருமுறை|திங்|செவ்|புத|வியா|வெள்|சனி|ஞாயி|வரிசை முடிந்ததும்|எதுவும் இல்லை|கணினியை அணை|உறக்கம்|ஆழ்உறக்கம்|செயலியை மூடு|செயல்படுத்து|நேரம், தேதி, நாட்களைச் சரிபார்க்கவும்|வரிசை முடிந்தது|{n} வினாடிகளில் {action}
புதிய கடவுச்சொல் (மறந்தால் கோப்புகள் போய்விடும்):|பெட்டகக் கடவுச்சொல்:|மீண்டும் தட்டச்சு செய்:|கடவுச்சொற்கள் பொருந்தவில்லை|தவறான கடவுச்சொல்|முதலில் முடிந்த பதிவிறக்கங்களைத் தேரவும்|பதிவிறக்கங்களுக்குத் திருப்பு
{n} பதிவிறக்கங்கள்|வரிசை இயங்குகிறது|திற / முன்னேற்றம்|அனைத்தையும் தேர்|மேலே / கீழே நகர்த்து|வலச் சொடுக்கு மெனு|பகுதிகளுக்கிடையே செல்|சாளரத்தை மூடு|காட்டு
மூடு|இணைப்புகள்|பகுதிகள்|கோப்புகள்|சகாக்கள்|டிராக்கர்கள்|துண்டுகள்|பதிவிறங்கியது|வேகம்|உள்ளது|இறக்கம்|ஏற்றம்|நிரல்|அமை
கருவிப்பட்டை|வகைகள்|நிலைப்பட்டை|நெடுவரிசைகள்|மொழி|மொழியை மாற்ற செயலியை மீண்டும் திறக்கவும்."""

TABLES["te"] = """పనులు|ఫైల్|డౌన్‌లోడ్‌లు|వీక్షణ|సహాయం
లింక్ చేర్చు|ఫోల్డర్ తెరువు|నిష్క్రమించు|తెరువు|పురోగతి|కొనసాగించు|ఆపు|తీసివేయి|ఖజానాకు తరలించు|అన్నీ ఆపు|క్యూ ప్రారంభించు|క్యూ ఆపు|కొత్త క్యూ|క్యూ తొలగించు|పూర్తైనవి తీసివేయి|ఖజానా|షెడ్యూలర్|ఎంపికలు|బ్రౌజర్‌కు చేర్చు|కీబోర్డ్ సత్వరమార్గాలు|సమస్య తెలపండి|గురించి|తొలగించు|పూర్తైనవి తొలగించు|క్యూకు చేర్చు|క్యూ నుండి తీయి|పైకి|కిందికి|చిరునామా కాపీ
అన్ని డౌన్‌లోడ్‌లు|వీడియో|సంగీతం|ప్రోగ్రాములు|కుదించినవి|పత్రాలు|టోరెంట్లు|ఇతర|పూర్తికానివి|పూర్తైనవి|ప్రధాన క్యూ
ఫైల్ పేరు|పరిమాణం|స్థితి|మిగిలిన సమయం|వేగం|చేర్చిన సమయం
క్యూలో|వేచి ఉంది|షెడ్యూల్ చేయబడింది|డౌన్‌లోడ్ అవుతోంది|ఆగింది|పూర్తయింది|విఫలం|ఖజానాలో|ఇప్పటికే డౌన్‌లోడ్ అయింది
చిరునామా|వీడియో నాణ్యత|ఆడియో భాష|మొత్తం ప్లేలిస్ట్|క్యూ|ఇప్పుడే డౌన్‌లోడ్|తర్వాత డౌన్‌లోడ్|రద్దు|.torrent తెరువు|డౌన్‌లోడ్|ఫైళ్లు ఎంచుకోండి
చిరునామా http://, https:// లేదా ftp:// తో మొదలవ్వాలి
జాబితా నుండి {n} తీసివేయాలా? ఫైళ్లు PCలోనే ఉంటాయి.
క్యూ పేరు:|ముందు ఎడమవైపు ఒక క్యూ ఎంచుకోండి (ప్రధానం కాదు)|ఈ క్యూ తొలగించాలా? డౌన్‌లోడ్‌లు జాబితాలో ఉంటాయి.
ఇక్కడ భద్రపరచు|వేగ పరిమితి KB/s (0 = లేదు)|ఫైల్‌కు కనెక్షన్లు (1-16)|క్యూ: ఒకేసారి ఫైళ్లు (1-8)|టోరెంట్: పూర్తయ్యాక ఎన్ని నిమిషాలు పంచాలి|వెతుకు|డిఫాల్ట్ వీడియో నాణ్యత|Windows తో ప్రారంభించు|థీమ్|Windows లాగా|లేత|ముదురు|నేను PC వాడుతున్నప్పుడే వేగం పరిమితం చేయి|భాష (మళ్లీ తెరిచాక)|డౌన్‌లోడ్ మొదలవగానే పురోగతి విండో చూపు|సంఖ్యలు సరిచూడండి|సరే
షెడ్యూల్ వాడు|ప్రారంభ సమయం (HH:MM)|ఆపే సమయం (ఖాళీ = ఎప్పటికీ కాదు)|ఒక్కసారి తేదీ (YYYY-MM-DD)|ప్రతి వారం:|ఒక్కసారి|సోమ|మంగళ|బుధ|గురు|శుక్ర|శని|ఆది|క్యూ పూర్తయ్యాక|ఏమీ లేదు|PC ఆపివేయి|స్లీప్|హైబర్నేట్|యాప్ మూసివేయి|వర్తింపజేయి|సమయాలు, తేదీ, రోజులు సరిచూడండి|క్యూ పూర్తయింది|{n} సెకన్లలో {action}
కొత్త పాస్‌వర్డ్ (మరిచిపోతే ఫైళ్లు పోతాయి):|ఖజానా పాస్‌వర్డ్:|మళ్లీ టైప్ చేయండి:|పాస్‌వర్డ్‌లు సరిపోలలేదు|తప్పు పాస్‌వర్డ్|ముందు పూర్తైన డౌన్‌లోడ్‌లు ఎంచుకోండి|డౌన్‌లోడ్‌లకు తిరిగి తరలించు
{n} డౌన్‌లోడ్‌లు|క్యూ నడుస్తోంది|తెరువు / పురోగతి|అన్నీ ఎంచుకో|పైకి / కిందికి|కుడి క్లిక్ మెనూ|భాగాల మధ్య కదలండి|విండో మూసివేయి|చూపు
మూసివేయి|కనెక్షన్లు|భాగాలు|ఫైళ్లు|పీర్లు|ట్రాకర్లు|ముక్కలు|డౌన్‌లోడ్ అయినది|వేగం|ఉంది|డౌన్|అప్|ప్రోగ్రామ్|అమర్చు
టూల్‌బార్|వర్గాలు|స్థితి పట్టీ|నిలువు వరుసలు|భాష|భాష మార్చడానికి యాప్‌ను మళ్లీ తెరవండి."""

TABLES["mr"] = """कामे|फाइल|डाउनलोड|दृश्य|मदत
लिंक जोडा|फोल्डर उघडा|बाहेर पडा|उघडा|प्रगती|पुन्हा सुरू करा|थांबवा|काढा|तिजोरीत ठेवा|सर्व थांबवा|रांग सुरू करा|रांग थांबवा|नवी रांग|रांग हटवा|पूर्ण झालेले काढा|तिजोरी|वेळापत्रक|पर्याय|ब्राउझरमध्ये जोडा|कीबोर्ड शॉर्टकट|अडचण कळवा|विषयी|हटवा|पूर्ण झालेले हटवा|रांगेत जोडा|रांगेतून काढा|वर न्या|खाली न्या|पत्ता कॉपी करा
सर्व डाउनलोड|व्हिडिओ|संगीत|प्रोग्राम|संकुचित|दस्तऐवज|टोरेंट|इतर|अपूर्ण|पूर्ण|मुख्य रांग
फाइलचे नाव|आकार|स्थिती|उरलेला वेळ|वेग|जोडले
रांगेत|प्रतीक्षेत|नियोजित|डाउनलोड होत आहे|थांबवले|झाले|अयशस्वी|तिजोरीत|आधीच डाउनलोड झाले
पत्ता|व्हिडिओ गुणवत्ता|ऑडिओ भाषा|संपूर्ण प्लेलिस्ट|रांग|आत्ता डाउनलोड करा|नंतर डाउनलोड करा|रद्द करा|.torrent उघडा|डाउनलोड करा|फाइल्स निवडा
पत्ता http://, https:// किंवा ftp:// ने सुरू व्हावा
यादीतून {n} काढायचे? फाइल्स PC वर राहतील.
रांगेचे नाव:|आधी डावीकडून एक रांग निवडा (मुख्य नाही)|ही रांग हटवायची? डाउनलोड यादीत राहतील.
येथे जतन करा|वेग मर्यादा KB/s (0 = नाही)|प्रति फाइल जोडण्या (1-16)|रांग: एकावेळी फाइल्स (1-8)|टोरेंट: पूर्ण झाल्यावर किती मिनिटे शेअर|निवडा|मूळ व्हिडिओ गुणवत्ता|Windows सोबत सुरू करा|थीम|Windows प्रमाणे|फिकट|गडद|मी PC वापरत असतानाच वेग मर्यादित करा|भाषा (पुन्हा उघडल्यावर)|डाउनलोड सुरू होताच प्रगती विंडो दाखवा|आकडे तपासा|ठीक
वेळापत्रक वापरा|डाउनलोड सुरू करा (HH:MM)|डाउनलोड थांबवा (रिकामे = कधीच नाही)|एकदाची तारीख (YYYY-MM-DD)|दर आठवड्याला:|एकदा|सोम|मंगळ|बुध|गुरु|शुक्र|शनि|रवि|रांग संपल्यावर|काही नाही|PC बंद करा|स्लीप|हायबरनेट|अ‍ॅप बंद करा|लागू करा|वेळा, तारीख आणि दिवस तपासा|रांग संपली|{n} सेकंदांत {action}
नवा पासवर्ड (विसरल्यास फाइल्स जातील):|तिजोरीचा पासवर्ड:|पुन्हा टाइप करा:|पासवर्ड जुळत नाहीत|चुकीचा पासवर्ड|आधी पूर्ण झालेले डाउनलोड निवडा|डाउनलोडमध्ये परत आणा
{n} डाउनलोड|रांग चालू आहे|उघडा / प्रगती|सर्व निवडा|वर / खाली न्या|उजवे-क्लिक मेनू|भागांमध्ये फिरा|विंडो बंद करा|दाखवा
बंद करा|जोडण्या|भाग|फाइल्स|पीअर|ट्रॅकर|तुकडे|डाउनलोड झालेले|वेग|आहे|डाउन|अप|प्रोग्राम|सेट करा
टूलबार|वर्ग|स्थिती पट्टी|स्तंभ|भाषा|भाषा बदलण्यासाठी अ‍ॅप पुन्हा उघडा."""
