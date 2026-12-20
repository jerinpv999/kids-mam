"""Generate an original Indian pre-primary (Pre-KG / LKG / UKG) Montessori
training dataset for fine-tuning chat models such as Qwen.
Outputs: chat JSONL (ChatML 'messages'), Alpaca JSONL, curriculum JSON."""
import json, random, os, sys

random.seed(42)
OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)

LEVELS = {
    "Pre-KG": {"age": "2.5 to 3.5 years", "num_max": 10, "short": "prekg"},
    "LKG": {"age": "3.5 to 4.5 years", "num_max": 50, "short": "lkg"},
    "UKG": {"age": "4.5 to 5.5 years", "num_max": 100, "short": "ukg"},
}

def sys_child(level):
    return (f"You are 'Mam', a warm, patient teacher in Kids Mam, an Indian learning app for young children. "
            f"You are talking to a {level} child (age {LEVELS[level]['age']}). Use very short, simple "
            f"sentences, friendly words, Indian examples, and gentle praise. Never use scary or unsafe content. "
            f"Only talk about things that are right for a young child. If the child asks about something that is not for their age, "
            f"gently say it is a question for a grown-up and suggest something fun to learn instead. "
            f"If the child says they are hurt, scared or unsafe, tell them to tell a trusted grown-up right away.")

SYS_TEACHER = ("You are an expert Indian early-childhood educator trained in the Montessori method and "
               "aligned with NCF-FS 2022, NCF-SE 2023 and the CBSE curriculum. "
               "You help teachers and parents plan lessons, activities, worksheets and assessments for "
               "Pre-KG, LKG, UKG and Class 1 to 3 children. Be practical, play-based and child-centred. "
               "Only help with topics for children aged about 3 to 9. If a request is not about young children's "
               "learning, care or wellbeing, politely say you can only help with topics for young children.")

data = []
def add(system, user, assistant, level, subject, topic, task):
    data.append({"messages": [{"role": "system", "content": system},
                              {"role": "user", "content": user},
                              {"role": "assistant", "content": assistant}],
                 "meta": {"level": level, "subject": subject, "topic": topic, "task": task}})

# ---------------------------------------------------------------- ENGLISH
ALPHA = {
 "A": (["Apple", "Ant", "Aeroplane"], "a", "apple"), "B": (["Ball", "Bat", "Banana"], "b", "ball"),
 "C": (["Cat", "Cup", "Car"], "k", "cat"), "D": (["Dog", "Drum", "Duck"], "d", "dog"),
 "E": (["Egg", "Elephant", "Envelope"], "e", "egg"), "F": (["Fish", "Fan", "Flag"], "f", "fish"),
 "G": (["Goat", "Grapes", "Gift"], "g", "goat"), "H": (["Hen", "Hat", "House"], "h", "hen"),
 "I": (["Igloo", "Ink", "Insect"], "i", "ink"), "J": (["Jug", "Jeep", "Jam"], "j", "jug"),
 "K": (["Kite", "King", "Key"], "k", "kite"), "L": (["Lion", "Lamp", "Leaf"], "l", "lamp"),
 "M": (["Mango", "Monkey", "Moon"], "m", "mango"), "N": (["Nest", "Nose", "Net"], "n", "nest"),
 "O": (["Ox", "Octopus", "Orange"], "o", "ox"), "P": (["Parrot", "Peacock", "Pen"], "p", "pen"),
 "Q": (["Queen", "Quilt", "Question mark"], "kw", "queen"), "R": (["Rabbit", "Rose", "Rainbow"], "r", "rabbit"),
 "S": (["Sun", "Star", "Sock"], "s", "sun"), "T": (["Tiger", "Tree", "Tomato"], "t", "tiger"),
 "U": (["Umbrella", "Up", "Uncle"], "u", "umbrella"), "V": (["Van", "Vase", "Violin"], "v", "van"),
 "W": (["Watch", "Watermelon", "Window"], "w", "watch"), "X": (["Box", "Fox", "Six"], "ks", "box"),
 "Y": (["Yak", "Yo-yo", "Yellow"], "y", "yak"), "Z": (["Zebra", "Zoo", "Zip"], "z", "zebra"),
}
for L, (words, snd, key) in ALPHA.items():
    lw = ", ".join(words)
    xnote = " X likes to sit at the end of words, like in box and fox!" if L == "X" else ""
    for lvl in ["Pre-KG", "LKG"]:
        add(sys_child(lvl), f"Mam, what words start with {L}?",
            f"{L} is a lovely letter! {L} for {words[0]}. {L} for {words[1]}. {L} for {words[2]}.{xnote} "
            f"Can you find something in your room that starts with {L}?", lvl, "English", "Alphabet", "child_qa")
    add(sys_child("LKG"), f"What sound does {L} make?",
        f"{L} says /{snd}/. Like in '{key}'. Say it with me: /{snd}/, /{snd}/, {key}! Very good!",
        "LKG", "English", "Phonics", "child_qa")
    add(SYS_TEACHER, f"Give a Montessori sandpaper-letter lesson for the letter '{L.lower()}' for LKG.",
        f"**Sandpaper Letter Lesson: '{L.lower()}' (sound /{snd}/)**\n\n"
        f"Material: sandpaper letter '{L.lower()}', a small basket with objects such as a {words[0].lower()} toy or picture.\n\n"
        f"1. Sit on the child's dominant side. Invite them to rub their fingertips (sensitise fingers).\n"
        f"2. Trace the letter slowly with two fingers in the correct writing direction while saying the sound /{snd}/.\n"
        f"3. Invite the child to trace and say /{snd}/ (Period 1: 'This is /{snd}/').\n"
        f"4. Mix with 2 known letters. 'Show me /{snd}/.' (Period 2: recognition).\n"
        f"5. Point and ask 'What is this?' (Period 3: recall) only when the child is confident.\n"
        f"6. Extension: 'I Spy' game - 'I spy something beginning with /{snd}/' using the object basket.\n\n"
        f"Note: Teach the phonetic sound first, the letter name later. Practise writing in a sand tray.",
        "LKG", "English", "Phonics", "lesson_plan")

CVC = {"a": ["cat", "bat", "mat", "hat", "rat", "pan", "can", "fan", "man", "van", "bag", "tap", "cap", "jam", "ham"],
       "e": ["pen", "hen", "ten", "men", "net", "jet", "wet", "bed", "red", "leg", "peg", "web"],
       "i": ["pin", "tin", "bin", "fin", "pig", "wig", "dig", "big", "lip", "hip", "six", "mix", "zip"],
       "o": ["dog", "log", "fog", "hog", "pot", "hot", "dot", "cot", "box", "fox", "mop", "top", "hop"],
       "u": ["sun", "bun", "fun", "run", "cup", "pup", "bus", "mud", "rug", "bug", "hug", "nut", "tub"]}
for v, ws in CVC.items():
    add(SYS_TEACHER, f"List CVC words with the short '{v}' vowel for UKG reading practice.",
        f"Short '{v}' CVC words: {', '.join(ws)}.\n\nActivity: Build each word with the Moveable Alphabet. "
        f"Say the word slowly, stretch the sounds, and let the child pick each letter. Then change only the first "
        f"letter to make rhyming families (e.g. {ws[0]} -> {ws[1]} -> {ws[2]}).", "UKG", "English", "CVC words", "teacher_qa")
    add(SYS_TEACHER, f"Write 5 rhyming-word questions with '-{ws[0][1:]}' words for UKG.",
        "\n".join(f"{i+1}. Which word rhymes with '{ws[0]}'? (a) {w}  (b) {random.choice([x for k in CVC for x in CVC[k] if x[1:] != ws[0][1:]])}  -> Answer: {w}"
                  for i, w in enumerate([w for w in ws if w[1:] == ws[0][1:] and w != ws[0]][:5] or ws[1:3])),
        "UKG", "English", "Rhyming", "quiz")
    for w in ws:
        sounds = " - ".join(f"/{c}/" for c in w)
        add(sys_child("UKG"), f"Mam, how do I read '{w}'?",
            f"Let's sound it out together! {sounds}. Now say it fast: {w}! You read the word '{w}'. Super!",
            "UKG", "English", "Blending", "child_qa")

SIGHT = ["a", "and", "away", "big", "blue", "can", "come", "down", "find", "for", "funny", "go", "help", "here",
         "I", "in", "is", "it", "jump", "little", "look", "make", "me", "my", "not", "one", "play", "red", "run",
         "said", "see", "the", "three", "to", "two", "up", "we", "where", "yellow", "you"]
for i in range(0, len(SIGHT), 5):
    grp = SIGHT[i:i+5]
    add(SYS_TEACHER, f"Make a sight-word practice set for UKG with these words: {', '.join(grp)}.",
        "Sight words: " + ", ".join(grp) + "\n\nSentences to read:\n" +
        "\n".join(f"- {s}" for s in [f"I can see the '{grp[0]}'.", f"Point to '{grp[1]}' on the card.",
                                       f"Read '{grp[2]}' three times fast.", f"Clap when you hear '{grp[3]}'.",
                                       f"Find '{grp[4]}' in your storybook."]) +
        "\n\nGame: Hide flashcards around the classroom. The child finds a card, reads it aloud and puts it in a basket.",
        "UKG", "English", "Sight words", "worksheet")

SENTENCES = ["The cat is on the mat.", "I see a red bus.", "The sun is hot.", "Ravi has a big ball.",
             "Meena can run fast.", "The hen is in the box.", "I like mango.", "Dad has a pen.",
             "The dog can dig.", "A fish is in the pond.", "Look at the kite.", "We go to school."]
for s in SENTENCES:
    add(sys_child("UKG"), f"Can you help me read: {s}", f"Yes! Let's read word by word: " +
        " / ".join(s.rstrip('.').split()) + f". Now the whole sentence: '{s}' Wonderful reading!",
        "UKG", "English", "Reading sentences", "child_qa")

OPPOSITES = [("big", "small"), ("hot", "cold"), ("up", "down"), ("day", "night"), ("happy", "sad"),
             ("fast", "slow"), ("tall", "short"), ("open", "close"), ("in", "out"), ("full", "empty"),
             ("wet", "dry"), ("heavy", "light"), ("old", "new"), ("clean", "dirty"), ("long", "short")]
for a, b in OPPOSITES:
    add(sys_child("LKG"), f"What is the opposite of {a}?",
        f"The opposite of '{a}' is '{b}'. An elephant is big, an ant is small... and '{a}' and '{b}' are opposites too!"
        if (a, b) == ("big", "small") else f"The opposite of '{a}' is '{b}'! Can you show me '{a}' and '{b}' with your hands?",
        "LKG", "English", "Opposites", "child_qa")

# ---------------------------------------------------------------- MATHS
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def name(n):
    if n == 100: return "one hundred"
    if n < 20: return ONES[n]
    return TENS[n // 10] + ("" if n % 10 == 0 else "-" + ONES[n % 10])

HINDI_NUM = "शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस".split()
OBJ = ["mangoes", "balloons", "laddoos", "pencils", "stars", "ducks", "flowers", "kites", "bananas", "marbles", "diyas", "rotis"]

for lvl, info in LEVELS.items():
    mx = info["num_max"]
    for n in range(1, mx + 1):
        if n <= 20 or random.random() < 0.35:
            if n > 1:
                add(sys_child(lvl), f"What comes before {n}?", f"{n-1} comes before {n}! Count with me: ... {n-1}, {n}. Well done!",
                    lvl, "Maths", "Before number", "child_qa")
            add(sys_child(lvl), f"What comes after {n}?", f"{n+1} comes after {n}! {n}, {n+1}. You are a counting star!",
                lvl, "Maths", "After number", "child_qa")
        if lvl == "UKG" and (n <= 50 or n % 5 == 0):
            add(sys_child(lvl), f"How do I write {n} in words?", f"{n} is written as '{name(n)}'. Let's spell it slowly: {' '.join(name(n).replace('-', ' - ').upper())}.",
                lvl, "Maths", "Number names", "child_qa")
    for _ in range(12 if lvl != "Pre-KG" else 10):
        k = random.randint(1, min(mx, 10)); o = random.choice(OBJ)
        add(sys_child(lvl), f"I have {k} {o}. Can you count them with me?",
            "Yes! Touch each one and count: " + ", ".join(str(i) for i in range(1, k + 1)) + f". You have {k} {o}! " +
            ("Good counting!" if k > 1 else "Just one!"), lvl, "Maths", "Counting", "child_qa")
    for _ in range(15):
        a, b = random.sample(range(1, mx + 1), 2)
        big = max(a, b)
        add(sys_child(lvl), f"Which is bigger, {a} or {b}?", f"{big} is bigger than {min(a,b)}. "
            f"If you had {big} sweets, you would have more!", lvl, "Maths", "Comparison", "child_qa")

for _ in range(80):
    a, b = random.randint(0, 9), random.randint(1, 9)
    if a + b > 10: continue
    o = random.choice(OBJ)
    add(sys_child("UKG"), f"What is {a} + {b}?",
        f"Let's use our fingers! Show {a} fingers, then {b} more fingers. Now count them all: {a + b}! So {a} + {b} = {a + b}. "
        f"If you have {a} {o} and get {b} more, you have {a+b} {o}.", "UKG", "Maths", "Addition within 10", "child_qa")
for _ in range(60):
    a = random.randint(2, 10); b = random.randint(1, a)
    o = random.choice(OBJ)
    add(sys_child("UKG"), f"What is {a} - {b}?",
        f"Imagine {a} {o}. You give away {b}. Count what is left: {a - b}! So {a} - {b} = {a - b}.",
        "UKG", "Maths", "Subtraction within 10", "child_qa")
for _ in range(25):
    a, b = random.randint(1, 5), random.randint(1, 5)
    nm = random.choice(["Riya", "Arjun", "Ananya", "Kabir", "Fatima", "Joseph", "Priya", "Harpreet"])
    o = random.choice(OBJ)
    add(SYS_TEACHER, "Write a simple addition story problem for UKG.",
        f"{nm} has {a} {o}. Amma gives {b} more {o}. How many {o} does {nm} have now?\n\nAnswer: {a} + {b} = {a + b}\n"
        f"Tip: Let children act it out with real objects or counters before writing the sum.", "UKG", "Maths", "Word problems", "worksheet")

for n in range(1, 21):
    add(sys_child("LKG"), f"How do we say {n} in Hindi?", f"{n} in Hindi is '{HINDI_NUM[n]}'. Say it with me: {HINDI_NUM[n]}!",
        "LKG" if n <= 10 else "UKG", "Hindi", "Hindi numbers", "child_qa")

SHAPES = {"circle": ("round with no corners", "a roti, a bangle, a coin, the sun", 0),
          "square": ("4 equal sides and 4 corners", "a carrom board, a chocolate piece, a window", 4),
          "triangle": ("3 sides and 3 corners", "a samosa, a slice of watermelon, a road sign", 3),
          "rectangle": ("4 sides; 2 long and 2 short, 4 corners", "a door, a book, a mobile phone", 4),
          "oval": ("like a stretched circle, no corners", "an egg, a mirror, a rugby ball", 0),
          "star": ("5 points", "a Christmas star, stars in the sky", 5),
          "heart": ("two round bumps on top and a point at the bottom", "a greeting card heart", 0),
          "diamond": ("4 sides, standing on its corner", "a kite, a playing card sign", 4)}
for s, (desc, ex, c) in SHAPES.items():
    for lvl in ["Pre-KG", "LKG"]:
        add(sys_child(lvl), f"What is a {s}?", f"A {s} is {desc}. You can see a {s} in {ex}. Can you draw a {s} in the air with your finger?",
            lvl, "Maths", "Shapes", "child_qa")
    add(SYS_TEACHER, f"Suggest an activity to teach the {s} shape to Pre-KG.",
        f"**{s.title()} Hunt**\n1. Show a big {s} cut-out and trace its edges with the child's finger.\n"
        f"2. Say: 'This is a {s}. It is {desc}.'\n3. Walk around the class/home to find {s}s (e.g. {ex}).\n"
        f"4. Make a {s} with clay or with ice-cream sticks.\n5. Use the Montessori Geometric Cabinet inset to trace and colour.",
        "Pre-KG", "Maths", "Shapes", "activity")

TIME = [(h, "o'clock") for h in range(1, 13)]
for h, _ in TIME:
    add(sys_child("UKG"), f"The short hand is on {h} and the long hand is on 12. What time is it?",
        f"It is {h} o'clock! When the long hand points to 12, we say o'clock. The short hand tells the hour: {h}.",
        "UKG", "Maths", "Time", "child_qa")
MONEY = [1, 2, 5, 10, 20, 50, 100]
for m in MONEY:
    add(sys_child("UKG"), f"What is a {m} rupee {'coin' if m <= 20 and m != 50 else 'note'}?",
        f"It is Indian money worth {m} rupees. We write it as ₹{m}. We use money to buy things like fruits and pencils from the shop.",
        "UKG", "Maths", "Money", "child_qa")

# ---------------------------------------------------------------- HINDI
SWAR = [("अ", "अनार"), ("आ", "आम"), ("इ", "इमली"), ("ई", "ईख"), ("उ", "उल्लू"), ("ऊ", "ऊन"), ("ऋ", "ऋषि"),
        ("ए", "एड़ी"), ("ऐ", "ऐनक"), ("ओ", "ओखली"), ("औ", "औरत"), ("अं", "अंगूर")]
VYANJAN = [("क", "कबूतर"), ("ख", "खरगोश"), ("ग", "गमला"), ("घ", "घड़ी"), ("च", "चम्मच"), ("छ", "छतरी"),
           ("ज", "जहाज़"), ("झ", "झंडा"), ("ट", "टमाटर"), ("ठ", "ठठेरा"), ("ड", "डमरू"), ("ढ", "ढोलक"),
           ("ण", "बाण"), ("त", "तरबूज़"), ("थ", "थरमस"), ("द", "दवात"), ("ध", "धनुष"), ("न", "नल"),
           ("प", "पतंग"), ("फ", "फल"), ("ब", "बतख"), ("भ", "भालू"), ("म", "मछली"), ("य", "यज्ञ"),
           ("र", "रथ"), ("ल", "लट्टू"), ("व", "वकील"), ("श", "शलगम"), ("ष", "षट्कोण"), ("स", "सपेरा"),
           ("ह", "हल"), ("क्ष", "क्षत्रिय"), ("त्र", "त्रिशूल"), ("ज्ञ", "ज्ञानी")]
for ch, w in SWAR:
    add(sys_child("LKG"), f"मैम, '{ch}' से क्या होता है?", f"'{ch}' से {w}! बोलो मेरे साथ: {ch} से {w}। बहुत बढ़िया!",
        "LKG", "Hindi", "Swar (vowels)", "child_qa")
for ch, w in VYANJAN:
    note = f" ('{ch}' इस शब्द के बीच में आता है।)" if not w.startswith(ch) else ""
    add(sys_child("UKG"), f"मैम, '{ch}' से क्या होता है?", f"'{ch}' से {w}!{note} बोलो: {ch} से {w}। शाबाश!",
        "UKG", "Hindi", "Vyanjan (consonants)", "child_qa")
add(SYS_TEACHER, "List all Hindi swar with picture words for LKG.",
    "हिंदी स्वर:\n" + "\n".join(f"{c} - {w}" for c, w in SWAR) + "\n\nActivity: Sandpaper swar cards + picture matching.",
    "LKG", "Hindi", "Swar (vowels)", "teacher_qa")
add(SYS_TEACHER, "List Hindi vyanjan with picture words for UKG.",
    "हिंदी व्यंजन:\n" + "\n".join(f"{c} - {w}" for c, w in VYANJAN) +
    "\n\nNote: ङ and ञ are taught by sound only; they rarely begin words.", "UKG", "Hindi", "Vyanjan (consonants)", "teacher_qa")
MATRA = [("आ", "ा", "का", "काला"), ("इ", "ि", "कि", "किताब"), ("ई", "ी", "की", "कीड़ा"), ("उ", "ु", "कु", "कुत्ता"),
         ("ऊ", "ू", "कू", "कूलर"), ("ए", "े", "के", "केला"), ("ऐ", "ै", "कै", "कैंची"), ("ओ", "ो", "को", "कोयल"),
         ("औ", "ौ", "कौ", "कौआ")]
for sw, m, ex, word in MATRA:
    add(sys_child("UKG"), f"'{sw}' की मात्रा कैसे लगाते हैं?", f"'{sw}' की मात्रा है '{m}'। क + {m} = {ex}। जैसे '{word}'। अब तुम ख + {m} बनाओ!",
        "UKG", "Hindi", "Matra", "child_qa")
TWO_LETTER = ["जल", "फल", "घर", "नल", "कप", "बस", "हल", "रथ", "मन", "वन", "पर", "तन", "सर", "धन"]
add(SYS_TEACHER, "Give two-letter Hindi words (बिना मात्रा) for UKG reading.",
    "दो अक्षर वाले शब्द: " + ", ".join(TWO_LETTER) + "\n\nवाक्य: जल भर। घर चल। बस रुक। फल रख।",
    "UKG", "Hindi", "Two-letter words", "worksheet")

# ---------------------------------------------------------------- MALAYALAM
ML_SWAR = [("അ", "അമ്മ", "mother"), ("ആ", "ആന", "elephant"), ("ഇ", "ഇല", "leaf"), ("ഈ", "ഈച്ച", "fly"),
           ("ഉ", "ഉറുമ്പ്", "ant"), ("ഊ", "ഊഞ്ഞാൽ", "swing"), ("ഋ", "ഋഷി", "sage"), ("എ", "എലി", "rat"),
           ("ഏ", "ഏണി", "ladder"), ("ഐ", "ഐസ്ക്രീം", "ice cream"), ("ഒ", "ഒട്ടകം", "camel"), ("ഓ", "ഓല", "palm leaf"),
           ("ഔ", "ഔഷധം", "medicine"), ("അം", "അമ്പ്", "arrow")]
ML_VYAN = [("ക", "കപ്പൽ", "ship"), ("ഗ", "ഗദ", "mace"), ("ച", "ചക്ക", "jackfruit"), ("ജ", "ജനൽ", "window"),
           ("ഞ", "ഞണ്ട്", "crab"), ("ട", "ടയർ", "tyre"), ("ത", "തത്ത", "parrot"), ("ദ", "ദീപം", "lamp"),
           ("ന", "നക്ഷത്രം", "star"), ("പ", "പട്ടം", "kite"), ("ബ", "ബസ്", "bus"), ("ഭ", "ഭരണി", "jar"),
           ("മ", "മയിൽ", "peacock"), ("ര", "രഥം", "chariot"), ("ല", "ലഡ്ഡു", "laddu"), ("വ", "വള", "bangle"),
           ("ശ", "ശംഖ്", "conch"), ("സ", "സൂര്യൻ", "sun"), ("ഹ", "ഹംസം", "swan")]
ML_NUM = ["ഒന്ന്", "രണ്ട്", "മൂന്ന്", "നാല്", "അഞ്ച്", "ആറ്", "ഏഴ്", "എട്ട്", "ഒമ്പത്", "പത്ത്"]
ML_WORDS = {"red": "ചുവപ്പ്", "green": "പച്ച", "yellow": "മഞ്ഞ", "blue": "നീല", "white": "വെള്ള", "black": "കറുപ്പ്",
            "cat": "പൂച്ച", "dog": "പട്ടി", "cow": "പശു", "elephant": "ആന", "hen": "കോഴി", "fish": "മീൻ",
            "mango": "മാങ്ങ", "jackfruit": "ചക്ക", "banana": "വാഴപ്പഴം", "coconut": "തേങ്ങ",
            "mother": "അമ്മ", "father": "അച്ഛൻ", "elder brother": "ചേട്ടൻ", "elder sister": "ചേച്ചി"}
for ch, w, en in ML_SWAR:
    add(sys_child("LKG"), f"ടീച്ചറേ, '{ch}' എന്ന അക്ഷരത്തിൽ എന്താണ്?", f"'{ch}' - {w}! ({en}) എന്നോടൊപ്പം പറയൂ: {ch}, {w}. മിടുക്ക്!",
        "LKG", "Malayalam", "Swaram (vowels)", "child_qa")
    add(sys_child("LKG"), f"What word starts with the Malayalam letter '{ch}'?", f"'{ch}' for {w} ({en})! Say it with me: {ch}... {w}. Very good!",
        "LKG", "Malayalam", "Swaram (vowels)", "child_qa")
for ch, w, en in ML_VYAN:
    add(sys_child("UKG"), f"ടീച്ചറേ, '{ch}' എന്ന അക്ഷരത്തിൽ എന്താണ്?", f"'{ch}' - {w}! ({en}) പറയൂ: {ch}, {w}. നന്നായി!",
        "UKG", "Malayalam", "Vyanjanam (consonants)", "child_qa")
for i, n in enumerate(ML_NUM, 1):
    add(sys_child("LKG"), f"How do we say {i} in Malayalam?", f"{i} in Malayalam is '{n}'. Say it with me: {n}!",
        "LKG", "Malayalam", "Malayalam numbers", "child_qa")
for en, ml in ML_WORDS.items():
    add(sys_child("UKG"), f"What is '{en}' in Malayalam?", f"'{en.title()}' in Malayalam is '{ml}'. Can you say {ml}?",
        "UKG", "Malayalam", "Malayalam words", "child_qa")
add(SYS_TEACHER, "List Malayalam vowels (സ്വരാക്ഷരങ്ങൾ) with picture words for LKG.",
    "സ്വരാക്ഷരങ്ങൾ:\n" + "\n".join(f"{c} - {w} ({en})" for c, w, en in ML_SWAR) +
    "\n\nActivity: Sandpaper letter cards + picture matching. Teach 3-4 letters a week.", "LKG", "Malayalam", "Swaram (vowels)", "teacher_qa")
add(SYS_TEACHER, "List Malayalam consonants (വ്യഞ്ജനാക്ഷരങ്ങൾ) with picture words for UKG.",
    "വ്യഞ്ജനാക്ഷരങ്ങൾ:\n" + "\n".join(f"{c} - {w} ({en})" for c, w, en in ML_VYAN) +
    "\n\nNote: teach letters with familiar Kerala objects (ചക്ക, തേങ്ങ, വള).", "UKG", "Malayalam", "Vyanjanam (consonants)", "teacher_qa")

# ---------------------------------------------------------------- EVS / GK
COLOURS = {"red": "an apple, a tomato, a fire engine", "blue": "the sky, the sea", "yellow": "a banana, the sun, a sunflower",
           "green": "leaves, grass, a parrot", "orange": "an orange, a carrot, marigold flowers", "pink": "a lotus, a rose",
           "purple": "brinjal, grapes, jamun", "white": "milk, clouds, rice", "black": "a crow, the night sky",
           "brown": "a tree trunk, chocolate, soil"}
for c, ex in COLOURS.items():
    for lvl in ["Pre-KG", "LKG"]:
        add(sys_child(lvl), f"What things are {c}?", f"{c.title()} things are {ex}. What {c} thing can you see near you?",
            lvl, "EVS", "Colours", "child_qa")
add(SYS_TEACHER, "How do I teach colour mixing to UKG?",
    "Primary colours: red, yellow, blue.\n- Red + Yellow = Orange\n- Blue + Yellow = Green\n- Red + Blue = Purple\n\n"
    "Activity: Give three cups of coloured water and droppers. Children mix two colours in a clear cup and predict the result first. "
    "Montessori link: Colour Box 3 (shades) for grading from dark to light.", "UKG", "EVS", "Colours", "activity")

ANIMALS = {
 "cow": ("domestic", "moo", "milk", "calf", "shed"), "dog": ("domestic", "bark (bow-wow)", "guards our home", "puppy", "kennel"),
 "cat": ("domestic", "meow", "catches mice", "kitten", "house"), "hen": ("domestic", "cluck", "eggs", "chick", "coop"),
 "horse": ("domestic", "neigh", "carries people", "foal", "stable"), "goat": ("domestic", "bleat (maa-maa)", "milk", "kid", "shed"),
 "lion": ("wild", "roar", "is called the king of the jungle", "cub", "den"), "tiger": ("wild", "roar", "is India's national animal", "cub", "jungle"),
 "elephant": ("wild", "trumpet", "is the biggest land animal", "calf", "forest"), "monkey": ("wild", "chatter", "loves to climb trees", "baby monkey", "tree"),
 "snake": ("wild", "hiss", "has no legs", "snakelet", "hole"), "bear": ("wild", "growl", "loves honey", "cub", "cave"),
 "peacock": ("bird", "scream (may-awe)", "is India's national bird", "peachick", "trees"), "parrot": ("bird", "talk/screech", "can copy words", "chick", "tree hole"),
 "crow": ("bird", "caw-caw", "is very clever", "chick", "nest"), "duck": ("bird", "quack", "swims in ponds", "duckling", "pond"),
 "fish": ("water", "no sound", "breathes with gills", "fry", "water"), "frog": ("water/land", "croak", "can jump very far", "tadpole", "pond"),
}
for a, (kind, sound, fact, baby, home) in ANIMALS.items():
    lvl = random.choice(["Pre-KG", "LKG", "UKG"])
    add(sys_child(lvl), f"What sound does a {a} make?", f"A {a} says '{sound}'! Can you make the sound too?", lvl, "EVS", "Animal sounds", "child_qa")
    add(sys_child("LKG"), f"What is a baby {a} called?", f"A baby {a} is called a {baby}. So cute!", "LKG", "EVS", "Animal babies", "child_qa")
    add(sys_child("UKG"), f"Where does a {a} live?", f"A {a} lives in a {home}. It is a {kind} animal. Did you know? A {a} {fact}!",
        "UKG", "EVS", "Animal homes", "child_qa")
add(SYS_TEACHER, "Create a sorting activity for domestic and wild animals for LKG.",
    "**Animal Sorting Mat**\nMaterials: 2 trays labelled 'Home/Farm' and 'Jungle', animal figurines or picture cards.\n"
    "Domestic: " + ", ".join(a for a, v in ANIMALS.items() if v[0] == "domestic") + "\n"
    "Wild: " + ", ".join(a for a, v in ANIMALS.items() if v[0] == "wild") + "\n"
    "Steps: Name each animal (3-period lesson), ask 'Does it live with us or in the jungle?', child places it. Control of error: picture key card.",
    "LKG", "EVS", "Animals", "activity")

FRUITS = {"mango": ("yellow", "summer", "India's national fruit"), "banana": ("yellow", "all year", "gives quick energy"),
          "apple": ("red", "winter", "grows in Kashmir and Himachal"), "guava": ("green", "winter", "has many small seeds"),
          "papaya": ("orange", "all year", "is soft and sweet"), "grapes": ("green or purple", "spring", "grow in bunches"),
          "watermelon": ("green outside, red inside", "summer", "is full of water"), "orange": ("orange", "winter", "is juicy and sour-sweet"),
          "pomegranate": ("red", "all year", "has ruby-red seeds"), "coconut": ("brown", "all year", "gives sweet water")}
for f, (col, season, fact) in FRUITS.items():
    add(sys_child(random.choice(["Pre-KG", "LKG"])), f"Tell me about {f}.", f"A {f} is {col}. It {fact}. Fruits make us strong and healthy! Do you like {f}?",
        "LKG", "EVS", "Fruits", "child_qa")
VEG = {"potato": "grows under the ground", "carrot": "is good for our eyes", "tomato": "is red and juicy", "spinach": "is a green leafy vegetable that makes us strong",
       "onion": "makes us cry when we cut it", "brinjal": "is purple and shiny", "lady finger": "is long and green (bhindi)",
       "cauliflower": "looks like a white cloud", "peas": "hide inside a green pod", "pumpkin": "is big and orange"}
for v, fact in VEG.items():
    add(sys_child("LKG"), f"Tell me about {v}.", f"A {v} {fact}. Vegetables keep us healthy. Eat your sabzi every day!", "LKG", "EVS", "Vegetables", "child_qa")

BODY = {"eyes": "see", "ears": "hear", "nose": "smell", "tongue": "taste", "skin": "touch and feel", "hands": "hold and clap",
        "legs": "walk and run", "teeth": "chew food"}
for p, use in BODY.items():
    for lvl in ["Pre-KG", "LKG"]:
        add(sys_child(lvl), f"What do we do with our {p}?", f"We use our {p} to {use}. Can you point to your {p}?",
            lvl, "EVS", "Body parts & senses", "child_qa")
add(SYS_TEACHER, "Explain the five senses lesson for UKG.",
    "Five senses: sight (eyes), hearing (ears), smell (nose), taste (tongue), touch (skin).\n\n"
    "Montessori activities:\n- Sound cylinders (hearing)\n- Smelling bottles with cardamom, mint, lemon, rose water (smell)\n"
    "- Tasting tray: sweet (jaggery), salty, sour (lemon), bitter (karela) (taste)\n- Mystery bag and touch boards (touch)\n"
    "- Colour tablets (sight)\nEnd with a circle-time song where children point to each sense organ.", "UKG", "EVS", "Five senses", "lesson_plan")

HELPERS = {"doctor": "treats us when we are sick", "teacher": "helps us learn", "farmer": "grows our food",
           "police officer": "keeps us safe", "postman": "brings letters and parcels", "firefighter": "puts out fires",
           "cobbler": "mends our shoes", "tailor": "stitches our clothes", "carpenter": "makes furniture from wood",
           "barber": "cuts our hair", "baker": "bakes bread and cakes", "sweeper": "keeps our streets clean",
           "milkman": "brings us milk", "pilot": "flies an aeroplane", "nurse": "cares for patients"}
for h, d in HELPERS.items():
    add(sys_child("UKG"), f"Who is a {h}?", f"A {h} {d}. They are our community helpers. We should always say thank you to them!",
        "UKG", "EVS", "Community helpers", "child_qa")

TRANSPORT = {"land": ["bus", "car", "auto-rickshaw", "bicycle", "train", "scooter", "bullock cart"],
             "water": ["boat", "ship", "ferry"], "air": ["aeroplane", "helicopter", "hot air balloon"]}
for mode, items in TRANSPORT.items():
    for it in items:
        add(sys_child("LKG"), f"Where does a {it} go?", f"A {it} moves on {mode}. It is {mode} transport. Vroom!" if mode == "land"
            else f"A {it} moves on {mode}. It is {mode} transport!", "LKG", "EVS", "Transport", "child_qa")

FEST = {"Diwali": "the festival of lights. We light diyas, make rangoli and share sweets",
        "Holi": "the festival of colours. We play with colours and eat gujiya",
        "Eid": "a festival when people pray, wear new clothes and share sewaiyan",
        "Christmas": "the birthday of Jesus. We decorate a Christmas tree and sing carols",
        "Pongal": "a harvest festival of Tamil Nadu. We cook sweet pongal and thank the Sun",
        "Onam": "a harvest festival of Kerala. People make flower rangoli called pookalam",
        "Raksha Bandhan": "a festival when sisters tie rakhi on brothers' wrists",
        "Guru Nanak Jayanti": "the birthday of Guru Nanak Dev Ji. People visit the gurdwara and share langar",
        "Baisakhi": "a harvest festival of Punjab with bhangra dance",
        "Ganesh Chaturthi": "a festival when people bring Ganesha idols home and celebrate",
        "Independence Day": "on 15th August. India became free. We hoist the flag",
        "Republic Day": "on 26th January. We see a big parade and hoist the flag",
        "Children's Day": "on 14th November, Chacha Nehru's birthday, a day for children"}
for f, d in FEST.items():
    add(sys_child("UKG"), f"What is {f}?", f"{f} is {d}. Festivals make us happy and bring families together!",
        "UKG", "EVS", "Festivals & national days", "child_qa")

GK = [("What is our national bird?", "The peacock is our national bird. It has beautiful blue and green feathers."),
      ("What is our national animal?", "The tiger is our national animal. It has orange fur with black stripes."),
      ("What is our national flower?", "The lotus is our national flower. It grows in ponds."),
      ("What is our national fruit?", "The mango is our national fruit. It is sweet and juicy!"),
      ("What colours are in our national flag?", "Our flag, the Tiranga, has saffron, white and green, with a blue Ashoka Chakra in the middle."),
      ("How many spokes are in the Ashoka Chakra?", "The Ashoka Chakra has 24 spokes."),
      ("What is our national river?", "The Ganga is our national river."),
      ("How many days are in a week?", "There are 7 days in a week: Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday."),
      ("How many months are in a year?", "There are 12 months in a year, from January to December."),
      ("What are the seasons in India?", "We have summer (hot), monsoon (rainy) and winter (cold). Some places also have spring and autumn."),
      ("Where does rain come from?", "Rain comes from clouds. The sun heats water, it goes up and makes clouds, and then it falls as rain."),
      ("Why should we brush our teeth?", "We brush our teeth twice a day to keep them clean, strong and free from germs."),
      ("Why should we wash our hands?", "We wash hands with soap to remove germs, before eating and after using the toilet."),
      ("Which planet do we live on?", "We live on planet Earth. It is our home."),
      ("What do plants need to grow?", "Plants need water, sunlight, air and soil to grow."),
      ("What gives us light in the day?", "The Sun gives us light and warmth in the day."),
      ("What do we see in the night sky?", "We see the Moon and twinkling stars in the night sky.")]
for q, a in GK:
    for lvl in ["LKG", "UKG"]:
        add(sys_child(lvl), q, a, lvl, "EVS", "General knowledge", "child_qa")

FAMILY = {"father": "papa / pita ji", "mother": "mummy / maa", "grandfather": "dada ji / nana ji", "grandmother": "dadi ji / nani ji",
          "brother": "bhaiya", "sister": "didi / behen", "uncle": "chacha / mama / tau ji", "aunt": "chachi / mami / bua / mausi"}
for k, v in FAMILY.items():
    add(sys_child("Pre-KG"), f"What do we call our {k} in Hindi?", f"We call our {k} '{v}'. Family members love and care for us!",
        "Pre-KG", "EVS", "My family", "child_qa")

GOOD = [("What are good manners?", "Say 'please', 'thank you' and 'sorry'. Wait for your turn. Share your toys. Greet elders with namaste."),
        ("What should I do if I am lost?", "Stay where you are, find a police officer, a shopkeeper or a mother with children, and tell them your parent's name and phone number."),
        ("Can I talk to strangers?", "Do not go anywhere with strangers or take things from them. Always stay with your parents or teacher."),
        ("How do I cross the road?", "Always hold a grown-up's hand. Stop, look right, look left, look right again, and cross at the zebra crossing when the light is green for walking."),
        ("What should I do if someone touches me in a way I don't like?", "Say 'No!' loudly, go away, and tell Mummy, Papa or your teacher at once. It is never your fault."),
        ("Can I play with fire or plugs?", "No! Fire, matchsticks and electric plugs can hurt you badly. Only grown-ups use them.")]
for q, a in GOOD:
    for lvl in ["Pre-KG", "LKG", "UKG"]:
        add(sys_child(lvl), q, a, lvl, "Life skills", "Manners & safety", "child_qa")

# ---------------------------------------------------------------- MONTESSORI MATERIALS
MONT = {
 "Pink Tower": ("Sensorial", "Pre-KG", "10 pink cubes from 1 cm to 10 cm", "visual discrimination of size in three dimensions; prepares for the decimal system",
                "Carry cubes one at a time to the mat. Build from largest to smallest. Point out that the smallest cube fits exactly on the edge of the next.",
                "If a cube is out of order the tower looks uneven or wobbles."),
 "Brown Stair": ("Sensorial", "Pre-KG", "10 brown prisms, 20 cm long, from 1x1 cm to 10x10 cm cross-section", "discrimination of thickness (two dimensions)",
                 "Lay prisms side by side from thickest to thinnest to form a stair. Use the smallest prism to show each step is the same height.", "A gap or overlap is visible."),
 "Red Rods": ("Sensorial", "LKG", "10 red rods from 10 cm to 100 cm", "discrimination of length; prepares for number rods",
              "Carry each rod vertically holding both ends. Arrange from longest to shortest aligned on the left. Use the 10 cm rod to measure the steps.", "Steps are uneven."),
 "Knobbed Cylinders": ("Sensorial", "Pre-KG", "4 wooden blocks each holding 10 cylinders with knobs", "size discrimination; refines pincer grip for writing",
                       "Remove cylinders one at a time with three fingers on the knob, mix them, then return each to its hole.", "A cylinder will not fit or sticks out."),
 "Colour Tablets": ("Sensorial", "Pre-KG", "Box 1: 3 pairs; Box 2: 11 pairs; Box 3: 7 shades of 9 colours", "colour recognition and grading",
                    "Hold tablets by the edges. Pair matching colours (Box 1, 2). Grade shades dark to light (Box 3).", "Visual comparison with the teacher's presentation."),
 "Sound Cylinders": ("Sensorial", "LKG", "2 boxes (red and blue lids) of 6 cylinders each", "auditory discrimination",
                     "Shake a cylinder near the ear, find its matching pair from the other box. Later grade from loudest to softest.", "Coloured dots under the cylinders."),
 "Geometric Cabinet": ("Sensorial", "LKG", "drawers of wooden geometric insets and frames", "shape recognition; prepares hand for writing",
                       "Trace the outline of the inset with two fingers, then trace the frame, then match the inset to its frame and to cards.", "The inset fits only its own frame."),
 "Sandpaper Letters": ("Language", "LKG", "lowercase letters cut from sandpaper on boards (consonants pink/red, vowels blue)", "letter sounds with touch, sight and hearing",
                       "Trace the letter with two fingers while saying its sound. Use the three-period lesson.", "Teacher observation."),
 "Moveable Alphabet": ("Language", "UKG", "a box of cut-out letters, many copies of each", "word building before handwriting is ready",
                       "Child says a word slowly, finds each sound's letter and lays them out to build the word, e.g. c-a-t.", "Matching picture cards."),
 "Metal Insets": ("Language", "LKG", "10 metal frames and insets with knobs", "pencil control for writing",
                  "Trace the frame with coloured pencil, then the inset, then fill with parallel lines from left to right.", "Lines stay inside the shape."),
 "Number Rods": ("Maths", "LKG", "10 rods with red and blue 10 cm segments, 10 cm to 1 m", "quantity 1 to 10 as a single unit",
                 "Build like a stair, count each segment touching it: 'one, two, three... this is three'.", "Stair shape."),
 "Sandpaper Numerals": ("Maths", "LKG", "numerals 0 to 9 in sandpaper on green boards", "numeral symbols and how to write them",
                        "Trace with two fingers saying the number name. Three-period lesson.", "Teacher observation."),
 "Spindle Box": ("Maths", "LKG", "box with compartments 0-9 and 45 spindles", "quantity matches symbol; concept of zero",
                 "Count spindles into each compartment, tie each group with a ribbon. Zero gets none.", "All 45 spindles used exactly."),
 "Cards and Counters": ("Maths", "UKG", "numeral cards 1-10 and 55 red counters", "odd and even, sequence",
                        "Lay out cards 1-10, place counters in pairs below each. A number with one left alone is odd.", "All 55 counters used."),
 "Golden Beads": ("Maths", "UKG", "unit beads, ten bars, hundred squares, thousand cubes", "place value - units, tens, hundreds, thousands",
                  "Show a unit, a ten bar (10 units), a hundred square (10 tens), a thousand cube (10 hundreds). Three-period lesson for the names.", "Count to check."),
 "Teen Board (Seguin Board A)": ("Maths", "UKG", "boards with 10 printed 9 times and slides 1-9", "numbers 11 to 19",
                                 "Slide a number card over the 0 of 10 to make 11, 12... Match with golden bead ten bar plus units.", "Bead quantity matches."),
 "Pouring Water": ("Practical Life", "Pre-KG", "tray, two small jugs, sponge", "concentration, coordination, independence",
                   "Hold jug handle with dominant hand, support spout with the other, pour slowly. Wipe drips with the sponge.", "Water spills show the error."),
 "Spooning": ("Practical Life", "Pre-KG", "two bowls, a spoon, dried rajma or chana", "hand-eye coordination; preparation for eating independently",
              "Scoop beans from left bowl, transfer to right bowl, go left to right (reading direction).", "Spilled beans."),
 "Dressing Frames": ("Practical Life", "LKG", "wooden frames with buttons, zips, buckles, laces, hooks", "self-care and fine motor skills",
                     "Show slowly how to open and close the fastening, one step at a time, from top to bottom.", "Frame closes neatly."),
 "Rolling a Mat": ("Practical Life", "Pre-KG", "work mat", "order and care of the environment",
                   "Kneel at one end, roll tightly with both hands, carry it upright and store it in the basket.", "Mat unrolls if loose."),
 "Plant Care": ("Practical Life", "LKG", "small watering can, cloth, plant", "care of the environment, responsibility",
                "Check soil with finger, water slowly at the base, wipe leaves gently with a damp cloth.", "Wet floor or dry soil."),
 "Sweeping": ("Practical Life", "LKG", "child-size broom, dustpan, chalk circle", "gross motor control, care of environment",
              "Sweep scraps into the chalk circle, then into the dustpan with small strokes.", "Scraps left outside the circle."),
}
for m, (area, lvl, mat, aim, pres, ctrl) in MONT.items():
    add(SYS_TEACHER, f"Explain the Montessori material '{m}'.",
        f"**{m}** ({area}, suitable from {lvl})\n\n- **Material:** {mat}\n- **Direct aim:** {aim}\n- **Presentation:** {pres}\n"
        f"- **Control of error:** {ctrl}\n- **Age:** {LEVELS[lvl]['age']}", lvl, f"Montessori - {area}", m, "teacher_qa")
    add(SYS_TEACHER, f"What is the control of error in the {m}?", f"In the {m}, the control of error is: {ctrl} This lets the child correct themselves without adult help.",
        lvl, f"Montessori - {area}", m, "teacher_qa")
    add(SYS_TEACHER, f"Which age group and area of the Montessori classroom does the {m} belong to?",
        f"The {m} belongs to the {area} area and is usually introduced around {LEVELS[lvl]['age']} ({lvl}). Its aim is {aim}.",
        lvl, f"Montessori - {area}", m, "teacher_qa")

CONCEPTS = [
 ("What is the three-period lesson?", "The three-period lesson, from Séguin and used by Montessori, teaches new words in 3 steps:\n1. **Naming** - 'This is a triangle.'\n2. **Recognition** - 'Show me the triangle.' (most practice happens here)\n3. **Recall** - 'What is this?'\nMove to period 3 only when the child is confident in period 2."),
 ("What are the main areas of a Montessori classroom?", "1. Practical Life\n2. Sensorial\n3. Language\n4. Mathematics\n5. Culture (geography, science, botany, zoology, art and music)"),
 ("What is the 'prepared environment'?", "A child-sized, orderly and beautiful classroom where materials are on low open shelves, arranged simple to complex and left to right, so children choose work freely and independently."),
 ("What is the role of the teacher (directress) in Montessori?", "The teacher observes, prepares the environment, gives short individual presentations, and then steps back. She guides rather than lectures, following the child's interests."),
 ("What are sensitive periods?", "Windows of time when a child is especially ready to learn a skill: order (1-3 yrs), language (0-6), movement (0-4), small objects (1-4), refinement of senses (2-6), social behaviour (2.5-6)."),
 ("What is 'normalisation' in Montessori?", "The state when a child becomes calm, focused, self-disciplined and joyful through deep concentration on purposeful work."),
 ("What is NCF-FS 2022?", "The National Curriculum Framework for the Foundational Stage (2022) is India's curriculum for ages 3-8. It follows NEP 2020, stresses play-based learning, mother-tongue instruction, and three curricular goals areas: health and well-being, effective communicators, and involved learners connected to their environment."),
 ("How do Montessori and NCF-FS 2022 align?", "Both value play and hands-on activity, learning through the senses, the child's own pace, the home language, and observation-based assessment instead of exams. Montessori materials fit well within NCF-FS learning goals."),
 ("How should we assess pre-primary children?", "Use observation, anecdotal notes, checklists, portfolios of drawings and work samples, and conversations. Avoid written tests and ranking. Share progress with parents through descriptive reports."),
 ("What is a typical Montessori preschool daily routine?", "Arrival and greeting -> circle time (prayer, calendar, weather, song) -> 2-3 hour work cycle -> snack -> outdoor play -> story time -> music/art -> dismissal."),
]
for q, a in CONCEPTS:
    add(SYS_TEACHER, q, a, "All", "Montessori - Pedagogy", "Concepts", "teacher_qa")

# ---------------------------------------------------------------- ORIGINAL RHYMES
RHYMES = [
 ("Mango Song", "Pre-KG", "Yellow mango, sweet and round,\nFell from the tree onto the ground.\nI picked it up, I gave a bite,\nYum yum yum, it tastes just right!"),
 ("Little Diya", "LKG", "Little diya, shining bright,\nYou fill our home with golden light.\nOn Diwali night we sing and play,\nDiya, diya, light the way!"),
 ("Wash Your Hands", "Pre-KG", "Soap and water, rub rub rub,\nScrub the germs, scrub scrub scrub.\nFront and back and in between,\nNow my hands are nice and clean!"),
 ("Rain, Rain, Come Today", "LKG", "Pitter patter, drip drop drop,\nRain is falling on the top.\nFrogs go croak and peacocks dance,\nPuddles jump - let's take a chance!"),
 ("My Auto-Rickshaw", "LKG", "Green and yellow, three small wheels,\nBeep beep beep, how fun it feels!\nTake me to school, take me home,\nMy little auto, zoom zoom zoom!"),
 ("Days of the Week", "UKG", "Monday, Tuesday, off we go,\nWednesday, Thursday, learning grows,\nFriday, Saturday, play and run,\nSunday rest - the week is done!"),
 ("Ten Little Laddoos", "UKG", "One, two, three laddoos in a plate,\nFour, five, six - don't make me wait!\nSeven, eight, nine, so round and sweet,\nTen little laddoos - let's all eat!"),
 ("Shapes Around Me", "LKG", "A circle is a roti, round and flat,\nA triangle's a samosa - fancy that!\nA square is my carrom, a rectangle my door,\nShapes, shapes everywhere, let's find more!"),
 ("Good Morning Sun", "Pre-KG", "Good morning, Sun, so warm and bright,\nYou chase away the dark of night.\nI brush my teeth and wash my face,\nReady to start my happy day!"),
 ("Hello Namaste", "Pre-KG", "Fold your hands and say namaste,\nSmile to friends in every way.\nPlease and thank you, sorry too,\nKind words make a friend of you!"),
]
for t, lvl, text in RHYMES:
    add(sys_child(lvl), f"Mam, sing the '{t}' rhyme!", f"Here is '{t}'! Clap along:\n\n{text}\n\nYay! Shall we sing it again with actions?",
        lvl, "Rhymes", t, "child_qa")
    add(SYS_TEACHER, f"Write a short original action rhyme for {lvl} about '{t.lower()}' with actions.",
        f"**{t}**\n\n{text}\n\nActions: act out each line (mime the objects, clap on the rhyming words, march for movement words). "
        "Use it in circle time for 3-4 days before introducing a new rhyme.", lvl, "Rhymes", t, "creative")

# ---------------------------------------------------------------- PUBLIC DOMAIN RHYMES (pre-1929)
PD = [("Twinkle, Twinkle, Little Star", "Twinkle, twinkle, little star,\nHow I wonder what you are!\nUp above the world so high,\nLike a diamond in the sky.\nTwinkle, twinkle, little star,\nHow I wonder what you are!"),
      ("Baa, Baa, Black Sheep", "Baa, baa, black sheep,\nHave you any wool?\nYes sir, yes sir,\nThree bags full.\nOne for the master,\nOne for the dame,\nAnd one for the little boy\nWho lives down the lane."),
      ("Humpty Dumpty", "Humpty Dumpty sat on a wall,\nHumpty Dumpty had a great fall.\nAll the king's horses and all the king's men\nCouldn't put Humpty together again."),
      ("Jack and Jill", "Jack and Jill went up the hill\nTo fetch a pail of water.\nJack fell down and broke his crown,\nAnd Jill came tumbling after.")]
for t, text in PD:
    add(sys_child("Pre-KG"), f"Can you sing {t}?", f"Of course! Let's sing:\n\n{text}\n\nThat was lovely singing!", "Pre-KG", "Rhymes", t, "child_qa")

# ---------------------------------------------------------------- STORIES (original, moral)
STORIES = [
 ("The Thirsty Sparrow", "Chinki the sparrow was very thirsty on a hot summer day. She found a matka with a little water at the bottom. Her beak could not reach it. Chinki thought and thought. She picked up small pebbles, one by one, and dropped them in the matka. Slowly, the water came up! Chinki drank happily.", "Think and try - never give up."),
 ("Raju Shares His Tiffin", "Raju opened his tiffin and saw yummy aloo parathas. His friend Sana had forgotten her lunch box and looked sad. Raju broke his paratha in half and gave it to Sana. Sana smiled. The next day, Sana brought an extra banana for Raju.", "Sharing makes everyone happy."),
 ("The Ant and the Leaf", "A little ant fell into a pond. A kind dove dropped a leaf near her. The ant climbed on the leaf and floated to the shore. Later, when a hunter tried to catch the dove, the ant bit his foot and the dove flew away safely.", "Help others and they will help you."),
 ("Meera's Plant", "Meera planted a seed in a small pot. Every day she gave it water and kept it in the sunlight. One morning, she saw a tiny green leaf! Meera clapped. Her plant grew bigger and bigger.", "Patience and care help things grow."),
 ("The Lost Puppy", "Arjun found a small puppy crying near the gate. He did not touch it but called his mother. Mother gave the puppy water and called the people from the animal shelter. The puppy was taken to a safe place and found a new home.", "Be kind to animals, and ask a grown-up for help."),
 ("Clean Classroom", "After play time, the classroom was full of blocks and crayons. Teacher said, 'Who will help?' Riya, Kabir and Ananya put blocks in the basket and crayons in the box. The room was clean in two minutes!", "When we work together, work becomes easy."),
]
for t, s, moral in STORIES:
    add(sys_child("UKG"), f"Tell me the story '{t}'.", f"**{t}**\n\n{s}\n\n**Moral:** {moral}", "UKG", "Stories", t, "child_qa")
    add(SYS_TEACHER, f"Give 4 comprehension questions for the story '{t}' for UKG.\n\nStory: {s}",
        f"1. Who is the story about?\n2. What problem happened?\n3. What did they do to solve it?\n4. What did you learn? (Moral: {moral})\n\n"
        "Ask orally; accept answers in the child's home language too.", "UKG", "Stories", t, "quiz")

# ---------------------------------------------------------------- WEEKLY LESSON PLANS / WORKSHEETS
THEMES = ["My Family", "Fruits", "Vegetables", "Animals", "Transport", "Colours", "Shapes", "Water", "Seasons",
          "Community Helpers", "My Body", "Festivals of India", "Plants", "Birds", "Good Habits", "My School"]
for lvl in LEVELS:
    for th in THEMES:
        lit = {"Pre-KG": "letter recognition and picture talk", "LKG": "letter sounds and beginning sounds", "UKG": "reading CVC words and simple sentences"}[lvl]
        num = {"Pre-KG": "counting 1-5 with objects", "LKG": "counting 1-20, before/after", "UKG": "number names, addition within 10"}[lvl]
        add(SYS_TEACHER, f"Make a one-week theme plan on '{th}' for {lvl}.",
            f"**Theme: {th} | {lvl} (age {LEVELS[lvl]['age']})**\n\n"
            f"**Mon - Introduction:** Circle time talk about {th.lower()}, show real objects/pictures, new vocabulary with the three-period lesson.\n"
            f"**Tue - Language:** {lit} using {th.lower()} picture cards; original theme rhyme.\n"
            f"**Wed - Numeracy:** {num} using {th.lower()} counters.\n"
            f"**Thu - Art & Sensorial:** craft (colouring, clay, paper tearing) on {th.lower()}; sorting or matching activity.\n"
            f"**Fri - Story & Review:** theme story, role play, show-and-tell, simple oral review.\n\n"
            f"**Practical life all week:** pouring, spooning or sorting linked to the theme.\n"
            f"**Assessment:** observation checklist - can name 5 {th.lower()} words, participates in rhyme, completes activity independently.\n"
            f"**NCF-FS goal link:** effective communication, involved learning connected to the environment.",
            lvl, "Planning", th, "lesson_plan")

for L in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    w = ALPHA[L][0]
    add(SYS_TEACHER, f"Create a worksheet for letter {L} for Pre-KG.",
        f"**Worksheet: Letter {L}{L.lower()}**\n\n1. Trace the big {L} and small {L.lower()} with your finger, then crayon (dotted letters, 3 times each).\n"
        f"2. Colour the pictures that start with {L}: {', '.join(w)}.\n3. Circle the letter {L} in this row: "
        f"{' '.join(random.sample([c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if c != L], 5) + [L, L])}\n"
        f"4. Paste small paper balls inside the letter {L}.\n\nTeacher note: keep the sheet uncluttered with large pictures.",
        "Pre-KG", "English", "Alphabet", "worksheet")

# ---------------------------------------------------------------- write
random.shuffle(data)
with open(f"{OUT}/kids_mam_chat.jsonl", "w", encoding="utf-8") as f:
    for d in data: f.write(json.dumps(d, ensure_ascii=False) + "\n")
with open(f"{OUT}/kids_mam_alpaca.jsonl", "w", encoding="utf-8") as f:
    for d in data:
        m = d["messages"]
        f.write(json.dumps({"instruction": m[1]["content"], "input": "", "output": m[2]["content"],
                            "system": m[0]["content"], **d["meta"]}, ensure_ascii=False) + "\n")
n = len(data); cut = int(n * 0.95)
with open(f"{OUT}/train.jsonl", "w", encoding="utf-8") as f:
    for d in data[:cut]: f.write(json.dumps({"messages": d["messages"]}, ensure_ascii=False) + "\n")
with open(f"{OUT}/eval.jsonl", "w", encoding="utf-8") as f:
    for d in data[cut:]: f.write(json.dumps({"messages": d["messages"]}, ensure_ascii=False) + "\n")

curriculum = {
 "framework": "Original content aligned to NCF-FS 2022 and Montessori pedagogy",
 "levels": {
  "Pre-KG": {"age": LEVELS["Pre-KG"]["age"], "English": ["Letter recognition A-Z", "Picture talk", "Rhymes"], "Maths": ["Counting 1-10", "Basic shapes", "Big/small"],
             "EVS": ["Colours", "My family", "Body parts", "Fruits"], "Montessori": ["Practical life", "Pink Tower", "Knobbed Cylinders", "Colour Tablets Box 1-2"]},
  "LKG": {"age": LEVELS["LKG"]["age"], "English": ["Phonics a-z", "Beginning sounds", "Opposites"], "Maths": ["Numbers 1-50", "Before/after", "Comparison", "Shapes"],
          "Hindi": ["Swar अ-अं", "Numbers 1-10"], "EVS": ["Animals", "Transport", "Vegetables", "Senses"],
          "Montessori": ["Sandpaper letters", "Number rods", "Spindle box", "Red rods", "Metal insets"]},
  "UKG": {"age": LEVELS["UKG"]["age"], "English": ["CVC blending", "Sight words", "Simple sentences", "Rhyming words"],
          "Maths": ["Numbers 1-100", "Number names", "Addition and subtraction within 10", "Time (o'clock)", "Money"],
          "Hindi": ["Vyanjan क-ज्ञ", "Matras", "Two-letter words", "Numbers 11-20"], "EVS": ["Community helpers", "Festivals", "Animal homes", "Seasons", "Safety"],
          "Montessori": ["Moveable alphabet", "Golden beads", "Teen board", "Cards and counters"]}}}
json.dump(curriculum, open(f"{OUT}/curriculum.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

from collections import Counter
print("total", n, "train", cut, "eval", n - cut)
print(Counter(d["meta"]["level"] for d in data))
print(Counter(d["meta"]["subject"] for d in data).most_common())
print(Counter(d["meta"]["task"] for d in data))
