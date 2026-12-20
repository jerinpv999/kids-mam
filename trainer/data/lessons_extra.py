"""Extra lessons that complete the Pre-KG / LKG / UKG syllabus (standard CBSE-school + Kerala preschool topics).
Imported by gen_lessons.py, which passes in its card() and lesson() helpers."""


def extend(card, lesson, english, hindi, malayalam, maths, evs):
    # ================================================================== ENGLISH
    strokes = [("|", "Standing line", "🧍"), ("—", "Sleeping line", "🛌"), ("/", "Slanting line (right)", "↗️"),
               ("\\", "Slanting line (left)", "↖️"), ("(", "Left curve", "🌙"), (")", "Right curve", "🌜"),
               ("∪", "Cup curve", "🥣"), ("∩", "Hill curve", "⛰️"), ("○", "Circle", "⚪"), ("∿", "Wave line", "🌊"),
               ("⋀⋁", "Zig-zag line", "⚡"), ("+", "Cross line", "➕")]
    english["Pre-KG"] += [
        lesson("en-strokes", "Pre-writing Strokes", "✏️", [card(s, n, e, speak=n) for s, n, e in strokes],
               "Trace each line in the air, in sand, then with a crayon. Top to bottom, left to right."),
        lesson("en-match", "Big and Small Letters", "🔠",
               [card(f"{L} – {L.lower()}", f"big {L}, small {L.lower()}", speak=f"big {L}, small {L.lower()}") for L in "ABCDEFGHIJKLM"],
               "Match capital and small letter cards; start with letters that look alike (C c, O o, S s)."),
        lesson("en-words-me", "Words Around Me", "🏠", [card(w, "", e, speak=w) for w, e in
               [("bag", "🎒"), ("book", "📘"), ("cup", "☕"), ("bed", "🛏️"), ("door", "🚪"), ("ball", "⚽"), ("shoe", "👟"), ("clock", "🕰️")]]),
    ]
    families = {"-at": ["cat", "bat", "hat", "mat", "rat"], "-an": ["can", "fan", "man", "pan", "van"],
                "-en": ["hen", "pen", "ten", "men"], "-ig": ["pig", "wig", "dig", "big"],
                "-op": ["top", "mop", "hop", "pop"], "-ug": ["bug", "mug", "rug", "hug"]}
    english["LKG"] += [
        lesson("en-vowels", "Vowels a e i o u", "🅰️", [card(v, f"{v} as in {w}", e, speak=f"{v}, as in {w}") for v, w, e in
               [("a", "apple", "🍎"), ("e", "egg", "🥚"), ("i", "ink", "🖋️"), ("o", "ox", "🐂"), ("u", "umbrella", "☂️")]],
               "The other 21 letters are consonants. Colour vowels blue and consonants red, as in the Montessori moveable alphabet."),
        lesson("en-families", "Word Families", "👪", [card(" ".join(ws), fam, speak=f"{fam} family: {', '.join(ws)}") for fam, ws in families.items()],
               "Change only the first sound to make a new word."),
        lesson("en-missing", "Missing Letter", "❓", [card(q, f"answer: {a}", e, speak=f"{a}. {w}") for q, a, w, e in
               [("c _ t", "a", "cat", "🐱"), ("p _ n", "e", "pen", "🖊️"), ("p _ g", "i", "pig", "🐷"), ("d _ g", "o", "dog", "🐶"),
                ("s _ n", "u", "sun", "☀️"), ("_ at", "h", "hat", "👒"), ("be _", "d", "bed", "🛏️"), ("_ ox", "b", "box", "📦")]]),
        lesson("en-abc-caps", "Capital Letters N–Z", "🔠",
               [card(f"{L} – {L.lower()}", f"big {L}, small {L.lower()}", speak=f"big {L}, small {L.lower()}") for L in "NOPQRSTUVWXYZ"]),
    ]
    english["UKG"] += [
        lesson("en-a-an", "Using a and an", "🔤", [card(f"{art} {w}", "", e, speak=f"{art} {w}") for art, w, e in
               [("a", "cat", "🐱"), ("an", "apple", "🍎"), ("a", "ball", "⚽"), ("an", "egg", "🥚"), ("a", "dog", "🐶"),
                ("an", "owl", "🦉"), ("a", "kite", "🪁"), ("an", "umbrella", "☂️"), ("an", "ice cream", "🍦"), ("a", "mango", "🥭")]],
               "Use 'an' before words that start with a vowel sound: a, e, i, o, u."),
        lesson("en-this-that", "This, That, These, Those", "👉", [card(s, h, e, speak=s) for s, h, e in
               [("This is a pen.", "near, one", "🖊️"), ("That is a tree.", "far, one", "🌳"),
                ("These are balls.", "near, many", "⚽⚽"), ("Those are birds.", "far, many", "🐦🐦")]]),
        lesson("en-prepositions", "In, On, Under", "📦", [card(w, s, e, speak=s) for w, s, e in
               [("in", "The cat is in the box.", "🐱📦"), ("on", "The book is on the table.", "📘"), ("under", "The ball is under the chair.", "⚽🪑"),
                ("behind", "The dog is behind the tree.", "🐶🌳"), ("near", "The bus is near the school.", "🚌🏫"), ("between", "The ball is between two boxes.", "📦⚽📦")]]),
        lesson("en-plurals", "One and Many", "🔢", [card(f"{a} → {b}", "", e, speak=f"one {a}, many {b}") for a, b, e in
               [("cat", "cats", "🐱"), ("pen", "pens", "🖊️"), ("ball", "balls", "⚽"), ("box", "boxes", "📦"), ("bus", "buses", "🚌"),
                ("child", "children", "🧒"), ("mouse", "mice", "🐭"), ("leaf", "leaves", "🍃")]]),
        lesson("en-action", "Action Words", "🏃", [card(w, s, e, speak=s) for w, s, e in
               [("run", "I can run.", "🏃"), ("jump", "I can jump.", "🤸"), ("eat", "I eat rice.", "🍚"), ("sleep", "Baby is sleeping.", "😴"),
                ("read", "I read a book.", "📖"), ("swim", "Fish can swim.", "🐟"), ("fly", "Birds fly.", "🐦"), ("sing", "We sing a song.", "🎵")]]),
        lesson("en-describe", "Describing Words", "🌈", [card(w, s, e, speak=s) for w, s, e in
               [("big", "a big elephant", "🐘"), ("small", "a small ant", "🐜"), ("tall", "a tall tree", "🌴"), ("red", "a red apple", "🍎"),
                ("sweet", "a sweet mango", "🥭"), ("hot", "hot tea", "☕"), ("soft", "a soft pillow", "🛏️"), ("happy", "a happy girl", "😊")]]),
        lesson("en-sight-2", "More Sight Words", "👀", [card(w, speak=w) for w in
               ["am", "are", "at", "be", "but", "came", "did", "do", "for", "get", "good", "have", "he", "she", "like", "no",
                "on", "out", "said", "so", "that", "they", "this", "was", "went", "what", "who", "will", "with", "yes"]]),
        lesson("en-passages", "Read and Answer", "📖", [card(p, q, e, speak=p) for p, q, e in [
            ("Tom has a red ball. He plays with his dog.", "What colour is the ball?", "⚽🐶"),
            ("Meena has a hen. The hen gives eggs.", "What does the hen give?", "🐔🥚"),
            ("The sun is hot. I sit under a tree.", "Where do I sit?", "☀️🌳"),
            ("Ravi goes to school by bus. The bus is yellow.", "How does Ravi go to school?", "🚌🏫"),
            ("It is raining. I have a blue umbrella.", "What colour is the umbrella?", "🌧️☂️"),
            ("Amma made appam. We ate it with stew.", "What did Amma make?", "🥞")]]),
    ]

    # ================================================================== MATHS
    ONES = "zero one two three four five six seven eight nine".split()
    TEENS = "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
    TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]

    def name(n):
        if n == 100:
            return "one hundred"
        if n < 10:
            return ONES[n]
        if n < 20:
            return TEENS[n - 10]
        return TENS[n // 10] + ("" if n % 10 == 0 else "-" + ONES[n % 10])

    maths["Pre-KG"] += [
        lesson("ma-sort", "Sort and Match", "🧺", [card(a, b, e, speak=f"{a}. {b}") for a, b, e in
               [("Same colour", "🍎 and 🍓 are both red", "🍎🍓"), ("Same shape", "⚪ and 🍪 are both round", "⚪🍪"),
                ("Same animal", "match mother and baby", "🐄🐮"), ("Odd one out", "which is not a fruit?", "🍎🍌🚗")]],
               "Give real objects (buttons, leaves, blocks) and let children sort by colour, shape and size."),
        lesson("ma-patterns-1", "Patterns", "🔁", [card(p, "what comes next?", speak="what comes next?") for p in
               ["🔴🔵🔴🔵 ?", "🍎🍌🍎🍌 ?", "⭐⭐🌙⭐⭐ ?", "🟥🟨🟥🟨 ?", "🐱🐶🐱🐶 ?"]]),
        lesson("ma-position", "Top, Bottom, In, Out", "↕️", [card(w, s, e, speak=s) for w, s, e in
               [("top", "The bird is at the top.", "🐦"), ("bottom", "The fish is at the bottom.", "🐟"), ("in", "The toy is in the box.", "📦"),
                ("out", "The cat is out of the box.", "🐱"), ("up", "The kite goes up.", "🪁"), ("down", "The ball comes down.", "⚽")]]),
    ]
    maths["LKG"] += [
        lesson("ma-21-50", "Numbers 21–50", "🔢", [card(str(i), name(i), speak=str(i)) for i in range(21, 51)]),
        lesson("ma-names-10", "Number Names 1–10", "✏️", [card(str(i), name(i), speak=f"{i}. {name(i)}") for i in range(1, 11)]),
        lesson("ma-between", "Number in Between", "↔️", [card(f"{a} _ {a + 2}", f"answer: {a + 1}", speak=f"{a}, {a + 1}, {a + 2}") for a in [3, 7, 12, 16, 24, 29, 35, 48]]),
        lesson("ma-measure-1", "Long and Short, Heavy and Light", "📏", [card(w, s, e, speak=s) for w, s, e in
               [("long", "A train is long.", "🚆"), ("short", "A pencil is short.", "✏️"), ("heavy", "An elephant is heavy.", "🐘"),
                ("light", "A feather is light.", "🪶"), ("thick", "A tree trunk is thick.", "🌳"), ("thin", "A thread is thin.", "🧵")]]),
        lesson("ma-patterns-2", "Shape and Number Patterns", "🔁", [card(p, f"next: {n}", speak=f"next is {n}") for p, n in
               [("🔺⚪🔺⚪ ?", "triangle"), ("1, 2, 1, 2, ?", "1"), ("🔴🔴🔵🔴🔴 ?", "blue"), ("1, 2, 3, 1, 2, ?", "3")]]),
    ]
    maths["UKG"] += [
        lesson("ma-21-50-names", "Number Names 21–50", "✏️", [card(str(i), name(i), speak=f"{i}. {name(i)}") for i in range(21, 51)]),
        lesson("ma-51-100", "Numbers 51–100", "💯", [card(str(i), name(i), speak=str(i)) for i in range(51, 101)]),
        lesson("ma-tens", "Count in Tens", "🔟", [card(str(i), name(i), "🟦" * (i // 10), speak=f"{i}. {name(i)}") for i in range(10, 101, 10)]),
        lesson("ma-place", "Tens and Ones", "🧮", [card(f"{n} = {n // 10} tens {n % 10} ones", "", "🟦" * (n // 10) + " " + "▫️" * (n % 10),
                                                       speak=f"{n} is {n // 10} tens and {n % 10} ones") for n in [12, 15, 23, 34, 41, 56, 67, 78]],
               "Use Montessori golden beads or bundles of 10 ice-cream sticks."),
        lesson("ma-skip", "Skip Counting", "🦘", [card(s, h, speak=s) for s, h in
               [("2, 4, 6, 8, 10", "count in twos"), ("5, 10, 15, 20, 25", "count in fives"), ("10, 20, 30, 40, 50", "count in tens"),
                ("12, 14, 16, 18, 20", "twos after ten")]]),
        lesson("ma-ordinal", "First, Second, Third", "🥇", [card(f"{i}{suf}", w, e, speak=w) for i, suf, w, e in
               [(1, "st", "first", "🥇"), (2, "nd", "second", "🥈"), (3, "rd", "third", "🥉"), (4, "th", "fourth", ""), (5, "th", "fifth", ""),
                (6, "th", "sixth", ""), (7, "th", "seventh", ""), (8, "th", "eighth", ""), (9, "th", "ninth", ""), (10, "th", "tenth", "")]]),
        lesson("ma-compare-sym", "Greater, Less, Equal", "⚖️", [card(f"{a} {s} {b}", w, speak=f"{a} is {w} {b}") for a, s, b, w in
               [(8, ">", 5, "greater than"), (3, "<", 9, "less than"), (6, "=", 6, "equal to"), (45, ">", 39, "greater than"), (27, "<", 72, "less than")]],
               "The open mouth of > and < eats the bigger number."),
        lesson("ma-after-before-100", "Before and After up to 100", "↔️", [card(f"{n - 1} · {n} · {n + 1}", f"before {n} is {n - 1}, after is {n + 1}",
                                                                              speak=f"{n - 1}, {n}, {n + 1}") for n in [30, 49, 60, 71, 85, 99]]),
        lesson("ma-half-past", "Half Past", "🕧", [card(f"half past {h}", f"{h}:30", e, speak=f"half past {h}") for h, e in
               [(1, "🕜"), (2, "🕝"), (3, "🕞"), (4, "🕟"), (5, "🕠"), (6, "🕡"), (7, "🕢"), (8, "🕣")]],
               "At half past, the long hand points to 6."),
        lesson("ma-days", "Days of the Week", "📅", [card(d, f"day {i + 1}", speak=d) for i, d in
               enumerate(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])]),
        lesson("ma-months", "Months of the Year", "🗓️", [card(m, f"month {i + 1}", speak=m) for i, m in
               enumerate(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"])]),
        lesson("ma-capacity", "Full, Empty, More, Less", "🥛", [card(w, s, e, speak=s) for w, s, e in
               [("full", "The glass is full.", "🥛"), ("empty", "The jar is empty.", "🫙"), ("half", "The bottle is half full.", "🍼"),
                ("more", "A bucket holds more water than a cup.", "🪣"), ("less", "A spoon holds less water than a glass.", "🥄")]]),
        lesson("ma-number-patterns", "Number Patterns", "🔢", [card(p, f"next: {n}", speak=f"{p.replace(', ?', '')}, next is {n}") for p, n in
               [("2, 4, 6, ?", 8), ("5, 10, 15, ?", 20), ("10, 20, 30, ?", 40), ("1, 3, 5, ?", 7), ("20, 19, 18, ?", 17)]]),
    ]

    # ================================================================== HINDI
    VYAN_MORE = [("ङ", "(अंग में)", ""), ("ञ", "(पंजा में)", ""), ("ठ", "ठेला", "🛒"), ("ढ", "ढोल", "🥁"), ("ण", "बाण", "🏹"),
                 ("थ", "थाली", "🍽️"), ("श", "शेर", "🦁"), ("ष", "षट्कोण", "⬡"), ("क्ष", "क्षत्रिय", "🛡️"),
                 ("त्र", "त्रिशूल", "🔱"), ("ज्ञ", "ज्ञानी", "🧘"), ("ड़", "पेड़", "🌳"), ("ढ़", "पढ़ना", "📖")]
    hindi["UKG"] += [
        lesson("hi-vyanjan-2", "बाकी व्यंजन", "📜", [card(c, w if w.startswith("(") else f"{c} से {w}", e, speak=f"{c}, {w.strip('()')}") for c, w, e in VYAN_MORE],
               "ङ, ञ, ण, ड़, ढ़ शब्द के बीच या अंत में आते हैं।"),
        lesson("hi-barahkhadi", "बारहखड़ी", "🔡", [card(" ".join(c + m for m in ["", "ा", "ि", "ी", "ु", "ू", "े", "ै", "ो", "ौ", "ं", "ः"]), f"{c} की बारहखड़ी",
                                                       speak=" ".join(c + m for m in ["", "ा", "ि", "ी", "ु", "ू", "े", "ै", "ो", "ौ"])) for c in "कखगचजतदनपमरस"],
               "रोज़ एक पंक्ति गाकर पढ़ें।"),
        lesson("hi-three", "तीन अक्षर वाले शब्द", "📖", [card(w, "-".join(w), e, speak=w) for w, e in
               [("कमल", "🪷"), ("बतख", "🦆"), ("मटर", "🫛"), ("नमक", "🧂"), ("महल", "🏰"), ("कलम", "🖊️"), ("शहर", "🏙️"), ("गगन", "🌌")]]),
        lesson("hi-sentences", "छोटे वाक्य", "✏️", [card(s, en, e, speak=s) for s, en, e in
               [("यह मेरा घर है।", "This is my house.", "🏠"), ("मैं स्कूल जाता हूँ।", "I go to school.", "🏫"),
                ("बिल्ली दूध पीती है।", "The cat drinks milk.", "🐱"), ("आसमान नीला है।", "The sky is blue.", "🌤️"),
                ("मुझे आम पसंद है।", "I like mangoes.", "🥭")]]),
        lesson("hi-colours", "रंग", "🎨", [card(w, en, e, speak=w) for w, en, e in
               [("लाल", "red", "🔴"), ("नीला", "blue", "🔵"), ("पीला", "yellow", "🟡"), ("हरा", "green", "🟢"), ("सफ़ेद", "white", "⚪"), ("काला", "black", "⚫")]]),
    ]
    hindi["LKG"] += [
        lesson("hi-body", "शरीर के अंग", "🧒", [card(w, en, e, speak=w) for w, en, e in
               [("आँख", "eye", "👁️"), ("कान", "ear", "👂"), ("नाक", "nose", "👃"), ("मुँह", "mouth", "👄"), ("हाथ", "hand", "✋"), ("पैर", "leg", "🦵")]]),
        lesson("hi-fruits", "फल", "🍎", [card(w, en, e, speak=w) for w, en, e in
               [("आम", "mango", "🥭"), ("केला", "banana", "🍌"), ("सेब", "apple", "🍎"), ("अंगूर", "grapes", "🍇"), ("संतरा", "orange", "🍊"), ("तरबूज़", "watermelon", "🍉")]]),
    ]

    # ================================================================== MALAYALAM
    SIGNS = [("ാ", "കാ", "കാക്ക", "crow", "🐦‍⬛"), ("ി", "കി", "കിളി", "bird", "🐦"), ("ീ", "കീ", "കീരി", "mongoose", "🦡"),
             ("ു", "കു", "കുട", "umbrella", "☂️"), ("ൂ", "കൂ", "കൂട്", "nest", "🪺"), ("ൃ", "കൃ", "കൃഷി", "farming", "🌾"),
             ("െ", "പെ", "പെട്ടി", "box", "📦"), ("േ", "തേ", "തേൻ", "honey", "🍯"), ("ൈ", "കൈ", "കൈ", "hand", "✋"),
             ("ൊ", "കൊ", "കൊക്ക്", "crane", "🦩"), ("ോ", "കോ", "കോഴി", "hen", "🐔"), ("ൗ", "പൗ", "പൗഡർ", "powder", "🧴"),
             ("ം", "മ", "മരം", "tree", "🌳")]
    CHILLU = [("ൺ", "കൂൺ", "mushroom", "🍄"), ("ൻ", "മാൻ", "deer", "🦌"), ("ർ", "കാർ", "car", "🚗"),
              ("ൽ", "കാൽ", "leg", "🦵"), ("ൾ", "വാൾ", "sword", "🗡️")]
    KOOTTU = [("ക്ക", "തക്കാളി", "tomato", "🍅"), ("ങ്ങ", "മാങ്ങ", "mango", "🥭"), ("ച്ച", "പൂച്ച", "cat", "🐱"),
              ("ഞ്ഞ", "മഞ്ഞ", "yellow", "🟡"), ("ട്ട", "പട്ടം", "kite", "🪁"), ("ണ്ട", "വണ്ട്", "beetle", "🪲"),
              ("ണ്ണ", "കണ്ണ്", "eye", "👁️"), ("ത്ത", "തത്ത", "parrot", "🦜"), ("ന്ത", "പന്ത്", "ball", "⚽"),
              ("മ്പ", "പാമ്പ്", "snake", "🐍"), ("പ്പ", "അപ്പം", "appam", "🥞"), ("ല്ല", "പല്ല്", "tooth", "🦷")]
    ML_NUM2 = ["പതിനൊന്ന്", "പന്ത്രണ്ട്", "പതിമൂന്ന്", "പതിനാല്", "പതിനഞ്ച്", "പതിനാറ്", "പതിനേഴ്", "പതിനെട്ട്", "പത്തൊമ്പത്", "ഇരുപത്"]
    malayalam["LKG"] += [
        lesson("ml-body", "ശരീരഭാഗങ്ങൾ – Body", "🧒", [card(w, en, e, speak=w) for w, en, e in
               [("കണ്ണ്", "eye", "👁️"), ("ചെവി", "ear", "👂"), ("മൂക്ക്", "nose", "👃"), ("വായ", "mouth", "👄"), ("കൈ", "hand", "✋"), ("കാൽ", "leg", "🦵")]]),
        lesson("ml-words", "ചെറിയ വാക്കുകൾ – Simple words", "📖", [card(w, en, e, speak=w) for w, en, e in
               [("മരം", "tree", "🌳"), ("മല", "hill", "⛰️"), ("വല", "net", "🥅"), ("കടൽ", "sea", "🌊"), ("പഴം", "fruit", "🍌"), ("തല", "head", "🙂"), ("വള", "bangle", "⭕")]]),
    ]
    malayalam["UKG"] += [
        lesson("ml-signs", "സ്വരചിഹ്നങ്ങൾ – Vowel signs", "✍️", [card(syl, w, e, f"{sign} · {en}", speak=f"{syl}, {w}") for sign, syl, w, en, e in SIGNS],
               "Show the vowel sign alone, then joined to a letter, then in a picture word."),
        lesson("ml-chillu", "ചില്ലക്ഷരങ്ങൾ – Chillu letters", "🔤", [card(c, w, e, en, speak=w) for c, w, en, e in CHILLU],
               "Chillu letters are consonants with no vowel sound, found at the end of words."),
        lesson("ml-koottu", "കൂട്ടക്ഷരങ്ങൾ – Joined letters", "🔗", [card(c, w, e, en, speak=w) for c, w, en, e in KOOTTU]),
        lesson("ml-num-20", "അക്കങ്ങൾ 11–20", "🔢", [card(str(i), ML_NUM2[i - 11], speak=ML_NUM2[i - 11]) for i in range(11, 21)]),
        lesson("ml-days", "ആഴ്ചയിലെ ദിവസങ്ങൾ – Days", "📅", [card(d, en, speak=d) for d, en in
               [("ഞായർ", "Sunday"), ("തിങ്കൾ", "Monday"), ("ചൊവ്വ", "Tuesday"), ("ബുധൻ", "Wednesday"), ("വ്യാഴം", "Thursday"), ("വെള്ളി", "Friday"), ("ശനി", "Saturday")]]),
        lesson("ml-sentences", "ചെറിയ വാക്യങ്ങൾ – Sentences", "✏️", [card(s, en, e, speak=s) for s, en, e in
               [("ഇത് ഒരു പൂച്ച ആണ്.", "This is a cat.", "🐱"), ("പക്ഷി പറക്കുന്നു.", "The bird flies.", "🐦"),
                ("മഴ പെയ്യുന്നു.", "It is raining.", "🌧️"), ("ഞാൻ സ്കൂളിൽ പോകുന്നു.", "I go to school.", "🏫"),
                ("അമ്മ ചോറ് തന്നു.", "Amma gave me rice.", "🍚")]]),
    ]

    # ================================================================== EVS (CBSE + Kerala themes)
    def L(id, title, icon, rows, tip=""):
        return lesson(id, title, icon, [card(a, b, e, speak=f"{a}. {b}" if b else a) for a, b, e in rows], tip)

    evs["Pre-KG"] += [
        L("evs-school", "My School", "🏫", [("Teacher", "helps us learn", "🧑‍🏫"), ("Classroom", "where we learn", "🏫"), ("Playground", "where we play", "🛝"),
                                         ("Friends", "we share and play", "🧒"), ("Bag", "carries books", "🎒"), ("Tiffin", "our lunch box", "🍱")]),
        L("evs-daynight", "Day and Night", "🌗", [("Sun", "shines in the day", "☀️"), ("Moon", "shines at night", "🌙"),
                                               ("Stars", "twinkle at night", "⭐"), ("Morning", "we wake up", "🌅"), ("Night", "we sleep", "🌃")]),
        L("evs-toys", "My Toys", "🧸", [("Ball", "", "⚽"), ("Doll", "", "🪆"), ("Teddy", "", "🧸"), ("Car", "", "🚗"), ("Kite", "", "🪁"), ("Top", "", "🪀")]),
    ]
    evs["LKG"] += [
        L("evs-plant-parts", "Parts of a Plant", "🌱", [("Root", "holds the plant in the soil", "🟫"), ("Stem", "holds the plant up", "🌿"),
                                                       ("Leaf", "makes food for the plant", "🍃"), ("Flower", "is colourful", "🌸"),
                                                       ("Fruit", "we can eat it", "🍎"), ("Seed", "grows into a new plant", "🌰")]),
        L("evs-house", "My House", "🏠", [("Kitchen", "we cook food", "🍳"), ("Bedroom", "we sleep", "🛏️"), ("Bathroom", "we bathe", "🛁"),
                                        ("Living room", "we sit together", "🛋️"), ("Verandah", "we sit outside", "🪴")]),
        L("evs-food", "Healthy Food", "🍎", [("Fruits", "make us strong", "🍎"), ("Vegetables", "keep us healthy", "🥦"), ("Milk", "for strong bones", "🥛"),
                                          ("Rice and dal", "give energy", "🍛"), ("Water", "drink lots", "💧"), ("Too many sweets", "are bad for teeth", "🍬")]),
        L("evs-clothes", "Clothes", "👕", [("Cotton clothes", "for hot days", "👕"), ("Sweater", "for cold days", "🧥"), ("Raincoat", "for rainy days", "🧥"),
                                         ("Uniform", "for school", "🎽"), ("Mundu and saree", "Kerala dress", "👘")]),
        L("evs-birds", "Birds", "🐦", [("Crow", "is black and clever", "🐦‍⬛"), ("Parrot", "is green and can talk", "🦜"), ("Peacock", "dances in the rain", "🦚"),
                                     ("Sparrow", "is small and brown", "🐦"), ("Owl", "comes out at night", "🦉"), ("Duck", "swims", "🦆")]),
        L("evs-insects", "Small Creatures", "🐛", [("Ant", "works hard", "🐜"), ("Butterfly", "has colourful wings", "🦋"), ("Bee", "makes honey", "🐝"),
                                                 ("Ladybird", "is red with spots", "🐞"), ("Snail", "carries its house", "🐌"), ("Earthworm", "lives in soil", "🪱")]),
        L("evs-soil-water", "Soil and Water", "💧", [("Soil", "plants grow in soil", "🟫"), ("Water", "we drink and wash", "💧"), ("Rain", "falls from clouds", "🌧️"),
                                                    ("Well", "gives water", "🪣"), ("River", "flowing water", "🏞️"), ("Save water", "close the tap", "🚰")],
          "Kerala preschool themes include soil, water, plants and animals; do a mud-play or water-pouring activity."),
        L("evs-kerala", "Kerala Around Me", "🌴", [("Coconut tree", "gives coconuts", "🌴"), ("Backwaters", "boats float here", "🛶"),
                                                 ("Elephant", "Kerala's state animal", "🐘"), ("Onam", "pookalam and sadya", "🌼"),
                                                 ("Jackfruit", "Kerala's state fruit", "🍈"), ("Kathakali", "a Kerala dance", "🎭")]),
    ]
    evs["UKG"] += [
        L("evs-weather", "Weather", "🌦️", [("Sunny", "wear a cap", "☀️"), ("Rainy", "take an umbrella", "🌧️"), ("Cloudy", "the sky is grey", "☁️"),
                                         ("Windy", "kites fly high", "🌬️"), ("Stormy", "stay indoors", "⛈️")]),
        L("evs-air", "Air Around Us", "🌬️", [("We breathe air", "", "😮‍💨"), ("Air moves kites", "", "🪁"), ("Air fills balloons", "", "🎈"),
                                            ("Air dries clothes", "", "👕"), ("Keep air clean", "plant trees", "🌳")]),
        L("evs-water-uses", "Uses of Water", "🚿", [("Drinking", "", "🥤"), ("Cooking", "", "🍲"), ("Bathing", "", "🛁"), ("Washing", "", "🧺"),
                                                   ("Watering plants", "", "🪴"), ("Animals drink", "", "🐄")]),
        L("evs-plants-give", "Plants Give Us", "🌳", [("Fruits", "", "🍎"), ("Vegetables", "", "🥕"), ("Wood", "for furniture", "🪵"),
                                                     ("Flowers", "", "🌺"), ("Shade", "on hot days", "🌳"), ("Fresh air", "", "🍃")]),
        L("evs-sky", "Sun, Moon and Earth", "🌍", [("Sun", "gives light and heat", "☀️"), ("Moon", "changes shape every night", "🌙"),
                                                  ("Earth", "our home planet", "🌍"), ("Stars", "are very far away", "✨"), ("Land and water", "the globe shows both", "🗺️")],
          "Montessori sandpaper globe: rough is land, smooth blue is water."),
        L("evs-national", "Our National Symbols", "🇮🇳", [("Flag", "Tiranga: saffron, white, green", "🇮🇳"), ("National bird", "peacock", "🦚"),
                                                       ("National animal", "tiger", "🐯"), ("National flower", "lotus", "🪷"), ("National fruit", "mango", "🥭"),
                                                       ("National tree", "banyan", "🌳"), ("National river", "Ganga", "🏞️"), ("National anthem", "Jana Gana Mana", "🎶")]),
        L("evs-kerala-symbols", "Kerala State Symbols", "🌴", [("State animal", "elephant", "🐘"), ("State bird", "great hornbill", "🐦"),
                                                             ("State flower", "kanikonna (golden shower)", "🌼"), ("State tree", "coconut tree", "🌴"),
                                                             ("State fish", "karimeen (pearl spot)", "🐟"), ("State fruit", "jackfruit", "🍈")]),
        L("evs-road", "Road Safety", "🚦", [("Red light", "stop", "🔴"), ("Yellow light", "get ready", "🟡"), ("Green light", "go, after looking", "🟢"),
                                          ("Zebra crossing", "cross here", "🦓"), ("Hold hands", "with a grown-up", "🤝"), ("Footpath", "walk here", "🚶")]),
        L("evs-communication", "Talking to Far Away People", "📱", [("Phone", "", "📱"), ("Letter", "", "✉️"), ("Television", "", "📺"),
                                                                     ("Radio", "", "📻"), ("Computer", "", "💻"), ("Newspaper", "", "📰")]),
        L("evs-safe-body", "My Body is Mine", "🛡️", [("Safe touch", "a hug from Amma feels good", "🤗"), ("Unsafe touch", "say NO, go away", "✋"),
                                                    ("Private parts", "covered by swimwear; no one should touch them", "🩱"),
                                                    ("Tell a grown-up", "always tell Amma, Papa or teacher", "🗣️"), ("Not your fault", "you are never to blame", "💛")],
          "Teach calmly and simply, as body safety; involve parents."),
        L("evs-occupations-kerala", "Work People Do in Kerala", "🛶", [("Fisherman", "catches fish in the sea", "🎣"), ("Farmer", "grows rice and coconuts", "🧑‍🌾"),
                                                                      ("Toddy tapper", "climbs coconut trees", "🌴"), ("Boatman", "rows boats on backwaters", "🛶"),
                                                                      ("Spice farmer", "grows pepper and cardamom", "🌶️")]),
    ]

    # ================================================================== ACTIVITIES (NCF-FS physical, socio-emotional, aesthetic domains)
    activity = {
        "Pre-KG": [
            L("ac-feelings", "My Feelings", "😊", [("Happy", "I smile and laugh", "😀"), ("Sad", "I can ask for a hug", "😢"), ("Angry", "I take three deep breaths", "😠"),
                                                 ("Scared", "I hold a grown-up's hand", "😨"), ("Surprised", "Oh! Wow!", "😲"), ("Calm", "I feel quiet and okay", "😌")],
              "Ask: 'How do you feel today?' All feelings are okay."),
            L("ac-move", "Move Like Animals", "🐸", [("Hop like a frog", "", "🐸"), ("Stomp like an elephant", "", "🐘"), ("Waddle like a duck", "", "🦆"),
                                                   ("Fly like a bird", "", "🐦"), ("Stretch like a giraffe", "", "🦒"), ("Crawl like a crab", "", "🦀")]),
        ],
        "LKG": [
            L("ac-art", "Art and Craft", "🎨", [("Finger painting", "", "🖐️"), ("Leaf printing", "", "🍃"), ("Paper tearing", "", "📄"),
                                              ("Clay snake", "roll the clay", "🐍"), ("Thumb-print animals", "", "👍"), ("Pookalam with petals", "", "🌼")]),
            L("ac-music", "Music and Movement", "🎵", [("Clap clap", "clap two times", "👏"), ("Shake shake", "shake your hands", "🙌"),
                                                     ("Freeze dance", "stop when the music stops", "🧊"), ("Drum beat", "tap fast, tap slow", "🥁"),
                                                     ("Chenda beat", "a Kerala drum", "🥁")]),
            L("ac-courtesy", "Grace and Courtesy", "🙏", [("Namaste", "greet elders", "🙏"), ("Please", "when you ask", "🫶"), ("Thank you", "when you get", "😊"),
                                                       ("Sorry", "when you make a mistake", "🥺"), ("Wait for your turn", "", "⏳"), ("Push in your chair", "", "🪑")],
              "Montessori grace and courtesy: act each one out with a friend."),
        ],
        "UKG": [
            L("ac-body", "Body Balance", "🤸", [("Stand on one leg", "count to 5", "🦩"), ("Walk on a line", "", "➖"), ("Jump with two feet", "", "🦘"),
                                              ("Throw and catch a ball", "", "⚽"), ("Skip with a rope", "", "🪢"), ("Touch your toes", "", "🙆")]),
            L("ac-calm", "Calm Down Corner", "🧘", [("Smell the flower", "breathe in", "🌸"), ("Blow the candle", "breathe out", "🕯️"),
                                                  ("Count to ten", "", "🔟"), ("Squeeze a soft ball", "", "🟠"), ("Talk about it", "", "🗣️")]),
            L("ac-kindness", "Being Kind", "💛", [("Share your toys", "", "🧸"), ("Help a friend", "", "🤝"), ("Include everyone", "", "👫"),
                                                ("Say nice words", "", "💬"), ("Care for plants and animals", "", "🌱")]),
        ],
    }
    return activity
