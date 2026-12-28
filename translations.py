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
