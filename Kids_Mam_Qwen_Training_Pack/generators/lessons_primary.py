"""CBSE Class 1, 2 and 3 lessons (ages 6 to 9). Original content that follows the subjects and topics of the
current NCERT books (Class 1-2: Mridang, Sarangi, Joyful Mathematics; Class 3: Santoor, Veena, Maths Mela,
Our Wondrous World, Khel Yoga, Bansuri). No text is copied from those books.
Malayalam is included for CBSE schools in Kerala that teach it as a language. Imported by gen_lessons.py."""

PRIMARY = ["Class 1", "Class 2", "Class 3"]


def extend_primary(card, lesson, english, hindi, malayalam, maths, evs, activity):
    def L(id, title, icon, rows, tip=""):
        """rows: (front, label, emoji) or (front, label, emoji, speak)"""
        items = []
        for r in rows:
            front, label, emoji = r[0], r[1], r[2]
            speak = r[3] if len(r) > 3 else (f"{front}. {label}" if label else front)
            items.append(card(front, label, emoji, speak=speak))
        return lesson(id, title, icon, items, tip)

    for d in (english, hindi, malayalam, maths, evs, activity):
        for lv in PRIMARY:
            d.setdefault(lv, [])

    # ================================================================== ENGLISH
    english["Class 1"] += [
        L("en1-blends", "Blends", "🔤", [("bl", "black", "⚫"), ("cl", "clock", "🕰️"), ("fl", "flag", "🚩"), ("st", "star", "⭐"), ("sp", "spoon", "🥄"),
                                       ("tr", "tree", "🌳"), ("gr", "grapes", "🍇"), ("dr", "drum", "🥁"), ("sn", "snake", "🐍"), ("sw", "swing", "🛝")],
          "Say both sounds quickly together: b-l, bl, black."),
        L("en1-digraphs", "Two Letters, One Sound", "🗣️", [("sh", "ship", "🚢"), ("ch", "chair", "🪑"), ("th", "thumb", "👍"), ("wh", "whale", "🐋"),
                                                         ("ck", "duck", "🦆"), ("ng", "ring", "💍")]),
        L("en1-naming", "Naming Words", "🏷️", [("Ravi", "a person", "👦"), ("school", "a place", "🏫"), ("cat", "an animal", "🐱"), ("pencil", "a thing", "✏️"),
                                             ("Kochi", "a place", "🏙️"), ("teacher", "a person", "🧑‍🏫"), ("parrot", "a bird", "🦜"), ("bag", "a thing", "🎒")],
          "Naming words name a person, place, animal or thing."),
        L("en1-action", "Action Words", "🏃", [("run", "The boy can run.", "🏃"), ("jump", "The frog can jump.", "🐸"), ("swim", "A fish can swim.", "🐟"),
                                             ("read", "I read a book.", "📖"), ("sing", "We sing a song.", "🎵"), ("draw", "Anu can draw.", "🖍️"),
                                             ("clap", "Clap your hands.", "👏"), ("sleep", "The baby is sleeping.", "😴")]),
        L("en1-rhyme", "Rhyming Words", "🎶", [("cat – hat", "rhyme", "🐱👒"), ("sun – fun", "rhyme", "☀️"), ("bee – tree", "rhyme", "🐝🌳"),
                                             ("cake – lake", "rhyme", "🎂"), ("boat – coat", "rhyme", "⛵🧥"), ("ring – sing", "rhyme", "💍🎵")]),
        L("en1-sentence", "My First Sentences", "✏️", [("I have a red ball.", "", "🔴"), ("The dog is big.", "", "🐶"), ("My mother can cook.", "", "👩‍🍳"),
                                                     ("We play in the park.", "", "🛝"), ("The sun is hot.", "", "☀️")],
          "A sentence starts with a capital letter and ends with a full stop."),
        L("en1-read", "Read and Answer", "📖", [("Mina has a pet hen. The hen is white.", "What colour is the hen?", "🐔"),
                                               ("I go to school by van. My van is yellow.", "How do I go to school?", "🚐"),
                                               ("Raju has five kites. One kite is lost.", "How many kites are left?", "🪁")]),
    ]
    english["Class 2"] += [
        L("en2-pronouns", "He, She, It, They", "👥", [("Ravi", "he", "👦"), ("Mina", "she", "👧"), ("the ball", "it", "⚽"), ("the children", "they", "🧒🧒"),
                                                     ("Amma and I", "we", "👩🧒"), ("my book", "it", "📘")],
          "Use he for a boy or man, she for a girl or woman, it for a thing or animal, they for many."),
        L("en2-isamare", "Is, Am, Are", "🔤", [("I am happy.", "am", "😊"), ("She is tall.", "is", "👧"), ("They are friends.", "are", "👫"),
                                             ("The cat is sleeping.", "is", "🐱"), ("We are in class two.", "are", "🏫"), ("You are kind.", "are", "💛")]),
        L("en2-hashave", "Has and Have", "🎒", [("I have a pen.", "have", "🖊️"), ("Anu has a doll.", "has", "🪆"), ("They have a dog.", "have", "🐶"),
                                              ("He has two cars.", "has", "🚗🚗"), ("We have a garden.", "have", "🌻")]),
        L("en2-plurals", "One and Many", "🔢", [("bat → bats", "add s", "🦇"), ("bus → buses", "add es", "🚌"), ("box → boxes", "add es", "📦"),
                                              ("baby → babies", "y becomes ies", "👶"), ("man → men", "special word", "👨"), ("tooth → teeth", "special word", "🦷"),
                                              ("foot → feet", "special word", "🦶"), ("leaf → leaves", "f becomes ves", "🍃")]),
        L("en2-gender", "Boy Words, Girl Words", "👫", [("boy – girl", "", "👦👧"), ("king – queen", "", "🤴👸"), ("father – mother", "", "👨👩"),
                                                       ("uncle – aunt", "", "👨👩"), ("lion – lioness", "", "🦁"), ("brother – sister", "", "👦👧")]),
        L("en2-describing", "Describing Words", "🌈", [("tall", "a tall giraffe", "🦒"), ("soft", "a soft kitten", "🐱"), ("sweet", "a sweet mango", "🥭"),
                                                      ("noisy", "a noisy crow", "🐦‍⬛"), ("cold", "cold ice cream", "🍦"), ("round", "a round ball", "⚽"),
                                                      ("brave", "a brave firefighter", "🧑‍🚒"), ("tiny", "a tiny ant", "🐜")]),
        L("en2-punctuation", "Capital Letters and Marks", "❗", [("I like dosa.", "full stop .", "🥞"), ("Where is my bag?", "question mark ?", "🎒"),
                                                               ("What a big cake!", "exclamation mark !", "🎂"), ("Meena lives in Kochi.", "capital letters for names", "🏙️")]),
        L("en2-read", "Read and Answer", "📖", [("Arun planted a seed. He watered it every day. Soon a small plant came out.", "What did Arun plant?", "🌱"),
                                               ("The bus stopped. The children got down and ran to the park. They played on the swings.", "Where did the children run?", "🛝"),
                                               ("Grandma made payasam. It was sweet. Everyone asked for more.", "What did Grandma make?", "🍮")]),
    ]
    english["Class 3"] += [
        L("en3-nouns", "Common and Proper Nouns", "🏷️", [("girl", "Meera", "👧"), ("city", "Kochi", "🏙️"), ("river", "Ganga", "🏞️"), ("day", "Monday", "📅"),
                                                         ("month", "June", "🗓️"), ("country", "India", "🇮🇳")],
          "A proper noun is the special name of one person, place or thing. It always starts with a capital letter."),
        L("en3-past", "Then and Now (Past Tense)", "⏪", [("walk → walked", "", "🚶"), ("play → played", "", "⚽"), ("jump → jumped", "", "🤸"),
                                                         ("go → went", "", "🚌"), ("eat → ate", "", "🍽️"), ("see → saw", "", "👀"), ("run → ran", "", "🏃"),
                                                         ("sing → sang", "", "🎵"), ("write → wrote", "", "✍️"), ("come → came", "", "🚶")],
          "Many verbs add -ed for the past. Some change in a special way."),
        L("en3-compare", "Tall, Taller, Tallest", "📏", [("tall – taller – tallest", "", "🦒"), ("big – bigger – biggest", "", "🐘"),
                                                         ("small – smaller – smallest", "", "🐜"), ("fast – faster – fastest", "", "🐆"),
                                                         ("happy – happier – happiest", "", "😊"), ("good – better – best", "", "⭐")]),
        L("en3-joining", "Joining Words", "🔗", [("and", "I like apples and bananas.", "🍎🍌"), ("but", "It is raining, but I am happy.", "🌧️"),
                                                ("or", "Do you want tea or milk?", "🥛"), ("because", "I wore a coat because it was cold.", "🧥")]),
        L("en3-synonyms", "Words That Mean the Same", "🟰", [("big", "large", "🐘"), ("small", "little", "🐭"), ("happy", "glad", "😊"), ("fast", "quick", "🐇"),
                                                            ("begin", "start", "🏁"), ("shut", "close", "🚪"), ("speak", "talk", "🗣️"), ("shout", "yell", "📢")]),
        L("en3-antonyms", "Opposite Words", "↔️", [("early", "late", "⏰"), ("strong", "weak", "💪"), ("rich", "poor", "💰"), ("sharp", "blunt", "🔪"),
                                                  ("brave", "afraid", "🦁"), ("remember", "forget", "🧠"), ("push", "pull", "🚪"), ("arrive", "leave", "🚉")]),
        L("en3-prepositions", "Where Is It?", "📍", [("above", "The bird is above the tree.", "🐦🌳"), ("below", "The fish swims below the boat.", "🐟⛵"),
                                                    ("beside", "The cat sits beside the dog.", "🐱🐶"), ("inside", "The toys are inside the box.", "🧸📦"),
                                                    ("behind", "The moon is behind the clouds.", "🌙☁️"), ("across", "The bridge goes across the river.", "🌉")]),
        L("en3-read", "Read and Answer", "📖", [
            ("Every morning, Asha feeds the birds on her balcony. Sparrows and mynas come first. One day a parrot came too. Asha gave it a guava.", "What did Asha give the parrot?", "🦜"),
            ("Kiran's school had a cleanliness drive. The children picked up plastic and put it in the dry-waste bin. The playground looked new.", "Where did they put the plastic?", "🗑️"),
            ("Grandpa showed Leela how to make a paper boat. She floated it in the rainwater. It sailed all the way to the gate.", "Who taught Leela to make a paper boat?", "⛵")]),
    ]

    # ================================================================== HINDI
    hindi["Class 1"] += [
        L("hi1-matra", "मात्राओं वाले शब्द", "✍️", [("नाव", "ा", "⛵"), ("दिन", "ि", "☀️"), ("खीर", "ी", "🍮"), ("गुड़", "ु", "🟤"), ("फूल", "ू", "🌸"), ("सेब", "े", "🍎")]),
        L("hi1-animals", "जानवर", "🐘", [("गाय", "cow", "🐄"), ("कुत्ता", "dog", "🐶"), ("बिल्ली", "cat", "🐱"), ("हाथी", "elephant", "🐘"), ("शेर", "lion", "🦁"),
                                        ("बंदर", "monkey", "🐒"), ("तोता", "parrot", "🦜"), ("मछली", "fish", "🐟")]),
        L("hi1-days", "सप्ताह के दिन", "📅", [("सोमवार", "Monday", ""), ("मंगलवार", "Tuesday", ""), ("बुधवार", "Wednesday", ""), ("गुरुवार", "Thursday", ""),
                                             ("शुक्रवार", "Friday", ""), ("शनिवार", "Saturday", ""), ("रविवार", "Sunday", "")]),
        L("hi1-sentences", "छोटे वाक्य", "✏️", [("मेरा नाम रिया है।", "My name is Riya.", "👧"), ("यह मेरी माँ है।", "This is my mother.", "👩"),
                                               ("गाय घास खाती है।", "The cow eats grass.", "🐄"), ("आज बारिश हो रही है।", "It is raining today.", "🌧️")]),
    ]
    hindi["Class 2"] += [
        L("hi2-matra", "मात्राएँ: े ै ो ौ ं ँ", "✍️", [("बेर", "े", "🫐"), ("पैसा", "ै", "🪙"), ("मोर", "ो", "🦚"), ("कौआ", "ौ", "🐦‍⬛"), ("पतंग", "ं", "🪁"), ("चाँद", "ँ", "🌙")]),
        L("hi2-vilom", "विलोम शब्द", "↔️", [("दिन – रात", "day – night", "🌞🌙"), ("बड़ा – छोटा", "big – small", "🐘🐜"), ("ऊपर – नीचे", "up – down", "⬆️⬇️"),
                                           ("सुबह – शाम", "morning – evening", "🌅🌇"), ("अंदर – बाहर", "inside – outside", "🏠"), ("गरम – ठंडा", "hot – cold", "🔥🧊"),
                                           ("आना – जाना", "come – go", "🚶"), ("सच – झूठ", "true – false", "✅❌")]),
        L("hi2-ling", "लिंग: लड़का–लड़की", "👫", [("लड़का – लड़की", "boy – girl", "👦👧"), ("राजा – रानी", "king – queen", "🤴👸"), ("शेर – शेरनी", "lion – lioness", "🦁"),
                                                 ("घोड़ा – घोड़ी", "horse", "🐎"), ("दादा – दादी", "grandfather – grandmother", "👴👵"), ("मामा – मामी", "uncle – aunt", "👨👩")]),
        L("hi2-vachan", "वचन: एक–अनेक", "🔢", [("लड़का – लड़के", "", "👦"), ("केला – केले", "", "🍌"), ("किताब – किताबें", "", "📚"), ("कुर्सी – कुर्सियाँ", "", "🪑"),
                                               ("चिड़िया – चिड़ियाँ", "", "🐦"), ("बात – बातें", "", "💬")]),
        L("hi2-ginti", "गिनती 21–30", "🔢", [(str(n), w, "", w) for n, w in zip(range(21, 31), ["इक्कीस", "बाईस", "तेईस", "चौबीस", "पच्चीस", "छब्बीस", "सत्ताईस", "अट्ठाईस", "उनतीस", "तीस"])]),
    ]
    hindi["Class 3"] += [
        L("hi3-sangya", "संज्ञा", "🏷️", [("राम", "व्यक्ति का नाम (person)", "👦"), ("दिल्ली", "स्थान का नाम (place)", "🏙️"), ("किताब", "वस्तु का नाम (thing)", "📘"),
                                        ("गाय", "प्राणी का नाम (animal)", "🐄"), ("गंगा", "नदी का नाम (river)", "🏞️")],
          "किसी व्यक्ति, स्थान, वस्तु या प्राणी के नाम को संज्ञा कहते हैं।"),
        L("hi3-sarvanam", "सर्वनाम", "👥", [("मैं", "I", "🙋"), ("तुम", "you", "👉"), ("वह", "he / she", "🧑"), ("हम", "we", "👫"), ("वे", "they", "👨‍👩‍👧"), ("आप", "you (respect)", "🙏")]),
        L("hi3-kriya", "क्रिया", "🏃", [("खाना", "to eat", "🍽️"), ("पीना", "to drink", "🥛"), ("पढ़ना", "to read", "📖"), ("लिखना", "to write", "✍️"),
                                       ("खेलना", "to play", "⚽"), ("सोना", "to sleep", "😴"), ("दौड़ना", "to run", "🏃"), ("गाना", "to sing", "🎵")]),
        L("hi3-visheshan", "विशेषण", "🌈", [("लाल फूल", "red flower", "🌹"), ("मीठा आम", "sweet mango", "🥭"), ("बड़ा घर", "big house", "🏠"),
                                            ("छोटी चिड़िया", "small bird", "🐦"), ("ठंडा पानी", "cold water", "🧊"), ("सुंदर बाग", "beautiful garden", "🌻")]),
        L("hi3-paryay", "पर्यायवाची शब्द", "🟰", [("पानी", "जल", "💧"), ("सूरज", "सूर्य", "☀️"), ("घर", "मकान", "🏠"), ("फूल", "पुष्प", "🌸"),
                                                 ("आकाश", "आसमान", "🌤️"), ("माँ", "माता", "👩")]),
        L("hi3-padho", "पढ़ो और बताओ", "📖", [("सोनू के पास एक लाल साइकिल है। वह रोज़ स्कूल साइकिल से जाता है।", "सोनू स्कूल कैसे जाता है?", "🚲"),
                                              ("बगीचे में बहुत से फूल खिले हैं। तितलियाँ फूलों पर बैठी हैं।", "तितलियाँ कहाँ बैठी हैं?", "🦋")]),
    ]

    # ================================================================== MALAYALAM (CBSE schools in Kerala)
    malayalam["Class 1"] += [
        L("ml1-words", "ചിഹ്നമുള്ള വാക്കുകൾ – Words with signs", "✍️", [("പൂവ്", "flower", "🌸"), ("കിളി", "bird", "🐦"), ("മീൻ", "fish", "🐟"),
                                                                       ("കുട", "umbrella", "☂️"), ("പാല്", "milk", "🥛"), ("വീട്", "house", "🏠")]),
        L("ml1-sentences", "ചെറിയ വാക്യങ്ങൾ – Sentences", "✏️", [("ഇത് എന്റെ വീട്.", "This is my house.", "🏠"), ("പൂച്ച പാൽ കുടിക്കുന്നു.", "The cat drinks milk.", "🐱"),
                                                              ("ഞാൻ കളിക്കുന്നു.", "I am playing.", "⚽"), ("ആകാശം നീലയാണ്.", "The sky is blue.", "🌤️")]),
    ]
    malayalam["Class 2"] += [
        L("ml2-opposites", "വിപരീതപദങ്ങൾ – Opposites", "↔️", [("വലുത് – ചെറുത്", "big – small", "🐘🐜"), ("ചൂട് – തണുപ്പ്", "hot – cold", "🔥🧊"),
                                                              ("പകൽ – രാത്രി", "day – night", "🌞🌙"), ("മുകളിൽ – താഴെ", "up – down", "⬆️⬇️"),
                                                              ("അകത്ത് – പുറത്ത്", "inside – outside", "🏠"), ("സന്തോഷം – സങ്കടം", "happy – sad", "😀😢")]),
        L("ml2-gender", "ആൺ – പെൺ – Boy and girl words", "👫", [("അച്ഛൻ – അമ്മ", "father – mother", "👨👩"), ("ആൺകുട്ടി – പെൺകുട്ടി", "boy – girl", "👦👧"),
                                                               ("രാജാവ് – രാജ്ഞി", "king – queen", "🤴👸"), ("മുത്തച്ഛൻ – മുത്തശ്ശി", "grandfather – grandmother", "👴👵"),
                                                               ("ചേട്ടൻ – ചേച്ചി", "elder brother – elder sister", "👦👧")]),
    ]
    malayalam["Class 3"] += [
        L("ml3-grammar", "നാമം, ക്രിയ, വിശേഷണം – Noun, verb, adjective", "🏷️", [("മരം", "നാമം (noun): tree", "🌳"), ("കുട്ടി", "നാമം (noun): child", "🧒"),
                                                                                 ("ഓടുന്നു", "ക്രിയ (verb): runs", "🏃"), ("എഴുതുന്നു", "ക്രിയ (verb): writes", "✍️"),
                                                                                 ("ചുവന്ന പൂവ്", "വിശേഷണം (adjective): red flower", "🌹"), ("വലിയ ആന", "വിശേഷണം (adjective): big elephant", "🐘")]),
        L("ml3-synonyms", "പര്യായപദങ്ങൾ – Synonyms", "🟰", [("സൂര്യൻ", "ആദിത്യൻ", "☀️"), ("ആന", "ഗജം", "🐘"), ("വെള്ളം", "ജലം", "💧"),
                                                            ("മരം", "വൃക്ഷം", "🌳"), ("പൂവ്", "പുഷ്പം", "🌸")]),
        L("ml3-districts", "കേരളത്തിലെ ജില്ലകൾ – Districts of Kerala", "🗺️", [(d, en, "📍") for d, en in [
            ("തിരുവനന്തപുരം", "Thiruvananthapuram"), ("കൊല്ലം", "Kollam"), ("പത്തനംതിട്ട", "Pathanamthitta"), ("ആലപ്പുഴ", "Alappuzha"),
            ("കോട്ടയം", "Kottayam"), ("ഇടുക്കി", "Idukki"), ("എറണാകുളം", "Ernakulam"), ("തൃശ്ശൂർ", "Thrissur"), ("പാലക്കാട്", "Palakkad"),
            ("മലപ്പുറം", "Malappuram"), ("കോഴിക്കോട്", "Kozhikode"), ("വയനാട്", "Wayanad"), ("കണ്ണൂർ", "Kannur"), ("കാസർകോട്", "Kasaragod")]],
          "Kerala has 14 districts, from Thiruvananthapuram in the south to Kasaragod in the north."),
    ]

    # ================================================================== MATHS
    def sums(pairs, op):
        rows = []
        for a, b in pairs:
            r = a + b if op == "+" else a - b
            rows.append((f"{a} {op} {b} = {r}", "", "", f"{a} {'plus' if op == '+' else 'minus'} {b} is {r}"))
        return rows

    maths["Class 1"] += [
        L("ma1-place", "Tens and Ones", "🧮", [(f"{n}", f"{n // 10} tens {n % 10} ones", "🟦" * (n // 10) + "▫️" * (n % 10)) for n in [14, 23, 37, 45, 52, 68, 76, 91]],
          "Bundle 10 sticks to make a ten. Count bundles, then single sticks."),
        L("ma1-add20", "Addition up to 20", "➕", sums([(8, 5), (9, 6), (7, 7), (6, 8), (10, 9), (12, 5), (11, 7), (13, 4)], "+"),
          "Start from the bigger number and count on."),
        L("ma1-sub20", "Subtraction up to 20", "➖", sums([(15, 6), (12, 4), (18, 9), (14, 7), (20, 5), (17, 8), (11, 3), (16, 10)], "-")),
        L("ma1-3d", "Solid Shapes", "🧊", [("Cube", "like a dice", "🎲"), ("Cuboid", "like a box", "📦"), ("Sphere", "like a ball", "⚽"),
                                           ("Cone", "like an ice cream cone", "🍦"), ("Cylinder", "like a tin", "🥫")]),
        L("ma1-measure", "Measuring with Hands and Steps", "📏", [("hand span", "measure a table", "🖐️"), ("steps", "measure a room", "👣"),
                                                                ("longer", "the train is longer than the car", "🚆"), ("shorter", "the pencil is shorter than the ruler", "✏️"),
                                                                ("heavier", "a watermelon is heavier than a lemon", "🍉"), ("lighter", "a balloon is lighter than a ball", "🎈")]),
        L("ma1-money", "Coins and Notes", "💰", [("₹1 + ₹1 = ₹2", "", "🪙"), ("₹2 + ₹5 = ₹7", "", "🪙"), ("₹5 + ₹5 = ₹10", "", "🪙"), ("₹10 + ₹10 = ₹20", "", "💵"),
                                                ("₹20 + ₹10 = ₹30", "", "💵"), ("₹50 + ₹50 = ₹100", "", "💵")]),
        L("ma1-tally", "Counting with Tally Marks", "📊", [("|||", "3", ""), ("||||", "4", ""), ("𝍸", "5 (four lines and one across)", ""), ("𝍸 ||", "7", ""), ("𝍸 𝍸", "10", "")]),
        L("ma1-time", "Parts of the Day", "🌞", [("Morning", "we brush and go to school", "🌅"), ("Afternoon", "we have lunch", "🌞"),
                                                ("Evening", "we play outside", "🌇"), ("Night", "we sleep", "🌙")]),
    ]
    maths["Class 2"] += [
        L("ma2-hto", "Hundreds, Tens and Ones", "🧮", [(f"{n}", f"{n // 100} hundreds {(n // 10) % 10} tens {n % 10} ones", "", f"{n} is {n // 100} hundreds, {(n // 10) % 10} tens and {n % 10} ones")
                                                        for n in [125, 248, 306, 471, 590, 734, 862, 999]]),
        L("ma2-addcarry", "Adding with Carrying", "➕", sums([(27, 15), (38, 24), (46, 37), (59, 26), (65, 28), (17, 45)], "+"),
          "Add the ones first. If they make 10 or more, carry 1 ten to the tens."),
        L("ma2-subborrow", "Subtracting with Borrowing", "➖", sums([(42, 17), (53, 28), (60, 34), (71, 46), (85, 59), (94, 37)], "-"),
          "If the ones on top are smaller, borrow 1 ten (10 ones) from the tens."),
        L("ma2-mult", "Multiplication Is Repeated Adding", "✖️", [(f"{a} × {b} = {a * b}", f"{' + '.join([str(b)] * a)}", "🍎" * min(a * b, 12), f"{a} times {b} is {a * b}")
                                                                    for a, b in [(2, 3), (3, 4), (4, 2), (5, 3), (2, 5), (3, 3), (4, 5), (10, 2)]]),
        L("ma2-tables", "Tables of 2, 3, 4, 5 and 10", "🔢", [(f"{t} × {n} = {t * n}", "", "", f"{t} times {n} is {t * n}") for t in (2, 3, 4, 5, 10) for n in (3, 6, 9)]),
        L("ma2-share", "Sharing Equally", "🍬", [("12 sweets, 3 children", "4 each", "🍬"), ("10 pencils, 2 friends", "5 each", "✏️"),
                                                 ("8 laddoos, 4 plates", "2 on each", "🟠"), ("15 marbles, 5 bags", "3 in each", "🔵")]),
        L("ma2-measure", "Centimetre, Metre, Kilogram, Litre", "📐", [("cm", "length of a pencil", "✏️"), ("m", "length of a room", "🏠"),
                                                                     ("kg", "weight of rice", "🍚"), ("litre", "milk in a bottle", "🥛")]),
        L("ma2-clock", "Quarter Past, Half Past, Quarter To", "🕒", [("3:15", "quarter past 3", "🕒"), ("3:30", "half past 3", "🕞"), ("3:45", "quarter to 4", "🕓"),
                                                                    ("7:15", "quarter past 7", "🕖"), ("7:30", "half past 7", "🕢"), ("7:45", "quarter to 8", "🕗")]),
        L("ma2-calendar", "Calendar", "🗓️", [("7", "days in a week", "📅"), ("12", "months in a year", "🗓️"), ("31", "days in January", "❄️"),
                                             ("28 or 29", "days in February", "💝"), ("30", "days in June", "🌧️"), ("365", "days in a year", "🌍")]),
        L("ma2-evenodd", "Even and Odd", "🔢", [("2, 4, 6, 8", "even: make pairs", ""), ("1, 3, 5, 7", "odd: one is left over", ""), ("10", "even", ""),
                                                ("15", "odd", ""), ("22", "even", ""), ("37", "odd", "")]),
    ]
    maths["Class 3"] += [
        L("ma3-4digit", "Numbers up to 9999", "🔢", [(f"{n}", f"{n // 1000} thousands {(n // 100) % 10} hundreds {(n // 10) % 10} tens {n % 10} ones", "",
                                                      f"{n}: {n // 1000} thousands, {(n // 100) % 10} hundreds, {(n // 10) % 10} tens and {n % 10} ones")
                                                     for n in [1250, 3408, 5076, 6999, 8125, 9999]]),
        L("ma3-addsub", "Adding and Subtracting Big Numbers", "➕", sums([(345, 278), (506, 189), (623, 247)], "+") + sums([(800, 356), (712, 285), (930, 467)], "-")),
        L("ma3-tables", "Tables of 6 to 10", "🔢", [(f"{t} × {n} = {t * n}", "", "", f"{t} times {n} is {t * n}") for t in (6, 7, 8, 9) for n in (4, 7, 8)]),
        L("ma3-mult", "Multiplying by One Digit", "✖️", [(f"{a} × {b} = {a * b}", "", "", f"{a} times {b} is {a * b}") for a, b in [(23, 3), (14, 5), (32, 4), (41, 6), (25, 4), (18, 3)]],
          "Multiply the ones, then the tens; carry when needed."),
        L("ma3-div", "Division Facts", "➗", [(f"{a} ÷ {b} = {a // b}", "", "", f"{a} divided by {b} is {a // b}") for a, b in [(24, 4), (35, 5), (42, 6), (56, 7), (72, 8), (81, 9)]],
          "Division is the opposite of multiplication: 6 × 4 = 24, so 24 ÷ 4 = 6."),
        L("ma3-fractions", "Half, Quarter, Three-Quarters", "🍕", [("½", "one half", "🌓"), ("¼", "one quarter", "🍕"), ("¾", "three quarters", "🍕🍕🍕"),
                                                                  ("⅓", "one third", "🥮"), ("½ of 10", "5", "🍬"), ("¼ of 8", "2", "🍪")]),
        L("ma3-units", "Bigger and Smaller Units", "📐", [("1 m", "100 cm", "📏"), ("1 kg", "1000 g", "⚖️"), ("1 litre", "1000 mL", "🥛"), ("1 hour", "60 minutes", "⏰"),
                                                          ("1 minute", "60 seconds", "⏱️"), ("1 week", "7 days", "📅")]),
        L("ma3-time", "Telling Time to 5 Minutes", "🕐", [("8:05", "five past eight", "🕗"), ("8:20", "twenty past eight", "🕗"), ("8:35", "twenty-five to nine", "🕣"),
                                                         ("8:50", "ten to nine", "🕘"), ("7 a.m.", "morning", "🌅"), ("7 p.m.", "evening", "🌇")]),
        L("ma3-shapes", "Sides, Corners and Symmetry", "🔷", [("Triangle", "3 sides, 3 corners", "🔺"), ("Square", "4 equal sides, 4 corners", "🟥"),
                                                              ("Rectangle", "4 sides, 4 corners", "▬"), ("Circle", "no corners", "⚪"),
                                                              ("Symmetry", "both halves match, like a butterfly", "🦋")]),
        L("ma3-pictograph", "Reading a Pictograph", "📊", [("🍎🍎🍎", "3 children like apples", ""), ("🍌🍌🍌🍌🍌", "5 children like bananas", ""),
                                                           ("🥭🥭🥭🥭🥭🥭", "6 children like mangoes", ""), ("most liked", "mango", "🥭"), ("least liked", "apple", "🍎")]),
    ]

    # ================================================================== EVS / The World Around Us
    evs["Class 1"] += [
        L("evs1-clean", "Keeping Clean", "🧼", [("Bath every day", "", "🛁"), ("Brush twice", "", "🪥"), ("Cut your nails", "", "💅"), ("Comb your hair", "", "💇"),
                                               ("Wash hands before eating", "", "🧼"), ("Wear clean clothes", "", "👕")]),
        L("evs1-meals", "Our Meals", "🍽️", [("Breakfast", "in the morning: idli, dosa, puttu", "🥞"), ("Lunch", "at noon: rice, sambar, vegetables", "🍛"),
                                           ("Snack", "in the evening: fruit, banana chips", "🍌"), ("Dinner", "at night: chapati, curry", "🫓")]),
        L("evs1-houses", "Different Houses", "🏠", [("Hut", "made of mud and leaves", "🛖"), ("Flat", "many homes in one building", "🏢"),
                                                    ("Houseboat", "a home on water, in Kerala", "🛶"), ("Igloo", "made of ice", "🧊"), ("Tent", "can be moved", "⛺")]),
        L("evs1-plants", "Kinds of Plants", "🌿", [("Tree", "big and strong: mango tree", "🌳"), ("Shrub", "smaller, many stems: hibiscus", "🌺"),
                                                   ("Herb", "small and soft: tulsi", "🌿"), ("Climber", "climbs up: money plant", "🪴"), ("Creeper", "grows on the ground: pumpkin", "🎃")]),
        L("evs1-animals", "Pet, Farm and Wild Animals", "🐾", [("Pet", "dog, cat, parrot", "🐶"), ("Farm", "cow, goat, hen", "🐄"), ("Wild", "tiger, elephant, deer", "🐯"),
                                                               ("Water", "fish, turtle, crab", "🐢")]),
    ]
    evs["Class 2"] += [
        L("evs2-animalfood", "What Animals Eat", "🦁", [("Herbivore", "eats plants: cow, deer, elephant", "🐄"), ("Carnivore", "eats other animals: lion, tiger", "🦁"),
                                                       ("Omnivore", "eats both: bear, crow, people", "🐻")]),
        L("evs2-water", "Where Water Comes From", "💧", [("Rain", "", "🌧️"), ("River", "", "🏞️"), ("Well", "", "🪣"), ("Pond and lake", "", "🦆"), ("Tap", "", "🚰"),
                                                        ("Save water", "close the tap while brushing", "🚱")]),
        L("evs2-air", "Air Around Us", "🌬️", [("Wind moves windmills", "", "🌬️"), ("Air fills tyres", "", "🛞"), ("Air dries clothes", "", "👕"),
                                             ("Plants give fresh air", "", "🌳"), ("Smoke makes air dirty", "", "🏭")]),
        L("evs2-transport", "Land, Water and Air Travel", "🚆", [("Land", "bus, train, auto-rickshaw", "🚌"), ("Water", "boat, ship, ferry", "⛴️"),
                                                                ("Air", "aeroplane, helicopter", "✈️"), ("Metro", "a fast train in big cities like Kochi", "🚇")]),
        L("evs2-national-days", "National Days", "🇮🇳", [("26 January", "Republic Day", "🇮🇳"), ("15 August", "Independence Day", "🇮🇳"),
                                                         ("2 October", "Gandhi Jayanti", "👓"), ("14 November", "Children's Day", "🧒"), ("5 September", "Teachers' Day", "🧑‍🏫")]),
        L("evs2-earth", "Land, Water and Sky", "🌍", [("Mountain", "very high land", "⛰️"), ("River", "flowing water", "🏞️"), ("Sea", "big salty water", "🌊"),
                                                      ("Desert", "dry, sandy land", "🏜️"), ("Forest", "many trees", "🌲"), ("Sky", "sun, moon, clouds, stars", "🌤️")]),
    ]
    evs["Class 3"] += [
        L("evs3-plantparts", "What Each Plant Part Does", "🌱", [("Root", "takes water from the soil", "🟫"), ("Stem", "carries water up the plant", "🌿"),
                                                                ("Leaf", "makes food using sunlight", "🍃"), ("Flower", "turns into fruit", "🌸"), ("Seed", "grows into a new plant", "🌰")]),
        L("evs3-seed", "From Seed to Plant", "🌱", [("Seed", "soak it in water", "🌰"), ("Sprout", "a tiny root and shoot come out", "🌱"),
                                                    ("Seedling", "the first leaves open", "🌿"), ("Plant", "grows bigger with sun and water", "🪴")],
          "Grow a moong or rajma seed in a wet cloth and watch it every day."),
        L("evs3-foodgroups", "Food That Helps Us", "🥗", [("Energy food", "rice, wheat, banana", "🍚"), ("Body-building food", "dal, milk, eggs, fish", "🥛"),
                                                         ("Protective food", "fruits and vegetables", "🥦"), ("Water", "drink 6 to 8 glasses", "💧")]),
        L("evs3-waste", "Taking Care of Waste", "♻️", [("Wet waste", "vegetable peels, leftover food: green bin", "🟩"), ("Dry waste", "paper, plastic, glass: blue bin", "🟦"),
                                                      ("Reduce", "use less", "📉"), ("Reuse", "use again: jar as a pencil holder", "🫙"), ("Recycle", "make new things from old", "♻️"),
                                                      ("Compost", "wet waste becomes manure for plants", "🪱")]),
        L("evs3-materials", "Things Are Made of", "🧱", [("Wood", "table, chair", "🪵"), ("Metal", "spoon, vessel", "🥄"), ("Plastic", "bucket, bottle", "🪣"),
                                                        ("Glass", "window, tumbler", "🪟"), ("Cloth", "shirt, bag", "👕"), ("Clay", "pot, diya", "🏺")]),
        L("evs3-directions", "Directions", "🧭", [("East", "the sun rises here", "🌅"), ("West", "the sun sets here", "🌇"), ("North", "on your left when you face east", "⬆️"),
                                                  ("South", "on your right when you face east", "⬇️"), ("Map", "a drawing of a place from above", "🗺️")]),
        L("evs3-health", "Staying Healthy and Happy", "💪", [("Exercise", "play outside every day", "🏃"), ("Sleep", "9 to 11 hours", "😴"),
                                                            ("Clean water", "drink boiled or filtered water", "💧"), ("Feelings", "talk to someone you trust", "💛"),
                                                            ("First aid", "wash a small cut and cover it", "🩹")]),
        L("evs3-family", "My Family and Neighbourhood", "👨‍👩‍👧‍👦", [("Family tree", "grandparents, parents, children", "🌳"), ("Neighbours", "people who live near us", "🏘️"),
                                                                ("Market", "where we buy things", "🛒"), ("Post office", "sends letters and parcels", "📮"),
                                                                ("Health centre", "where we get treated", "🏥")]),
    ]

    # ================================================================== ACTIVITIES (Khel Yoga, Bansuri, values)
    activity["Class 1"] += [
        L("ac1-yoga", "Easy Yoga", "🧘", [("Tadasana", "mountain pose: stand tall", "🏔️"), ("Vrikshasana", "tree pose: stand on one leg", "🌳"),
                                          ("Titli asana", "butterfly pose: flap your knees", "🦋"), ("Deep breathing", "breathe in slowly, breathe out slowly", "🌬️")],
          "Do yoga on an empty stomach, on a mat, and never force a pose."),
        L("ac1-games", "Traditional Games", "🎯", [("Hopscotch (stapu)", "hop through the boxes", "🦘"), ("Kho-kho", "a chasing team game", "🏃"),
                                                   ("Lagori (seven stones)", "knock down the stones, then rebuild", "🪨"), ("Skipping", "jump over the rope", "🪢")]),
    ]
    activity["Class 2"] += [
        L("ac2-art", "Art and Colours", "🎨", [("Red + Yellow", "orange", "🟠"), ("Blue + Yellow", "green", "🟢"), ("Red + Blue", "purple", "🟣"),
                                               ("Warli art", "people drawn with circles and triangles", "🖌️"), ("Pookalam", "a flower carpet for Onam", "🌼")]),
        L("ac2-music", "Indian Instruments", "🎵", [("Tabla", "a pair of drums", "🥁"), ("Bansuri", "a bamboo flute", "🪈"), ("Veena", "a string instrument", "🪕"),
                                                    ("Chenda", "a Kerala temple drum", "🥁"), ("Harmonium", "keys and air", "🎹")]),
    ]
    activity["Class 3"] += [
        L("ac3-yoga", "Yoga and Fitness", "🧘", [("Tadasana", "stand tall like a mountain", "🏔️"), ("Vrikshasana", "balance like a tree", "🌳"),
                                                 ("Bhujangasana", "cobra pose: lift your chest", "🐍"), ("Shavasana", "lie still and relax", "😌"),
                                                 ("Warm up", "jog on the spot before games", "🏃")]),
        L("ac3-values", "Good Values", "💛", [("Honesty", "always tell the truth", "🤝"), ("Kindness", "help someone every day", "💛"),
                                              ("Teamwork", "we win together", "👫"), ("Respect", "listen to elders and friends", "🙏"),
                                              ("Caring for nature", "save water, plant trees", "🌱")]),
    ]
