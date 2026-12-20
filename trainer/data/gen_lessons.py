"""Generate the study lessons (English, Hindi, Malayalam, Maths, EVS) for Pre-KG, LKG and UKG.
Writes backend/internal/lessons/lessons.json, which the Go backend embeds.

    python3 trainer/data/gen_lessons.py backend/internal/lessons/lessons.json
"""
import json, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "lessons.json"

SUBJECTS = [
    {"id": "english", "name": "English", "native": "English", "icon": "🔤", "color": "#4c9bf0", "lang": "en-IN"},
    {"id": "hindi", "name": "Hindi", "native": "हिंदी", "icon": "🪷", "color": "#f4845f", "lang": "hi-IN"},
    {"id": "malayalam", "name": "Malayalam", "native": "മലയാളം", "icon": "🌴", "color": "#2a9d8f", "lang": "ml-IN"},
    {"id": "maths", "name": "Maths", "native": "Maths", "icon": "🔢", "color": "#9b5de5", "lang": "en-IN"},
    {"id": "evs", "name": "Environment", "native": "EVS", "icon": "🌍", "color": "#80b918", "lang": "en-IN"},
    {"id": "activity", "name": "Activities", "native": "Play", "icon": "🎨", "color": "#ef6f8e", "lang": "en-IN"},
]

def card(front, label="", emoji="", extra="", speak=None):
    return {"front": front, "label": label, "emoji": emoji, "extra": extra,
            "speak": speak if speak is not None else " ".join(x for x in [front, label] if x)}

def lesson(id, title, icon, items, tip=""):
    return {"id": id, "title": title, "icon": icon, "tip": tip, "items": items}

# ------------------------------------------------------------------ ENGLISH
ALPHA = [("A", "Apple", "🍎", "a"), ("B", "Ball", "⚽", "b"), ("C", "Cat", "🐱", "k"), ("D", "Dog", "🐶", "d"),
         ("E", "Egg", "🥚", "e"), ("F", "Fish", "🐟", "f"), ("G", "Goat", "🐐", "g"), ("H", "Hen", "🐔", "h"),
         ("I", "Igloo", "🧊", "i"), ("J", "Jug", "🫖", "j"), ("K", "Kite", "🪁", "k"), ("L", "Lion", "🦁", "l"),
         ("M", "Mango", "🥭", "m"), ("N", "Nest", "🪺", "n"), ("O", "Ox", "🐂", "o"), ("P", "Parrot", "🦜", "p"),
         ("Q", "Queen", "👸", "kw"), ("R", "Rabbit", "🐰", "r"), ("S", "Sun", "☀️", "s"), ("T", "Tiger", "🐯", "t"),
         ("U", "Umbrella", "☂️", "u"), ("V", "Van", "🚐", "v"), ("W", "Watch", "⌚", "w"), ("X", "Box", "📦", "ks"),
         ("Y", "Yak", "🐃", "y"), ("Z", "Zebra", "🦓", "z")]
alphabet = [card(f"{L}{L.lower()}", f"{L} for {w}", e, speak=f"{L} for {w}") for L, w, e, _ in ALPHA]
phonics = [card(L.lower(), w, e, f"/{s}/", speak=f"{L.lower()} says {s}, as in {w}") for L, w, e, s in ALPHA]
CVC = [("cat", "🐱"), ("bat", "🦇"), ("hat", "👒"), ("pen", "🖊️"), ("hen", "🐔"), ("ten", "🔟"), ("pig", "🐷"),
       ("pin", "📌"), ("six", "6️⃣"), ("dog", "🐶"), ("pot", "🍯"), ("box", "📦"), ("sun", "☀️"), ("bus", "🚌"),
       ("cup", "☕"), ("bug", "🐛")]
cvc = [card(w, "-".join(w), e, speak=f"{' '.join(w)}. {w}") for w, e in CVC]
SIGHT = ["I", "a", "the", "is", "and", "can", "see", "my", "go", "we", "up", "in", "to", "you", "look", "play"]
sight = [card(w, "", "👀" if w == "look" else "", speak=w) for w in SIGHT]
OPP = [("big", "small", "🐘", "🐜"), ("hot", "cold", "🔥", "🧊"), ("up", "down", "⬆️", "⬇️"), ("day", "night", "☀️", "🌙"),
       ("happy", "sad", "😀", "😢"), ("fast", "slow", "🐇", "🐢"), ("full", "empty", "🥛", "🫙"), ("open", "close", "📖", "📕")]
opposites = [card(f"{a} ↔ {b}", "", f"{ea} {eb}", speak=f"{a}. The opposite is {b}") for a, b, ea, eb in OPP]
SENT = [("The cat is on the mat.", "🐱"), ("I see a red bus.", "🚌"), ("The sun is hot.", "☀️"),
        ("I like mango.", "🥭"), ("The dog can run.", "🐶"), ("We go to school.", "🏫")]
sentences = [card(s, "", e, speak=s) for s, e in SENT]

english = {
    "Pre-KG": [lesson("en-abc", "Alphabet A–Z", "🔤", alphabet, "Show the letter, say the word, find a real object.")],
    "LKG": [lesson("en-phonics", "Letter Sounds", "🗣️", phonics, "Teach the sound first, then the letter name."),
            lesson("en-opposites", "Opposites", "↔️", opposites)],
    "UKG": [lesson("en-cvc", "Read CVC Words", "📖", cvc, "Sound out each letter, then blend fast."),
            lesson("en-sight", "Sight Words", "👀", sight, "Read these by sight, without sounding out."),
            lesson("en-sentences", "Simple Sentences", "✏️", sentences)],
}

# ------------------------------------------------------------------ HINDI
SWAR = [("अ", "अनार", "🍎", "a"), ("आ", "आम", "🥭", "aa"), ("इ", "इमली", "🫛", "i"), ("ई", "ईख", "🎋", "ee"),
        ("उ", "उल्लू", "🦉", "u"), ("ऊ", "ऊन", "🧶", "oo"), ("ऋ", "ऋषि", "🧘", "ri"), ("ए", "एड़ी", "🦶", "e"),
        ("ऐ", "ऐनक", "👓", "ai"), ("ओ", "ओखली", "🥣", "o"), ("औ", "औरत", "👩", "au"), ("अं", "अंगूर", "🍇", "an")]
VYANJAN = [("क", "कबूतर", "🕊️"), ("ख", "खरगोश", "🐰"), ("ग", "गमला", "🪴"), ("घ", "घड़ी", "⏰"), ("च", "चम्मच", "🥄"),
           ("छ", "छतरी", "☂️"), ("ज", "जहाज़", "🚢"), ("झ", "झंडा", "🚩"), ("ट", "टमाटर", "🍅"), ("ड", "डमरू", "🥁"),
           ("त", "तरबूज़", "🍉"), ("द", "दवात", "🖋️"), ("ध", "धनुष", "🏹"), ("न", "नल", "🚰"), ("प", "पतंग", "🪁"),
           ("फ", "फल", "🍎"), ("ब", "बतख", "🦆"), ("भ", "भालू", "🐻"), ("म", "मछली", "🐟"), ("य", "यज्ञ", "🔥"),
           ("र", "रथ", "🛺"), ("ल", "लट्टू", "🪀"), ("व", "वकील", "👨‍⚖️"), ("स", "सपेरा", "🐍"), ("ह", "हल", "🌾")]
MATRA = [("का", "ा", "काला"), ("कि", "ि", "किताब"), ("की", "ी", "कीड़ा"), ("कु", "ु", "कुत्ता"), ("कू", "ू", "कूलर"),
         ("के", "े", "केला"), ("कै", "ै", "कैंची"), ("को", "ो", "कोयल"), ("कौ", "ौ", "कौआ")]
HNUM = ["एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ", "दस", "ग्यारह", "बारह", "तेरह", "चौदह",
        "पंद्रह", "सोलह", "सत्रह", "अठारह", "उन्नीस", "बीस"]
HDIG = "०१२३४५६७८९"
def hdigits(n): return "".join(HDIG[int(c)] for c in str(n))
TWO = [("जल", "💧"), ("फल", "🍎"), ("घर", "🏠"), ("नल", "🚰"), ("बस", "🚌"), ("कप", "☕"), ("रथ", "🛺"), ("हल", "🌾")]

hindi = {
    "Pre-KG": [lesson("hi-swar-1", "स्वर (पहले छह)", "🪷", [card(c, f"{c} से {w}", e, tr, speak=f"{c} से {w}") for c, w, e, tr in SWAR[:6]],
                      "Say each sound slowly and point to the picture.")],
    "LKG": [lesson("hi-swar", "स्वर – Vowels", "🪷", [card(c, f"{c} से {w}", e, tr, speak=f"{c} से {w}") for c, w, e, tr in SWAR]),
            lesson("hi-num-10", "गिनती १–१०", "🔢", [card(hdigits(i), HNUM[i - 1], "", str(i), speak=HNUM[i - 1]) for i in range(1, 11)])],
    "UKG": [lesson("hi-vyanjan", "व्यंजन – Consonants", "📜", [card(c, f"{c} से {w}", e, speak=f"{c} से {w}") for c, w, e in VYANJAN]),
            lesson("hi-matra", "मात्राएँ – Matras", "✍️", [card(s, word, "", f"क + {m}", speak=f"{s}, {word}") for s, m, word in MATRA]),
            lesson("hi-two", "दो अक्षर वाले शब्द", "📖", [card(w, "-".join(w), e, speak=w) for w, e in TWO]),
            lesson("hi-num-20", "गिनती ११–२०", "🔢", [card(hdigits(i), HNUM[i - 1], "", str(i), speak=HNUM[i - 1]) for i in range(11, 21)])],
}

# ------------------------------------------------------------------ MALAYALAM
ML_SWAR = [("അ", "അമ്മ", "👩", "a", "mother"), ("ആ", "ആന", "🐘", "aa", "elephant"), ("ഇ", "ഇല", "🍃", "i", "leaf"),
           ("ഈ", "ഈച്ച", "🪰", "ee", "fly"), ("ഉ", "ഉറുമ്പ്", "🐜", "u", "ant"), ("ഊ", "ഊഞ്ഞാൽ", "🛝", "oo", "swing"),
           ("ഋ", "ഋഷി", "🧘", "ru", "sage"), ("എ", "എലി", "🐭", "e", "rat"), ("ഏ", "ഏണി", "🪜", "ē", "ladder"),
           ("ഐ", "ഐസ്ക്രീം", "🍦", "ai", "ice cream"), ("ഒ", "ഒട്ടകം", "🐫", "o", "camel"), ("ഓ", "ഓല", "🌴", "ō", "palm leaf"),
           ("ഔ", "ഔഷധം", "💊", "au", "medicine"), ("അം", "അമ്പ്", "🏹", "am", "arrow")]
ML_VYAN = [("ക", "കപ്പൽ", "🚢", "ship"), ("ഗ", "ഗദ", "🔨", "mace"), ("ച", "ചക്ക", "🍈", "jackfruit"),
           ("ജ", "ജനൽ", "🪟", "window"), ("ഞ", "ഞണ്ട്", "🦀", "crab"), ("ട", "ടയർ", "🛞", "tyre"),
           ("ത", "തത്ത", "🦜", "parrot"), ("ദ", "ദീപം", "🪔", "lamp"), ("ന", "നക്ഷത്രം", "⭐", "star"),
           ("പ", "പട്ടം", "🪁", "kite"), ("ഫ", "ഫലം", "🍎", "fruit"), ("ബ", "ബസ്", "🚌", "bus"),
           ("ഭ", "ഭരണി", "🏺", "jar"), ("മ", "മയിൽ", "🦚", "peacock"), ("യ", "യന്ത്രം", "⚙️", "machine"),
           ("ര", "രഥം", "🛺", "chariot"), ("ല", "ലഡ്ഡു", "🟠", "laddu"), ("വ", "വള", "⭕", "bangle"),
           ("ശ", "ശംഖ്", "🐚", "conch"), ("സ", "സൂര്യൻ", "☀️", "sun"), ("ഹ", "ഹംസം", "🦢", "swan")]
ML_NUM = ["ഒന്ന്", "രണ്ട്", "മൂന്ന്", "നാല്", "അഞ്ച്", "ആറ്", "ഏഴ്", "എട്ട്", "ഒമ്പത്", "പത്ത്"]
ML_COL = [("ചുവപ്പ്", "red", "🔴"), ("പച്ച", "green", "🟢"), ("മഞ്ഞ", "yellow", "🟡"), ("നീല", "blue", "🔵"),
          ("വെള്ള", "white", "⚪"), ("കറുപ്പ്", "black", "⚫")]
ML_ANI = [("പൂച്ച", "cat", "🐱"), ("പട്ടി", "dog", "🐶"), ("പശു", "cow", "🐄"), ("ആന", "elephant", "🐘"),
          ("കോഴി", "hen", "🐔"), ("മീൻ", "fish", "🐟"), ("കാക്ക", "crow", "🐦‍⬛"), ("കുരങ്ങ്", "monkey", "🐒")]
ML_FRUIT = [("മാങ്ങ", "mango", "🥭"), ("ചക്ക", "jackfruit", "🍈"), ("വാഴപ്പഴം", "banana", "🍌"), ("തേങ്ങ", "coconut", "🥥"),
            ("മുന്തിരി", "grapes", "🍇"), ("ആപ്പിൾ", "apple", "🍎")]
ML_FAM = [("അമ്മ", "mother", "👩"), ("അച്ഛൻ", "father", "👨"), ("ചേട്ടൻ", "elder brother", "👦"),
          ("ചേച്ചി", "elder sister", "👧"), ("അമ്മൂമ്മ", "grandmother", "👵"), ("അപ്പൂപ്പൻ", "grandfather", "👴")]

def ml_word(w, en, e): return card(w, en, e, speak=w)
malayalam = {
    "Pre-KG": [lesson("ml-swar-1", "സ്വരങ്ങൾ (ആദ്യ ആറ്)", "🌴", [card(c, w, e, f"{tr} · {en}", speak=f"{c}, {w}") for c, w, e, tr, en in ML_SWAR[:6]],
                      "Say the letter, then the word. Point to the picture."),
               lesson("ml-colours", "നിറങ്ങൾ – Colours", "🎨", [ml_word(*x) for x in ML_COL])],
    "LKG": [lesson("ml-swar", "സ്വരാക്ഷരങ്ങൾ – Vowels", "🌴", [card(c, w, e, f"{tr} · {en}", speak=f"{c}, {w}") for c, w, e, tr, en in ML_SWAR]),
            lesson("ml-num", "അക്കങ്ങൾ 1–10", "🔢", [card(str(i), ML_NUM[i - 1], "", speak=ML_NUM[i - 1]) for i in range(1, 11)]),
            lesson("ml-animals", "മൃഗങ്ങൾ – Animals", "🐘", [ml_word(*x) for x in ML_ANI])],
    "UKG": [lesson("ml-vyanjan", "വ്യഞ്ജനാക്ഷരങ്ങൾ – Consonants", "📜", [card(c, w, e, en, speak=f"{c}, {w}") for c, w, e, en in ML_VYAN]),
            lesson("ml-fruits", "പഴങ്ങൾ – Fruits", "🥭", [ml_word(*x) for x in ML_FRUIT]),
            lesson("ml-family", "കുടുംബം – Family", "👨‍👩‍👧", [ml_word(*x) for x in ML_FAM])],
}

# ------------------------------------------------------------------ MATHS
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
COUNT_EMOJI = ["🍎", "🎈", "⭐", "🦆", "🌸", "🪁", "🍌", "🐟", "🚗", "🪔"]
SHAPES = [("Circle", "⚪", "round, no corners"), ("Square", "🟥", "4 equal sides"), ("Triangle", "🔺", "3 sides, 3 corners"),
          ("Rectangle", "▬", "2 long, 2 short sides"), ("Oval", "🥚", "like an egg"), ("Star", "⭐", "5 points"),
          ("Heart", "❤️", "for love"), ("Diamond", "🔷", "like a kite")]
ADD = [(1, 1), (2, 1), (2, 2), (3, 2), (4, 1), (3, 3), (5, 2), (4, 4), (6, 3), (5, 5)]
SUB = [(2, 1), (3, 1), (4, 2), (5, 3), (6, 2), (7, 4), (8, 5), (9, 3), (10, 4), (10, 7)]
CLOCK = ["🕐", "🕑", "🕒", "🕓", "🕔", "🕕", "🕖", "🕗", "🕘", "🕙", "🕚", "🕛"]
MONEY = [1, 2, 5, 10, 20, 50, 100]

maths = {
    "Pre-KG": [lesson("ma-count-10", "Count 1–10", "🔢", [card(str(i), ONES[i], COUNT_EMOJI[i - 1] * i, speak=f"{i}. {ONES[i]}") for i in range(1, 11)],
                      "Touch and count real objects: one touch, one number."),
               lesson("ma-shapes", "Shapes", "🔺", [card(n, d, e, speak=f"{n}. {d}") for n, e, d in SHAPES[:5]]),
               lesson("ma-size", "Big and Small", "🐘", [card("Big", "Elephant", "🐘"), card("Small", "Ant", "🐜"),
                                                        card("Tall", "Giraffe", "🦒"), card("Short", "Rabbit", "🐰")])],
    "LKG": [lesson("ma-count-20", "Numbers 1–20", "🔢", [card(str(i), ONES[i], speak=f"{i}") for i in range(1, 21)]),
            lesson("ma-before-after", "Before and After", "↔️", [card(f"{n-1} · {n} · {n+1}", f"before {n} is {n-1}, after is {n+1}", speak=f"{n-1}, {n}, {n+1}")
                                                                 for n in [2, 5, 8, 11, 14, 17, 19, 25]]),
            lesson("ma-shapes-all", "All Shapes", "🔷", [card(n, d, e, speak=f"{n}. {d}") for n, e, d in SHAPES]),
            lesson("ma-compare", "More or Less", "⚖️", [card("🍎🍎🍎 > 🍎", "3 is more than 1", speak="3 is more than 1"),
                                                         card("⭐⭐ < ⭐⭐⭐⭐", "2 is less than 4", speak="2 is less than 4"),
                                                         card("🎈🎈 = 🎈🎈", "2 is equal to 2", speak="2 is equal to 2")])],
    "UKG": [lesson("ma-names", "Number Names 1–20", "✏️", [card(str(i), ONES[i], speak=f"{i}. {ONES[i]}") for i in range(1, 21)]),
            lesson("ma-add", "Addition", "➕", [card(f"{a} + {b} = {a+b}", "", "🍎" * a + " ➕ " + "🍎" * b,
                                                     speak=f"{a} plus {b} is {a+b}") for a, b in ADD],
                   "Use fingers or counters before writing the sum."),
            lesson("ma-sub", "Subtraction", "➖", [card(f"{a} − {b} = {a-b}", "", "🎈" * a, speak=f"{a} minus {b} is {a-b}") for a, b in SUB]),
            lesson("ma-time", "Time – O'clock", "🕐", [card(f"{h} o'clock", "", CLOCK[h - 1], speak=f"{h} o'clock") for h in range(1, 13)]),
            lesson("ma-money", "Indian Money", "💰", [card(f"₹{m}", f"{m} rupee{'s' if m > 1 else ''}", "🪙" if m <= 20 else "💵",
                                                           speak=f"{m} rupees") for m in MONEY])],
}

# ------------------------------------------------------------------ EVS
COLOURS = [("Red", "🔴", "apple, tomato"), ("Blue", "🔵", "sky, sea"), ("Yellow", "🟡", "banana, sun"), ("Green", "🟢", "leaves, parrot"),
           ("Orange", "🟠", "orange, carrot"), ("Pink", "🩷", "lotus, rose"), ("Purple", "🟣", "brinjal, grapes"), ("Brown", "🟤", "tree, soil")]
BODY = [("Eyes", "👀", "to see"), ("Ears", "👂", "to hear"), ("Nose", "👃", "to smell"), ("Mouth", "👄", "to eat and talk"),
        ("Hands", "🙌", "to hold"), ("Legs", "🦵", "to walk"), ("Teeth", "🦷", "to chew"), ("Hair", "💇", "on our head")]
FAMILY = [("Mother", "👩", "Maa / Amma"), ("Father", "👨", "Papa / Achan"), ("Grandmother", "👵", "Dadi / Nani / Ammumma"),
          ("Grandfather", "👴", "Dada / Nana / Appooppan"), ("Brother", "👦", "Bhaiya / Chettan"), ("Sister", "👧", "Didi / Chechi"), ("Baby", "👶", "")]
ANIMALS = [("Cow", "🐄", "moo"), ("Dog", "🐶", "bow-wow"), ("Cat", "🐱", "meow"), ("Hen", "🐔", "cluck"), ("Duck", "🦆", "quack"),
           ("Lion", "🦁", "roar"), ("Elephant", "🐘", "trumpet"), ("Snake", "🐍", "hiss"), ("Frog", "🐸", "croak"), ("Crow", "🐦‍⬛", "caw caw")]
FRUITS = [("Mango", "🥭"), ("Banana", "🍌"), ("Apple", "🍎"), ("Grapes", "🍇"), ("Watermelon", "🍉"), ("Coconut", "🥥"), ("Orange", "🍊"), ("Guava", "🍐")]
VEG = [("Potato", "🥔"), ("Carrot", "🥕"), ("Tomato", "🍅"), ("Onion", "🧅"), ("Brinjal", "🍆"), ("Peas", "🫛"), ("Corn", "🌽"), ("Spinach", "🥬")]
TRANSPORT = [("Bus", "🚌", "land"), ("Car", "🚗", "land"), ("Auto-rickshaw", "🛺", "land"), ("Train", "🚆", "land"), ("Bicycle", "🚲", "land"),
             ("Boat", "⛵", "water"), ("Ship", "🚢", "water"), ("Aeroplane", "✈️", "air"), ("Helicopter", "🚁", "air")]
HELPERS = [("Doctor", "🧑‍⚕️", "treats us when we are sick"), ("Teacher", "🧑‍🏫", "helps us learn"), ("Farmer", "🧑‍🌾", "grows our food"),
           ("Police", "👮", "keeps us safe"), ("Postman", "📮", "brings letters"), ("Firefighter", "🧑‍🚒", "puts out fires"),
           ("Cook", "🧑‍🍳", "makes tasty food"), ("Pilot", "🧑‍✈️", "flies aeroplanes")]
FEST = [("Diwali", "🪔", "festival of lights"), ("Holi", "🎨", "festival of colours"), ("Onam", "🌼", "harvest festival of Kerala"),
        ("Eid", "🌙", "sharing and prayers"), ("Christmas", "🎄", "birthday of Jesus"), ("Pongal", "🍚", "harvest festival of Tamil Nadu"),
        ("Independence Day", "🇮🇳", "15th August"), ("Republic Day", "🇮🇳", "26th January")]
HOMES = [("Bird", "🐦", "nest"), ("Dog", "🐶", "kennel"), ("Lion", "🦁", "den"), ("Cow", "🐄", "shed"), ("Bee", "🐝", "hive"),
         ("Fish", "🐟", "water"), ("Rabbit", "🐰", "burrow"), ("Spider", "🕷️", "web")]
HABITS = [("Brush twice a day", "🪥"), ("Wash hands with soap", "🧼"), ("Hold hands to cross the road", "🚸"),
          ("Say please and thank you", "🙏"), ("Don't go with strangers", "🚫"), ("Throw waste in the dustbin", "🗑️"),
          ("Drink clean water", "💧"), ("Sleep early", "😴")]
SEASONS = [("Summer", "☀️", "hot days, eat mangoes"), ("Monsoon", "🌧️", "rainy days, carry an umbrella"),
           ("Winter", "❄️", "cold days, wear a sweater"), ("Spring", "🌸", "flowers bloom")]

evs = {
    "Pre-KG": [lesson("evs-colours", "Colours", "🎨", [card(n, ex, e, speak=f"{n}. {ex}") for n, e, ex in COLOURS]),
               lesson("evs-body", "My Body", "🧒", [card(n, u, e, speak=f"{n}, {u}") for n, e, u in BODY]),
               lesson("evs-family", "My Family", "👨‍👩‍👧", [card(n, h, e, speak=n) for n, e, h in FAMILY])],
    "LKG": [lesson("evs-animals", "Animals and Sounds", "🐄", [card(n, f"says {s}", e, speak=f"The {n.lower()} says {s}") for n, e, s in ANIMALS]),
            lesson("evs-fruits", "Fruits", "🍎", [card(n, "", e, speak=n) for n, e in FRUITS]),
            lesson("evs-veg", "Vegetables", "🥕", [card(n, "", e, speak=n) for n, e in VEG]),
            lesson("evs-transport", "Transport", "🚌", [card(n, f"goes on {m}", e, speak=f"{n}. It goes on {m}") for n, e, m in TRANSPORT])],
    "UKG": [lesson("evs-helpers", "Community Helpers", "🧑‍⚕️", [card(n, d, e, speak=f"{n}. {d}") for n, e, d in HELPERS]),
            lesson("evs-festivals", "Festivals of India", "🪔", [card(n, d, e, speak=f"{n}, {d}") for n, e, d in FEST]),
            lesson("evs-homes", "Animal Homes", "🏡", [card(n, f"lives in a {h}", e, speak=f"A {n.lower()} lives in a {h}") for n, e, h in HOMES]),
            lesson("evs-habits", "Good Habits and Safety", "🧼", [card(n, "", e, speak=n) for n, e in HABITS]),
            lesson("evs-seasons", "Seasons", "🌦️", [card(n, d, e, speak=f"{n}. {d}") for n, e, d in SEASONS])],
}

# the rest of the CBSE + Kerala syllabus lives in lessons_extra.py
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from lessons_extra import extend
from lessons_primary import extend_primary
activity = extend(card, lesson, english, hindi, malayalam, maths, evs)
extend_primary(card, lesson, english, hindi, malayalam, maths, evs, activity)  # CBSE Class 1, 2, 3

data = {"subjects": SUBJECTS, "lessons": {}}
for level in ["Pre-KG", "LKG", "UKG", "Class 1", "Class 2", "Class 3"]:
    data["lessons"][level] = {"english": english[level], "hindi": hindi[level], "malayalam": malayalam[level],
                              "maths": maths[level], "evs": evs[level], "activity": activity[level]}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
total = sum(len(l["items"]) for lv in data["lessons"].values() for subj in lv.values() for l in subj)
print(f"wrote {OUT}: {sum(len(s) for lv in data['lessons'].values() for s in lv.values())} lessons, {total} cards")
