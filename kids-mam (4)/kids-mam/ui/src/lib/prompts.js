// Suggested questions shown under the chat, by mode and class.
export const SUGGESTIONS = {
  child: {
    prekg: ["What things are red?", "What sound does a cow make?", "Sing the Mango Song!", "What is a circle?"],
    lkg: ["What sound does B make?", "What comes after 15?", "मैम, 'अ' से क्या होता है?", "Where does a bus go?"],
    ukg: ["How do I read 'cat'?", "What is 3 + 4?", "Who is a postman?", "What is Diwali?"],
    class1: ["What is a naming word?", "What is 9 + 6?", "Why do we bathe every day?", "Tell me a word with 'sh'"],
    class2: ["When do we use 'has' and 'have'?", "What is 4 × 5?", "What does a herbivore eat?", "What is the plural of baby?"],
    class3: ["What is a proper noun?", "What is 56 ÷ 7?", "How does a seed grow?", "What is wet waste?"],
  },
  teacher: {
    prekg: ["Activity to teach the triangle shape", "Explain the Pink Tower", "Worksheet for letter A"],
    lkg: ["Sandpaper letter lesson for 'm'", "Sorting activity: domestic and wild animals", "One-week theme plan on Fruits"],
    ukg: ["CVC words with short 'a'", "Write an addition story problem", "How should we assess UKG children?"],
    class1: ["Activity to teach tens and ones", "Worksheet on naming words", "Lesson plan: kinds of plants"],
    class2: ["Teach multiplication as repeated addition", "Worksheet on is / am / are", "Activity on saving water"],
    class3: ["Lesson plan on fractions with real objects", "Worksheet: past tense verbs", "Project idea: waste sorting at home"],
  },
};

export const PERSONAS = [
  { id: "child", label: "Kid", icon: "🧒", hint: "Simple, friendly answers for children" },
  { id: "teacher", label: "Teacher / Parent", icon: "👩‍🏫", hint: "Lesson plans, activities, worksheets" },
];

// Kid-mode suggestions per subject (Ask Mam keeps to the chosen subject).
export const SUBJECT_SUGGESTIONS = {
  english: ["What sound does B make?", "Give me a word that rhymes with cat", "What is the opposite of big?"],
  hindi: ["'अ' से क्या होता है?", "Hindi mein 5 kaise bolte hain?", "'क' से क्या होता है?"],
  malayalam: ["'അ' എന്താണ്?", "How do I say elephant in Malayalam?", "Malayalam numbers 1 to 5"],
  maths: ["What comes after 15?", "What is 3 + 4?", "How many sides does a triangle have?"],
  evs: ["What does a plant need to grow?", "Who is a postman?", "What is Onam?"],
  stories: ["Tell me a short story", "Tell me the story of the thirsty sparrow", "Ask me a question about a story"],
};
