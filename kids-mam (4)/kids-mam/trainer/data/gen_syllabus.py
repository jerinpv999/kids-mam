"""Write the full Pre-KG / LKG / UKG syllabus (standard CBSE-school + Kerala preschool topics, NCF-FS 2022 domains).

    python3 trainer/data/gen_syllabus.py backend/internal/syllabus/curriculum.json docs/SYLLABUS.md
"""
import json
import sys

out_json = sys.argv[1] if len(sys.argv) > 1 else "curriculum.json"
out_md = sys.argv[2] if len(sys.argv) > 2 else None

SYLLABUS = {
    "Pre-KG": {
        "age": "2.5 to 3.5 years",
        "English": ["Listening and speaking: name, family, simple instructions", "Pre-writing strokes: standing, sleeping, slanting lines, curves, circles",
                    "Letter recognition A–Z (picture words)", "Big and small letters (A–M)", "Words around me", "Rhymes and picture talk"],
        "Maths": ["Counting 1–10 with objects", "Basic shapes: circle, square, triangle, rectangle, oval", "Big/small, tall/short",
                  "Sorting and matching by colour, shape, size", "Simple patterns", "Positions: top/bottom, in/out, up/down"],
        "Hindi": ["स्वर अ–ऊ (pehchaan)", "Listening to Hindi rhymes"],
        "Malayalam": ["സ്വരങ്ങൾ അ–ഊ (recognition)", "നിറങ്ങൾ – colour words", "Malayalam rhymes and stories"],
        "EVS": ["Colours", "My body", "My family", "My school", "Day and night", "My toys", "Fruits (intro)"],
        "Montessori": ["Practical life: pouring, spooning, rolling a mat", "Pink Tower, Brown Stair, Knobbed Cylinders", "Colour Tablets Box 1–2"],
        "Physical": ["Move like animals", "Running, jumping, climbing", "Fine motor: tearing, playdough, threading big beads"],
        "Art & Music": ["Finger painting, colouring", "Action songs", "Clapping to music"],
        "Feelings & Values": ["Naming feelings: happy, sad, angry, scared", "Sharing and taking turns", "Greeting: namaste, please, thank you"],
        "Stories": ["Picture stories: colours, animals, good habits", "Malayalam story: കുഞ്ഞിപ്പൂച്ച", "Kerala story: Lalu the Little Elephant", "Action song: Hop Like a Frog"],
    },
    "LKG": {
        "age": "3.5 to 4.5 years",
        "English": ["Phonics: letter sounds a–z", "Vowels and consonants", "Capital and small letters A–Z", "Beginning sounds",
                    "Word families (-at, -an, -en, -ig, -op, -ug)", "Missing letters in 3-letter words", "Opposites"],
        "Maths": ["Numbers 1–50", "Number names 1–10", "Before, after, between", "All shapes", "More/less, equal",
                  "Long/short, heavy/light, thick/thin", "Shape and number patterns"],
        "Hindi": ["स्वर अ–अं", "गिनती 1–10", "शरीर के अंग", "फल"],
        "Malayalam": ["സ്വരാക്ഷരങ്ങൾ അ–അം (all vowels)", "അക്കങ്ങൾ 1–10", "മൃഗങ്ങൾ – animals", "ശരീരഭാഗങ്ങൾ – body parts", "ചെറിയ വാക്കുകൾ – simple words"],
        "EVS": ["Animals and their sounds", "Fruits and vegetables", "Transport", "Parts of a plant", "My house", "Healthy food", "Clothes",
                "Birds", "Small creatures", "Soil and water (Kerala theme)", "Kerala around me: coconut tree, backwaters, Onam"],
        "Montessori": ["Sandpaper letters and numerals", "Number rods, spindle box", "Red rods, metal insets, geometric cabinet", "Dressing frames, plant care, sweeping"],
        "Physical": ["Hopping, balancing, throwing a ball", "Fine motor: cutting with safe scissors, clay"],
        "Art & Music": ["Art and craft: leaf printing, thumb-print animals, petal pookalam", "Music and movement: freeze dance, drum beats, chenda"],
        "Feelings & Values": ["Grace and courtesy: please, thank you, sorry, waiting", "Helping and sharing"],
        "Stories": ["Moral stories: The Thirsty Sparrow, Raju Shares His Tiffin, Meera's Little Seed", "Hindi stories: हाथी और चींटी, मीठे आम",
                    "Kerala story: Ammu's Pookalam", "Action song: The Clean-Up Song"],
    },
    "UKG": {
        "age": "4.5 to 5.5 years",
        "English": ["Blending CVC words", "Sight words (about 45)", "Simple sentences and short reading passages", "a / an", "this, that, these, those",
                    "Prepositions: in, on, under, behind, near, between", "One and many (plurals)", "Action words and describing words", "Rhyming words"],
        "Maths": ["Numbers 1–100", "Number names 1–50, tens to 100", "Tens and ones", "Skip counting by 2, 5, 10", "Ordinal numbers 1st–10th",
                  "Greater than, less than, equal (>, <, =)", "Before/after up to 100", "Addition and subtraction within 10 (story sums)",
                  "Time: o'clock and half past", "Days of the week, months of the year", "Indian money", "Full/empty, more/less", "Number patterns"],
        "Hindi": ["व्यंजन क–ज्ञ (all)", "मात्राएँ and बारहखड़ी", "दो और तीन अक्षर वाले शब्द", "छोटे वाक्य", "गिनती 11–20", "रंग"],
        "Malayalam": ["വ്യഞ്ജനാക്ഷരങ്ങൾ (consonants)", "സ്വരചിഹ്നങ്ങൾ (vowel signs)", "ചില്ലക്ഷരങ്ങൾ (chillu letters)", "കൂട്ടക്ഷരങ്ങൾ (joined letters)",
                      "അക്കങ്ങൾ 11–20", "ആഴ്ചയിലെ ദിവസങ്ങൾ (days)", "പഴങ്ങൾ, കുടുംബം (fruits, family)", "ചെറിയ വാക്യങ്ങൾ (sentences)"],
        "EVS": ["Community helpers", "Festivals of India", "Animal homes", "Good habits and safety", "Seasons and weather", "Air and water",
                "Plants give us", "Sun, Moon and Earth (land and water on the globe)", "National symbols", "Kerala state symbols",
                "Road safety", "Means of communication", "Body safety: safe and unsafe touch", "Work people do in Kerala"],
        "Montessori": ["Moveable alphabet", "Golden beads (place value)", "Teen board", "Cards and counters (odd/even)", "Sandpaper globe, continents"],
        "Physical": ["Balancing on one leg, walking on a line", "Skipping, catching", "Fine motor: writing letters and numbers"],
        "Art & Music": ["Drawing and colouring scenes", "Origami boat", "Group songs and rhythm"],
        "Feelings & Values": ["Calm-down strategies: breathing, counting", "Kindness and including everyone"],
        "Stories": ["The Ant and the Dove", "Arjun and the Lost Puppy", "The Two-Minute Tidy-Up", "Priya's Diwali Diya", "Malayalam story: കാക്കയും കുടവും",
                    "Kerala story: The Big Boat Race", "Science story: Tippy the Water Drop", "Action song: The Traffic Light Song"],
    },
    "Class 1": {
        "age": "6 to 7 years",
        "Books (NCERT)": ["English: Mridang", "Hindi: Sarangi", "Maths: Joyful Mathematics"],
        "English": ["Phonics: blends (bl, st, tr…) and digraphs (sh, ch, th…)", "Naming words and action words", "Rhyming words",
                    "First sentences: capital letter and full stop", "Short reading passages with questions"],
        "Maths": ["Numbers up to 100, tens and ones", "Addition and subtraction up to 20", "Solid shapes: cube, cuboid, sphere, cone, cylinder",
                  "Measuring with hand span and steps; longer/shorter, heavier/lighter", "Coins and notes", "Tally marks", "Parts of the day"],
        "Hindi": ["मात्राओं वाले शब्द (ा ि ी ु ू े)", "जानवरों के नाम", "सप्ताह के दिन", "छोटे वाक्य"],
        "Malayalam": ["ചിഹ്നമുള്ള വാക്കുകൾ (words with vowel signs)", "ചെറിയ വാക്യങ്ങൾ (simple sentences)"],
        "EVS": ["Keeping clean", "Our meals", "Different houses (including houseboats)", "Kinds of plants", "Pet, farm, wild and water animals"],
        "Physical": ["Easy yoga: Tadasana, Vrikshasana, Titli asana, deep breathing", "Traditional games: hopscotch, kho-kho, lagori, skipping"],
        "Stories": ["The Kind Banyan Tree", "Chikku's Lost Shoe", "Hindi story: चिड़िया का घोंसला"],
    },
    "Class 2": {
        "age": "7 to 8 years",
        "Books (NCERT)": ["English: Mridang", "Hindi: Sarangi", "Maths: Joyful Mathematics"],
        "English": ["Pronouns: he, she, it, they, we", "is / am / are, has / have", "One and many (plurals, special plurals)", "Boy and girl words",
                    "Describing words", "Capital letters, full stop, question mark, exclamation mark", "Reading passages with questions"],
        "Maths": ["Numbers up to 999: hundreds, tens and ones", "Adding with carrying, subtracting with borrowing", "Multiplication as repeated addition",
                  "Tables of 2, 3, 4, 5 and 10", "Sharing equally (division)", "cm, m, kg, litre", "Clock: quarter past, half past, quarter to", "Calendar",
                  "Even and odd numbers"],
        "Hindi": ["मात्राएँ: े ै ो ौ ं ँ", "विलोम शब्द", "लिंग (लड़का–लड़की)", "वचन (एक–अनेक)", "गिनती 21–30"],
        "Malayalam": ["വിപരീതപദങ്ങൾ (opposites)", "ആൺ–പെൺ വാക്കുകൾ (boy and girl words)"],
        "EVS": ["What animals eat: herbivore, carnivore, omnivore", "Sources of water and saving water", "Air around us", "Land, water and air travel",
                "National days", "Land, water and sky"],
        "Art & Music": ["Mixing colours", "Warli art, pookalam", "Indian instruments: tabla, bansuri, veena, chenda, harmonium"],
        "Stories": ["The Dripping Tap", "A Day at the Market"],
    },
    "Class 3": {
        "age": "8 to 9 years",
        "Books (NCERT)": ["English: Santoor", "Hindi: Veena", "Maths: Maths Mela", "EVS: Our Wondrous World", "Arts: Bansuri", "Physical Education: Khel Yoga"],
        "English": ["Common and proper nouns", "Past tense (regular and irregular)", "Comparing: tall, taller, tallest", "Joining words: and, but, or, because",
                    "Synonyms and antonyms", "Prepositions: above, below, beside, inside, behind, across", "Reading comprehension"],
        "Maths": ["Numbers up to 9999 and place value", "Adding and subtracting 3-digit numbers", "Tables of 6 to 10", "Multiplying by one digit",
                  "Division facts", "Fractions: half, quarter, three-quarters, one third", "Units: m and cm, kg and g, litre and mL, hours and minutes",
                  "Time to 5 minutes, a.m. and p.m.", "Sides, corners and symmetry", "Pictographs"],
        "Hindi": ["संज्ञा", "सर्वनाम", "क्रिया", "विशेषण", "पर्यायवाची शब्द", "पढ़ो और बताओ (अनुच्छेद)"],
        "Malayalam": ["നാമം, ക്രിയ, വിശേഷണം (noun, verb, adjective)", "പര്യായപദങ്ങൾ (synonyms)", "കേരളത്തിലെ ജില്ലകൾ (districts of Kerala)"],
        "EVS": ["What each plant part does", "From seed to plant", "Food groups", "Waste: wet and dry, reduce, reuse, recycle, compost",
                "Materials around us", "Directions and maps", "Staying healthy and happy, first aid", "Family and neighbourhood"],
        "Physical": ["Yoga: Tadasana, Vrikshasana, Bhujangasana, Shavasana", "Warm-up before games"],
        "Feelings & Values": ["Honesty, kindness, teamwork, respect, caring for nature"],
        "Stories": ["The Map to Grandma's House", "The Magic of Compost", "The Honest Auto Driver"],
    },
}

doc = {
    "framework": "Original content: Pre-KG to UKG (standard CBSE-school and Kerala preschool topics, NCF-FS 2022 domains) and CBSE Class 1 to 3 (following the topics of the current NCERT books, NCF-FS 2022 / NCF-SE 2023)",
    "domains": ["Physical development", "Socio-emotional and ethical development", "Cognitive development",
                "Language and literacy development", "Aesthetic and cultural development", "Positive learning habits"],
    "levels": SYLLABUS,
}
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)

if out_md:
    lines = ["# Kids Mam: Pre-KG to Class 3 Syllabus", "",
             "Original content. Pre-KG to UKG cover standard CBSE-school and Kerala preschool topics (NCF-FS 2022 domains). "
             "Class 1 to 3 follow the topics of the current NCERT books used in CBSE schools; no book text is copied.",
             "The app's Learn, Stories, Talk and Ask Mam sections, and the AI training data, are all built from this list.", ""]
    for level, subj in SYLLABUS.items():
        lines += [f"## {level} (age {subj['age']})", ""]
        for name, items in subj.items():
            if name == "age":
                continue
            lines.append(f"**{name}:** " + "; ".join(items) + ".")
            lines.append("")
    with open(out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
print("syllabus written:", out_json, out_md or "")
