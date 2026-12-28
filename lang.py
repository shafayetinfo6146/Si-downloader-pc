"""Interface languages. Add a language by adding one more table."""
NAMES = {"en": "English", "bn": "বাংলা"}
TABLES = {"bn": {
    "Tasks": "কাজ", "File": "ফাইল", "Downloads": "ডাউনলোড", "Help": "সাহায্য",
    "Add URL": "লিংক যোগ", "Open folder": "ফোল্ডার খুলুন", "Quit": "বন্ধ করুন", "Open": "খুলুন",
    "Resume": "আবার শুরু", "Stop": "থামান", "Remove": "সরান", "Move to vault": "ভল্টে রাখুন",
    "Stop all": "সব থামান", "Start queue": "কিউ চালু", "Stop queue": "কিউ বন্ধ",
    "Remove finished": "শেষ হওয়া সরান", "Vault": "ভল্ট", "Scheduler": "শিডিউল", "Options": "সেটিংস",
    "Add to browser": "ব্রাউজারে যোগ করুন", "About": "পরিচিতি", "Delete": "মুছুন",
    "Delete finished": "শেষ হওয়া মুছুন", "Add to queue": "কিউতে দিন", "Remove from queue": "কিউ থেকে সরান",
    "Move up": "ওপরে নিন", "Move down": "নিচে নিন", "Copy address": "লিংক কপি",
    "All downloads": "সব ডাউনলোড", "Video": "ভিডিও", "Music": "গান", "Programs": "প্রোগ্রাম",
    "Compressed": "জিপ ফাইল", "Documents": "ডকুমেন্ট", "Torrents": "টরেন্ট", "Other": "অন্যান্য",
    "Unfinished": "অসমাপ্ত", "Finished": "সম্পন্ন",
    "File name": "ফাইলের নাম", "Size": "সাইজ", "Status": "অবস্থা", "Time left": "বাকি সময়",
    "Transfer rate": "গতি", "Added": "যোগের সময়",
    "Queued": "কিউতে", "Waiting": "অপেক্ষায়", "Scheduled": "শিডিউল করা", "Stopped": "থামানো",
    "Done": "সম্পন্ন", "Failed": "ব্যর্থ", "In vault": "ভল্টে",
    "Address": "লিংক", "Video quality": "ভিডিওর মান", "Audio language": "অডিওর ভাষা",
    "Whole playlist": "পুরো প্লেলিস্ট", "Download now": "এখনই নামান", "Download later": "পরে নামান",
    "Cancel": "বাতিল", "Open .torrent": ".torrent খুলুন", "Download": "নামান", "Choose files": "ফাইল বাছুন",
    "Save to": "সেভ হবে", "Speed limit KB/s (0 = none)": "গতির সীমা KB/s (0 = নেই)",
    "Connections per file (1-16)": "প্রতি ফাইলে সংযোগ (1-16)",
    "Queue: files at once (1-8)": "কিউ: একসাথে কয়টা (1-8)",
    "Torrent: share for minutes after finishing": "টরেন্ট: শেষে কত মিনিট শেয়ার",
    "Browse": "বাছুন", "Default video quality": "ডিফল্ট ভিডিওর মান",
    "Start with Windows": "Windows-এর সাথে চালু", "Dark mode": "ডার্ক মোড",
    "Language (after restart)": "ভাষা (আবার চালু করলে)", "OK": "ঠিক আছে", "Show": "দেখান",
    "Theme": "রং", "Same as Windows": "Windows-এর মতো", "Light": "সাদা", "Dark": "ডার্ক",
    "Keyboard shortcuts": "কিবোর্ড শর্টকাট", "Open / Progress": "খোলা / অগ্রগতি", "Select all": "সব বাছুন",
    "Move up / Move down": "ওপরে / নিচে নিন", "Right-click menu": "ডান-ক্লিক মেনু",
    "Move between parts": "এক অংশ থেকে আরেক অংশে", "Close a window": "জানালা বন্ধ",
    "Progress": "অগ্রগতি", "Close": "জানালা বন্ধ", "Connections": "সংযোগ", "Parts": "অংশ", "Files": "ফাইল",
    "Peers": "পিয়ার", "Trackers": "ট্র্যাকার", "Pieces": "টুকরো", "Downloaded": "নেমেছে", "Speed": "গতি",
    "Has": "আছে", "Down": "নামছে", "Up": "উঠছে", "Program": "প্রোগ্রাম", "Queue": "কিউ",
    "New queue": "নতুন কিউ", "Delete queue": "কিউ মুছুন", "Name of the queue:": "কিউর নাম:",
    "Main queue": "মূল কিউ", "Select a queue on the left first (not the main one)": "আগে বাঁ দিক থেকে কিউ বাছুন (মূল কিউ নয়)",
    "Delete this queue? Its downloads stay in the list.": "কিউটা মুছবেন? ডাউনলোডগুলো তালিকায় থাকবে।",
    "Show a progress window when a download starts": "ডাউনলোড শুরু হলে অগ্রগতির জানালা দেখাও",
    "Limit speed only while I use the PC": "শুধু আমি পিসিতে থাকলে গতি সীমিত করুন", "Apply": "প্রয়োগ করুন",
}}
current = ["en"]


def tr(text):
    return TABLES.get(current[0], {}).get(text, text)
