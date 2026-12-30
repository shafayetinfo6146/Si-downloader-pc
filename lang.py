"""Interface languages. To add one, add its table to translations.py and its name here."""
import ctypes, locale
import translations

NAMES = {"en": "English", "bn": "বাংলা", "hi": "हिन्दी", "ur": "اردو", "ar": "العربية", "fa": "فارسی",
         "es": "Español", "fr": "Français", "de": "Deutsch", "pt": "Português", "it": "Italiano",
         "ru": "Русский", "tr": "Türkçe", "id": "Bahasa Indonesia", "vi": "Tiếng Việt", "zh": "中文",
         "ja": "日本語", "ko": "한국어", "nl": "Nederlands", "pl": "Polski", "uk": "Українська", "ro": "Română",
         "el": "Ελληνικά", "th": "ไทย", "ms": "Bahasa Melayu", "ta": "தமிழ்", "te": "తెలుగు", "mr": "मराठी"}
RTL = {"ar", "fa", "ur"}
current = ["en"]


def _split(text):
    return [part for line in text.split("\n") for part in line.split("|")]


TABLES = {code: dict(zip(_split(translations.KEYS), _split(text))) for code, text in translations.TABLES.items()}


# texts added after the other languages were written; they fall back to English
TABLES["bn"].update({
    "Properties": "বিবরণ", "Search": "খুঁজুন", "Download finished": "ডাউনলোড শেষ",
    "Tell me when a download finishes": "ডাউনলোড শেষ হলে জানাও",
    "Also delete the files from the PC": "পিসি থেকে ফাইলও মুছে ফেলো", "Check for updates": "আপডেট দেখুন",
    "This is the newest version.": "এটাই সবচেয়ে নতুন সংস্করণ।",
    "A newer version is ready. Open its page?": "নতুন সংস্করণ এসেছে। পাতাটা খুলব?",
    "Download File Info": "ডাউনলোডের তথ্য", "Category": "ধরন", "Save in": "যে ফোল্ডারে থাকবে",
    "The video's own title": "ভিডিওর নিজের নাম", "Don't ask again": "আর জিজ্ঞেস কোরো না",
    "Start download": "ডাউনলোড শুরু", "Ask before a download from the browser starts":
    "ব্রাউজার থেকে ডাউনলোড শুরুর আগে জিজ্ঞেস করো", "The file is saved as": "ফাইলটা আছে",
    "Open with...": "যা দিয়ে খুলবে...", "Don't show this dialog again": "এই জানালা আর দেখিও না",
    "Download status": "ডাউনলোডের অবস্থা", "Speed limiter": "স্পিড সীমা", "Options on completion": "শেষ হলে",
    "File size": "ফাইলের আকার", "Resume capability": "থামিয়ে আবার চালানো যাবে", "Yes": "হ্যাঁ",
    "Exit SI Downloader when done": "শেষ হলে SI Downloader বন্ধ করো", "<< Hide details": "<< বিস্তারিত লুকাও",
    "Show details >>": "বিস্তারিত দেখাও >>", "Pause": "থামাও",
    "Start positions and download progress by connections": "প্রতিটি কানেকশন কোথা থেকে কতটা নামিয়েছে",
    "Receiving data...": "ডেটা আসছে...", "Connecting...": "সংযোগ হচ্ছে...",
})


def tr_in(code, text):
    return TABLES.get(code, {}).get(text, text)


def tr(text):
    return tr_in(current[0], text)


def system():
    """The Windows display language, when we have it."""
    try:
        code = locale.windows_locale[ctypes.windll.kernel32.GetUserDefaultUILanguage()].split("_")[0]
    except (AttributeError, KeyError, OSError):
        return "en"
    return code if code in NAMES else "en"
