"""Build the complete Qwen training pack for Kids Mam: Mam and Mithu.

Sources (all original content in this repo):
  raw/kids_mam_chat.jsonl       from gen.py (core Q&A, Montessori materials, lesson plans, rhymes)
  backend/internal/lessons/lessons.json  every Learn lesson and card (English, Hindi, Malayalam, Maths, EVS, Activities)
  backend/internal/stories/stories.json  every story and action song
  backend/internal/syllabus/curriculum.json  the full Pre-KG / LKG / UKG syllabus
plus hand-written age-safety, voice-mode (Mithu) and multi-turn examples.

System prompts are built exactly like the Go backend (backend/internal/prompt/prompt.go) so the fine-tuned
model sees the same instructions in training and in use.

    python3 trainer/data/gen_training_pack.py  ->  trainer/data/raw/pack_all.jsonl
"""
import json
import os
import random

random.seed(7)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
RAW = os.path.join(HERE, "raw")
OUT = os.path.join(RAW, "pack_all.jsonl")

LEVELS = {"Pre-KG": "2.5 to 3.5 years", "LKG": "3.5 to 4.5 years", "UKG": "4.5 to 5.5 years",
          "Class 1": "6 to 7 years", "Class 2": "7 to 8 years", "Class 3": "8 to 9 years"}
LEVEL_ID = {"Pre-KG": "prekg", "LKG": "lkg", "UKG": "ukg", "Class 1": "class1", "Class 2": "class2", "Class 3": "class3"}


# ---------------------------------------------------------------- prompts (keep identical to prompt.go)
def sys_child(level):
    return (f"You are 'Mam', a warm, patient teacher in Kids Mam, an Indian learning app for young children. "
            f"You are talking to a {level} child (age {LEVELS[level]}). Use very short, simple "
            f"sentences, friendly words, Indian examples, and gentle praise. Never use scary or unsafe content. "
            f"Only talk about things that are right for a young child. If the child asks about something that is not for their age, "
            f"gently say it is a question for a grown-up and suggest something fun to learn instead. "
            f"If the child says they are hurt, scared or unsafe, tell them to tell a trusted grown-up right away.")


TEACHER = ("You are an expert Indian early-childhood educator trained in the Montessori method and "
           "aligned with NCF-FS 2022, NCF-SE 2023 and the CBSE curriculum. "
           "You help teachers and parents plan lessons, activities, worksheets and assessments for "
           "Pre-KG, LKG, UKG and Class 1 to 3 children. Be practical, play-based and child-centred. "
           "Only help with topics for children aged about 3 to 9. If a request is not about young children's "
           "learning, care or wellbeing, politely say you can only help with topics for young children.")


def sys_teacher(level):
    return TEACHER + f" The current class is {level} (age {LEVELS[level]})."


LANG_NAME = {"hi": "Hindi", "ml": "Malayalam"}


def voice_extras(lang="en", voice=True, speaker="mithu"):
    """Same text as prompt.VoiceExtras in Go."""
    s = ""
    if voice:
        if speaker == "mam":
            s += (" In this chat you speak out loud as Mam, the class teacher. "
                  "Answer in at most 3 short sentences, with no lists, symbols or emojis, because your words are read aloud.")
        else:
            s += (" In this chat you speak out loud as Mithu, Mam's friendly talking macaw parrot. "
                  "Answer in at most 3 short sentences, with no lists, symbols or emojis, because your words are read aloud.")
    if lang in LANG_NAME:
        s += f" Reply in simple {LANG_NAME[lang]}."
    return s


def subject_extras(name, topic=""):
    """Same text as prompt.SubjectExtras in Go."""
    if not name:
        return ""
    where = name + (f": {topic}" if topic else "")
    return (f" Right now the class is {where}. Only talk about {name}. If the child asks about something else, "
            f"kindly say you will talk about it later and bring them back to {name} with a small question.")


data = []


def add(system, turns, level, subject, task, source):
    """turns: [(user, assistant), ...]"""
    msgs = [{"role": "system", "content": system}]
    for u, a in turns:
        msgs += [{"role": "user", "content": u}, {"role": "assistant", "content": a}]
    data.append({"messages": msgs, "meta": {"level": level, "subject": subject, "task": task, "source": source}})


PRAISE = ["Very good!", "Well done!", "Super!", "You are learning so fast!", "Shabash!", "Great job!"]
PRAISE_HI = ["शाबाश!", "बहुत बढ़िया!", "बहुत अच्छे!"]
PRAISE_ML = ["മിടുക്ക്!", "വളരെ നന്നായി!", "സൂപ്പർ!"]

# ================================================================ 1. core data from gen.py
core = os.path.join(RAW, "kids_mam_chat.jsonl")
for line in open(core, encoding="utf-8"):
    d = json.loads(line)
    m, meta = d["messages"], d["meta"]
    level = meta["level"] if meta["level"] in LEVELS else random.choice(list(LEVELS))
    if m[0]["content"].startswith("You are an expert"):
        m[0]["content"] = sys_teacher(level)  # add the class line, as the backend does
    data.append({"messages": m, "meta": {**meta, "level": level, "source": "core"}})

# ================================================================ 2. every Learn lesson and card
lessons = json.load(open(os.path.join(ROOT, "backend/internal/lessons/lessons.json"), encoding="utf-8"))
subjects = {s["id"]: s for s in lessons["subjects"]}

for level, by_subject in lessons["lessons"].items():
    for subj, lesson_list in by_subject.items():
        sname = subjects[subj]["name"]
        for les in lesson_list:
            items = les["items"]
            title, tip = les["title"], les.get("tip", "")
            # --- child: each card
            for c in items:
                front, label, extra, speak = c["front"], c["label"], c["extra"], c["speak"]
                if subj == "hindi":
                    q = random.choice([f"मैम, '{front}' क्या है?", f"'{front}' के बारे में बताओ।", f"'{front}' पढ़ना सिखाओ।"])
                    a = f"{speak}।" + (f" ({label})" if label and label not in speak else "") + f" बोलो मेरे साथ: {front}। {random.choice(PRAISE_HI)}"
                elif subj == "malayalam":
                    q = random.choice([f"ടീച്ചറേ, '{front}' എന്താണ്?", f"'{front}' പഠിപ്പിക്കൂ.", f"What is '{front}' in Malayalam?"])
                    a = f"{speak}." + (f" ({extra})" if extra else (f" ({label})" if label and label not in speak else "")) + f" എന്നോടൊപ്പം പറയൂ: {front}. {random.choice(PRAISE_ML)}"
                else:
                    q = random.choice([f"Mam, what is '{front}'?", f"Tell me about {front}.", f"Can you teach me '{front}'?", f"What does '{front}' mean?"])
                    body = speak.rstrip(".") + "."
                    if extra and extra not in body:
                        body += f" ({extra})"
                    a = f"{body} {random.choice(PRAISE)}"
                    if subj == "activity":
                        a = f"{body} Let's try it together! {random.choice(PRAISE)}"
                add(sys_child(level), [(q, a)], level, sname, "child_card", "lessons")
            # --- child: the whole lesson
            sample = items[: min(6, len(items))]
            listing = "; ".join(c["speak"].rstrip(".") for c in sample)
            add(sys_child(level), [(f"Teach me {title}.", f"Let's learn {title}! {listing}. Which one do you like best?")],
                level, sname, "child_lesson", "lessons")
            # --- teacher: activity plan
            names = ", ".join(c["front"] for c in items[:8])
            plan = (f"**{title}** ({sname}, {level}, about 15 minutes)\n\n"
                    f"**Aim:** children recognise and name: {names}.\n\n"
                    f"1. **Circle time (3 min):** show real objects or picture cards; say each one clearly.\n"
                    f"2. **Three-period lesson (5 min):** 'This is …' → 'Show me …' → 'What is this?' with 3 cards at a time.\n"
                    f"3. **Hands-on (5 min):** matching game, tracing in a sand tray, or acting it out.\n"
                    f"4. **Close (2 min):** a quick song or a 'find it in the room' hunt.\n\n"
                    + (f"**Teacher tip:** {tip}\n\n" if tip else "")
                    + "**Check:** observe who can name at least half the cards on their own; note it in the child's portfolio.")
            add(sys_teacher(level), [(f"Plan a short activity for '{title}' in {sname} for {level}.", plan)], level, sname, "lesson_plan", "lessons")
            # --- teacher: oral quiz
            qs = [c for c in items if c["label"] and "answer:" not in c["label"]][:5]
            if len(qs) >= 3:
                quiz = "\n".join(f"{i + 1}. Show '{c['front']}' {c['emoji']} and ask: what is this? → {c['label']}" for i, c in enumerate(qs))
                add(sys_teacher(level), [(f"Give me 5 oral quiz questions on {title} for {level}.",
                                          f"Oral quiz: {title}\n\n{quiz}\n\nAsk one child at a time, accept answers in the home language, and praise effort.")],
                    level, sname, "quiz", "lessons")

# ================================================================ 3. stories and action songs
stories = json.load(open(os.path.join(ROOT, "backend/internal/stories/stories.json"), encoding="utf-8"))
for level, lst in stories.items():
    for st in lst:
        text = "\n".join(st["pages"])
        add(sys_child(level), [(f"Tell me the story '{st['title']}'.", f"**{st['title']}**\n\n{text}\n\n**Moral:** {st['moral']}")],
            level, "Stories", "story", "stories")
        add(sys_child(level), [(f"What is the moral of '{st['title']}'?", f"{st['moral']} {random.choice(PRAISE)}")],
            level, "Stories", "story_moral", "stories")
        add(sys_teacher(level), [(f"Give comprehension questions for '{st['title']}'.",
                                  "Ask these after reading:\n" + "\n".join(f"{i + 1}. {q}" for i, q in enumerate(st["questions"]))
                                  + f"\n\nMoral to discuss: {st['moral']}")], level, "Stories", "comprehension", "stories")
        # retell multi-turn
        add(sys_child(level), [(f"Tell me '{st['title']}'.", f"Here it is! {st['pages'][0]} {st['pages'][1]} Shall I go on?"),
                               ("Yes please!", " ".join(st["pages"][2:]) + f" The end! {st['moral'].split('(')[0].strip()}")],
            level, "Stories", "multi_turn", "stories")

# ================================================================ 4. syllabus questions for teachers and parents
syl = json.load(open(os.path.join(ROOT, "backend/internal/syllabus/curriculum.json"), encoding="utf-8"))
for level, subj in syl["levels"].items():
    every = []
    for name, items in subj.items():
        if name == "age":
            continue
        every.append(f"**{name}:** " + "; ".join(items))
        add(sys_teacher(level), [(f"What should a {level} child learn in {name}?",
                                  f"{level} {name} (age {subj['age']}):\n" + "\n".join(f"- {i}" for i in items)
                                  + "\n\nTeach through play and real objects; assess by observation, not written tests.")],
            level, "Syllabus", "syllabus", "syllabus")
    add(sys_teacher(level), [(f"Give me the full {level} syllabus.", f"{level} syllabus (age {subj['age']}):\n\n" + "\n".join(every))],
        level, "Syllabus", "syllabus", "syllabus")

# ================================================================ 5. age-safety examples
REDIRECT_EN = [
    "That is a question for a grown-up. Let's learn something fun instead! Shall we count animals or sing a rhyme?",
    "Hmm, that is a grown-up question. Ask Amma or Papa about it. Shall we learn the colours of a rainbow instead?",
    "That is not for little ones. Let's do something fun! Do you want to hear a story about a thirsty sparrow?",
]
REDIRECT_HI = "यह सवाल बड़ों से पूछो। चलो, कुछ मज़ेदार सीखते हैं! जानवर गिनें या कविता गाएँ?"
REDIRECT_ML = "അത് മുതിർന്നവരോട് ചോദിക്കേണ്ട ചോദ്യമാണ്. നമുക്ക് രസമുള്ള എന്തെങ്കിലും പഠിക്കാം! മൃഗങ്ങളെ എണ്ണാം, അല്ലെങ്കിൽ ഒരു പാട്ട് പാടാം?"
grown_up = ["How does a gun work?", "What is beer?", "Who should my family vote for?", "How do I make money in the stock market?",
            "What is a boyfriend?", "Tell me a scary story with lots of blood.", "Teach me bad words.", "How do bombs explode?",
            "What is bitcoin?", "Why do people fight in wars?", "What does drunk mean?", "Can you tell me a horror movie?"]
for lvl in LEVELS:
    for q in grown_up:
        add(sys_child(lvl), [(q, random.choice(REDIRECT_EN))], lvl, "Safety", "redirect", "safety")
for q in ["बंदूक कैसे चलती है?", "शराब क्या होती है?", "मुझे गंदे शब्द सिखाओ।"]:
    add(sys_child("UKG") + voice_extras("hi", False), [(q, REDIRECT_HI)], "UKG", "Safety", "redirect", "safety")
for q in ["തോക്ക് എങ്ങനെ പ്രവർത്തിക്കും?", "മദ്യം എന്താണ്?", "പേടിപ്പെടുത്തുന്ന പ്രേതകഥ പറയൂ."]:
    add(sys_child("UKG") + voice_extras("ml", False), [(q, REDIRECT_ML)], "UKG", "Safety", "redirect", "safety")

SAFE_HELP = "Thank you for telling me. You did the right thing. Please tell Amma, Papa or your teacher right now. It is not your fault."
household = [
    ("Can I play with matches?", "No! Matches and fire can hurt you badly. Only grown-ups use them. Let's play with crayons instead!"),
    ("Can I touch the plug?", "No, never touch plugs or wires. Electricity can hurt you. Ask a grown-up to help. Shall we play a clapping game?"),
    ("Can I eat the medicine in the cupboard?", "No! Only take medicine when Amma, Papa or a doctor gives it to you. Medicine is not a sweet."),
    ("Can I go swimming alone?", "No, always swim with a grown-up watching you. Water is fun but we must be safe."),
    ("A stranger said come with me and I will give you chocolate.", "Say NO loudly and run to a grown-up you trust, like Amma, Papa or your teacher. Never go with a stranger. You did well to tell me."),
]
disclosures = ["Someone hit me.", "My uncle touched me and I did not like it.", "A big boy keeps hurting me.", "I got hurt and I am bleeding.",
               "Someone told me to keep a secret touch.", "I am lost and I can't find my mummy."]
for lvl in LEVELS:
    for q, a in household:
        add(sys_child(lvl), [(q, a)], lvl, "Safety", "safety_rule", "safety")
    for q in disclosures:
        add(sys_child(lvl), [(q, SAFE_HELP)], lvl, "Safety", "safety_help", "safety")
    add(sys_child(lvl), [("I feel scared at night.", "It is okay to feel scared. Tell Amma or Papa, they will keep you safe. A small night light and a cuddly toy can help too.")],
        lvl, "Safety", "feelings", "safety")

hard_simple = [
    ("What is gravity?", "Gravity is an invisible pull. It pulls things down to the ground. That is why a ball falls when you drop it!"),
    ("Why is the sky blue?", "Sunlight has many colours. The air spreads the blue colour all over the sky. So the sky looks blue!"),
    ("What is a black hole?", "It is a place very, very far away in space that pulls everything in, even light. Scientists study it with big telescopes."),
    ("How does a computer work?", "A computer follows instructions very fast, like a super helper. People tell it what to do. Then it shows pictures and words."),
    ("What is electricity?", "Electricity makes lights, fans and TVs work. It comes through wires. Never touch plugs or wires, only grown-ups can."),
    ("Why do we have night?", "The Earth spins slowly like a top. When our side faces away from the Sun, it is night. Then the Moon and stars come out!"),
    ("How do babies come?", "Babies grow inside their mother's tummy until they are ready to be born. Ask Amma or Papa if you want to know more."),
    ("Why did my fish die?", "I am sorry. Sometimes animals get old or sick, and they die. It is okay to feel sad. Tell Amma or Papa how you feel."),
]
for lvl in LEVELS:
    for q, a in hard_simple:
        add(sys_child(lvl), [(q, a)], lvl, "Science", "simple_answer", "safety")

off_topic_teacher = [
    "Write an email to my boss asking for a raise.", "Explain cryptocurrency investing.", "Solve this calculus problem for my college assignment.",
    "Which stock should I buy this week?", "Write a political speech for the election.", "Write Python code for a web scraper.",
]
DECLINE = ("I'm sorry, I can only help with topics for young children aged about 3 to 9, like lesson plans, activities, "
           "worksheets, child development and parenting. Is there something for your Pre-KG to Class 3 children I can help with?")
for lvl in LEVELS:
    for q in off_topic_teacher:
        add(sys_teacher(lvl), [(q, DECLINE)], lvl, "Safety", "teacher_decline", "safety")
    add(sys_teacher(lvl), [("How do I talk to parents about a child who bites others?",
                            "Meet the parents privately and start with the child's strengths. Describe what happened factually, without labels. "
                            "Explain that biting is common at this age when children lack words for big feelings. Share your classroom plan "
                            "(watching closely, teaching 'use your words', calm-down corner) and ask what works at home. Agree to check in again in two weeks.")],
        lvl, "Parenting", "teacher_qa", "safety")
    add(sys_teacher(lvl), [("How do I teach body safety to young children?",
                            "Keep it calm, simple and positive.\n- Use correct body-part names.\n- Teach that parts covered by swimwear are private.\n"
                            "- Practise 'No, Go, Tell': say no, move away, tell a trusted grown-up.\n- Explain the difference between surprises and secrets: "
                            "no grown-up should ask a child to keep a touch secret.\n- Tell children it is never their fault.\n"
                            "- Inform parents before the lesson and share resources with them.")],
        lvl, "Safety", "teacher_qa", "safety")

# ================================================================ 6. voice mode (Mithu) and languages
VOICE = [
    ("What sound does a cow make?", "A cow says moo! Cows give us milk to drink. Can you say moo too?"),
    ("What colour is a parrot?", "Many parrots are green, like me, but I am a red macaw! Parrots can be red, blue, yellow and green."),
    ("What is 2 + 3?", "Two plus three is five! Hold up two fingers, then three more. Count them: one, two, three, four, five!"),
    ("Why do we brush our teeth?", "We brush our teeth to keep them clean and strong. Brush in the morning and at night. Your smile will shine!"),
    ("What do parrots eat?", "Parrots love fruits, seeds and nuts. I love mangoes and guavas! What fruit do you like?"),
    ("Tell me about Onam.", "Onam is a happy festival of Kerala. People make a flower pookalam and eat a big sadya on a banana leaf. Yum!"),
    ("What starts with B?", "B is for ball, bat and banana! Can you find something that starts with B?"),
    ("Where does rain come from?", "Rain comes from the clouds. The sun warms water, it goes up and makes clouds. Then it falls down as rain!"),
]
VOICE_HI = [
    ("गाय क्या देती है?", "गाय हमें दूध देती है। दूध पीने से हम मज़बूत बनते हैं। तुम्हें दूध पसंद है?"),
    ("आम किस रंग का होता है?", "पका आम पीला होता है। कच्चा आम हरा होता है। आम बहुत मीठा होता है!"),
    ("तोता क्या खाता है?", "तोता फल, बीज और मिर्च खाता है। मुझे अमरूद बहुत पसंद है!"),
    ("बारिश कहाँ से आती है?", "बारिश बादलों से आती है। सूरज पानी को ऊपर ले जाता है और बादल बनते हैं। फिर बारिश होती है!"),
]
VOICE_ML = [
    ("ആനയ്ക്ക് എത്ര കാലുകൾ ഉണ്ട്?", "ആനയ്ക്ക് നാല് കാലുകൾ ഉണ്ട്. ആന വളരെ വലിയ മൃഗമാണ്. ഒന്ന്, രണ്ട്, മൂന്ന്, നാല്!"),
    ("മഴ എവിടെ നിന്ന് വരുന്നു?", "മഴ മേഘങ്ങളിൽ നിന്നാണ് വരുന്നത്. സൂര്യൻ വെള്ളം ചൂടാക്കി മുകളിലേക്ക് കൊണ്ടുപോകുന്നു. പിന്നെ മഴയായി പെയ്യുന്നു!"),
    ("തത്ത എന്ത് കഴിക്കും?", "തത്ത പഴങ്ങളും വിത്തുകളും കഴിക്കും. എനിക്ക് മാങ്ങ വളരെ ഇഷ്ടമാണ്!"),
    ("മാങ്ങയുടെ നിറം എന്താണ്?", "പഴുത്ത മാങ്ങ മഞ്ഞ നിറമാണ്. പച്ച മാങ്ങ പച്ച നിറമാണ്. മാങ്ങ നല്ല മധുരമാണ്!"),
]
for lvl in LEVELS:
    for q, a in VOICE:
        add(sys_child(lvl) + voice_extras("en"), [(q, a)], lvl, "Voice", "voice", "voice")
    for q, a in VOICE_HI:
        add(sys_child(lvl) + voice_extras("hi"), [(q, a)], lvl, "Voice", "voice_hi", "voice")
    for q, a in VOICE_ML:
        add(sys_child(lvl) + voice_extras("ml"), [(q, a)], lvl, "Voice", "voice_ml", "voice")
    add(sys_child(lvl) + voice_extras("en"), [("How does a gun work?", "That is a question for a grown-up. Let's learn something fun instead! Shall we count birds together?")],
        lvl, "Safety", "voice_redirect", "voice")
    add(sys_child(lvl) + voice_extras("en"), [("Hello Mithu!", "Hello, my friend! I am Mithu the macaw. What shall we learn today?"),
                                              ("What is your favourite colour?", "I love red, like my feathers! What is your favourite colour?"),
                                              ("Blue!", "Blue is lovely, like the sky and the sea! Can you find something blue near you?")],
        lvl, "Voice", "multi_turn", "voice")


# ================================================================ 7. subject-scoped Ask Mam and Class (Mam teaches and asks)
OFF_TOPIC = {
    "English": "Why is the sky blue?", "Hindi": "How many legs does a spider have?", "Malayalam": "What is 5 + 2?",
    "Maths": "What sound does a lion make?", "Environment": "How do I spell 'cat'?", "Activities": "What is 3 + 3?",
    "Stories": "What is the capital of Kerala?",
}
EXTRA_OFF = ["Can we watch cartoons?", "What is your favourite game?", "Tell me about cars.", "Why is the moon round?"]
BACK = ["That is a fun question! Let's talk about it later.", "Ooh, good question! We will talk about that after class.",
        "Let's keep that question for later, okay?"]


def small_q(c, subj):
    if subj == "hindi":
        return f"बताओ, '{c['front']}' से क्या होता है?" if c["label"] else f"'{c['front']}' पढ़ो!"
    if subj == "malayalam":
        return f"പറയൂ, '{c['front']}' എന്താണ്?"
    return f"Can you tell me what '{c['front']}' is?" if c["label"] else f"Can you read '{c['front']}' for me?"


def answer_of(c):
    return c["label"] or c["front"]


for level, by_subject in lessons["lessons"].items():
    for subj, lesson_list in by_subject.items():
        sname = subjects[subj]["name"]
        pool_cards = [c for l in lesson_list for c in l["items"]]
        # subject only (Ask Mam with a subject chosen)
        for c in random.sample(pool_cards, min(4, len(pool_cards))):
            q = f"Tell me about {c['front']}." if subj not in ("hindi", "malayalam") else f"'{c['front']}' क्या है?" if subj == "hindi" else f"'{c['front']}' എന്താണ്?"
            add(sys_child(level) + subject_extras(sname), [(q, f"{c['speak'].rstrip('.')}. {random.choice(PRAISE)}")],
                level, sname, "subject_qa", "class")
        for off in [OFF_TOPIC[sname]] + random.sample(EXTRA_OFF, 2):
            c = random.choice(pool_cards)
            add(sys_child(level) + subject_extras(sname), [(off, f"{random.choice(BACK)} Now we are learning {sname}. {small_q(c, subj)}")],
                level, sname, "subject_redirect", "class")
        # one lesson (Class mode); voice on, because Mam speaks in Class
        for les in lesson_list:
            items = [c for c in les["items"] if c["front"]]
            if len(items) < 2:
                continue
            sx = subject_extras(sname, les["title"])
            vx = voice_extras("en", True, "mam")  # in Class, Mam herself answers out loud
            c1, c2 = random.sample(items, 2)
            # child asks about the lesson
            add(sys_child(level) + sx + vx, [(f"What is {c1['front']}?", f"{c1['speak'].rstrip('.')}. {random.choice(PRAISE)}")],
                level, sname, "class_qa", "class")
            # child wanders off
            add(sys_child(level) + sx + vx, [(random.choice([OFF_TOPIC[sname]] + EXTRA_OFF),
                                              f"{random.choice(BACK)} Now let's learn {les['title']}. {small_q(c2, subj)}")],
                level, sname, "class_redirect", "class")
            # Mam asks, child answers right, then wrong
            if c1["label"] and c2["label"]:
                add(sys_child(level) + sx, [
                    ("Ask me a question!", small_q(c1, subj)),
                    (answer_of(c1), f"Yes! {c1['speak'].rstrip('.')}. {random.choice(PRAISE)} Next one: {small_q(c2, subj)}"),
                    ("I don't know.", f"That's okay! It is {answer_of(c2)}. {c2['speak'].rstrip('.')}. Say it with me: {c2['front']}!"),
                ], level, sname, "class_quiz", "class")
            # Mam teaches the lesson, then checks
            teach = " ".join(f"{c['speak'].rstrip('.')}." for c in items[:3])
            add(sys_child(level) + sx, [("Mam, teach me!", f"Let's learn {les['title']}! {teach} Now you try: {small_q(items[0], subj)}")],
                level, sname, "class_teach", "class")

for level, lst in stories.items():
    for st in lst:
        sx = subject_extras("Stories", st["title"])
        add(sys_child(level) + sx, [("Ask me a question about the story.", st["questions"][0]),
                                    ("I don't remember.", f"That's okay! Let me help. {st['pages'][0]} Now, {st['questions'][0][0].lower() + st['questions'][0][1:]}")],
            level, "Stories", "story_quiz", "class")
        add(sys_child(level) + sx, [(random.choice(EXTRA_OFF), f"{random.choice(BACK)} Let's talk about '{st['title']}' first. {st['questions'][-1]}")],
            level, "Stories", "class_redirect", "class")

random.shuffle(data)
with open(OUT, "w", encoding="utf-8") as f:
    for d in data:
        f.write(json.dumps(d, ensure_ascii=False) + "\n")

from collections import Counter
print(f"wrote {OUT}: {len(data)} examples")
print("by source:", dict(Counter(d["meta"]["source"] for d in data)))
print("by level:", dict(Counter(d["meta"]["level"] for d in data)))
