"""
seed_multilingual_lessons.py
Generates 100% pure, native-script, culturally rich lessons and quizzes
for all 10 supported Indian languages (English, Hindi, Tamil, Telugu, Kannada,
Malayalam, Marathi, Gujarati, Bengali, Punjabi).
Guarantees ZERO language mixing.
"""
from sqlalchemy.orm import Session
from app.models.models import Lesson, Quiz, Achievement, User, OfficialLearning
from app.database import Base, engine, SessionLocal
from app.auth import get_password_hash

MULTILINGUAL_LESSON_DATA = {
    "English": [
        {
            "order_index": 1,
            "title": "The Alphabet and Core Sounds",
            "description": "Master the 26 letters of the English alphabet with clear vowel and consonant sounds.",
            "category": "Alphabet",
            "level": "Beginner",
            "reading_material": "The English alphabet consists of 26 letters. There are 5 vowels: A, E, I, O, U, and 21 consonants: B, C, D, F, G, H, J, K, L, M, N, P, Q, R, S, T, V, W, X, Y, Z. Every English word is formed by combining these distinct letters and phonetic sounds.",
            "examples": [
                {"text": "A is for Apple", "translation": "Letter A • Phonetic sound: /æ/", "audio_url": ""},
                {"text": "B is for Book", "translation": "Letter B • Phonetic sound: /b/", "audio_url": ""},
                {"text": "C is for Cat", "translation": "Letter C • Phonetic sound: /k/", "audio_url": ""},
                {"text": "D is for Dog", "translation": "Letter D • Phonetic sound: /d/", "audio_url": ""},
                {"text": "E is for Elephant", "translation": "Letter E • Phonetic sound: /e/", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "Apple", "translation": "Fruit", "meaning": "A crisp, sweet round fruit", "example": "An apple a day keeps the doctor away."},
                {"word": "Book", "translation": "Publication", "meaning": "Bound written or printed pages to read", "example": "She is reading a wonderful book."},
                {"word": "Cat", "translation": "Animal", "meaning": "A small domesticated feline pet", "example": "The cat rests on the windowsill."},
                {"word": "Dog", "translation": "Animal", "meaning": "A loyal domesticated canine pet", "example": "The dog runs in the garden."},
                {"word": "Elephant", "translation": "Animal", "meaning": "A majestic large mammal with a trunk", "example": "The elephant walks gracefully."}
            ],
            "xp_reward": 20,
            "quizzes": [
                {"quiz_type": "mcq", "question": "Which of the following letters is a vowel?", "options": ["B", "E", "K", "Z"], "correct_answer": "E", "explanation": "The five vowels in English are A, E, I, O, and U.", "difficulty": "Easy", "points": 10},
                {"quiz_type": "mcq", "question": "What is the first letter of the English alphabet?", "options": ["A", "B", "C", "Z"], "correct_answer": "A", "explanation": "'A' is the first letter of the alphabet.", "difficulty": "Easy", "points": 10},
                {"quiz_type": "sound", "question": "Listen to the sound 🔊: Which letter produces the sound 'Ah' (as in Apple)?", "options": ["A", "B", "C", "D"], "correct_answer": "A", "explanation": "The letter A produces the open vowel sound.", "difficulty": "Easy", "points": 10},
                {"quiz_type": "sound", "question": "Listen to the sound 🔊: Which letter produces the sound 'Buh' (as in Book)?", "options": ["A", "B", "C", "D"], "correct_answer": "B", "explanation": "The consonant B produces the bilabial plosive sound.", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 2,
            "title": "Common Daily Words and Greetings",
            "description": "Essential daily words for polite social greetings, family, and home life.",
            "category": "Words",
            "level": "Beginner",
            "reading_material": "Polite greetings create positive connections with neighbors, colleagues, and friends. Words like 'Hello', 'Good morning', 'Thank you', and 'Welcome' form the foundation of polite daily communication.",
            "examples": [
                {"text": "Hello, how are you today?", "translation": "Friendly polite inquiry", "audio_url": ""},
                {"text": "Thank you very much for your assistance.", "translation": "Expression of gratitude", "audio_url": ""},
                {"text": "Good morning and have a productive day!", "translation": "Morning greeting", "audio_url": ""},
                {"text": "Welcome to our learning center.", "translation": "Hospitable greeting", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "Hello", "translation": "Greeting", "meaning": "Used as a greeting or to begin a conversation", "example": "Hello, welcome to our class."},
                {"word": "Gratitude", "translation": "Thankfulness", "meaning": "The quality of being thankful and appreciative", "example": "She expressed sincere gratitude."},
                {"word": "Family", "translation": "Household", "meaning": "A group of individuals living together", "example": "Family support brings happiness."},
                {"word": "Community", "translation": "Society", "meaning": "A group of people living in the same area", "example": "Our community values education."}
            ],
            "xp_reward": 25,
            "quizzes": [
                {"quiz_type": "mcq", "question": "What is the appropriate greeting for the morning?", "options": ["Good morning", "Good night", "Good evening", "Goodbye"], "correct_answer": "Good morning", "explanation": "'Good morning' is used from sunrise until noon.", "difficulty": "Easy", "points": 10},
                {"quiz_type": "mcq", "question": "What phrase expresses polite gratitude?", "options": ["Thank you", "Excuse me", "Never mind", "Look out"], "correct_answer": "Thank you", "explanation": "'Thank you' acknowledges kindness or help.", "difficulty": "Easy", "points": 10},
                {"quiz_type": "fill_in_blanks", "question": "Welcome to ______ community center!", "options": ["our", "them", "which", "whose"], "correct_answer": "our", "explanation": "'Our' is the possessive adjective for we.", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 3,
            "title": "Constructing Simple Sentences",
            "description": "Learn the standard Subject + Verb + Object sentence structure in English.",
            "category": "Sentences",
            "level": "Beginner",
            "reading_material": "In English, a standard declarative sentence follows the Subject-Verb-Object (SVO) pattern. The Subject performs the action, the Verb represents the action, and the Object receives the action. Example: 'The student reads a book.'",
            "examples": [
                {"text": "The student reads a book.", "translation": "Subject: Student • Verb: Reads • Object: Book", "audio_url": ""},
                {"text": "We drink fresh water.", "translation": "Subject: We • Verb: Drink • Object: Water", "audio_url": ""},
                {"text": "Children play in the park.", "translation": "Subject: Children • Verb: Play • Place: Park", "audio_url": ""},
                {"text": "Teachers guide the class.", "translation": "Subject: Teachers • Verb: Guide • Object: Class", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "Subject", "translation": "Actor", "meaning": "The person or thing performing the action", "example": "The subject comes first in English."},
                {"word": "Verb", "translation": "Action", "meaning": "A word expressing an action or state", "example": "'Read' and 'write' are action verbs."},
                {"word": "Object", "translation": "Receiver", "meaning": "The entity affected by the action verb", "example": "'Book' is the object of reading."}
            ],
            "xp_reward": 30,
            "quizzes": [
                {"quiz_type": "mcq", "question": "In the sentence 'The girl writes a story', what is the verb?", "options": ["writes", "girl", "story", "the"], "correct_answer": "writes", "explanation": "'Writes' is the action word (verb).", "difficulty": "Medium", "points": 10},
                {"quiz_type": "mcq", "question": "What is the standard sentence order in English?", "options": ["Subject + Verb + Object", "Verb + Subject + Object", "Object + Subject + Verb", "Object + Verb + Subject"], "correct_answer": "Subject + Verb + Object", "explanation": "Standard English grammar uses SVO word order.", "difficulty": "Medium", "points": 10}
            ]
        },
        {
            "order_index": 4,
            "title": "Reading Comprehension: Community Workshop",
            "description": "Read a short paragraph and answer analytical questions to build reading fluency.",
            "category": "Reading",
            "level": "Intermediate",
            "reading_material": "Every morning at sunrise, Aarav opens the village community workshop. Learners of all ages gather to study literacy and digital skills. The workshop has solar-powered lights, digital tablets, and a library of illustrated books. By learning together, the entire township thrives.",
            "examples": [
                {"text": "Aarav opens the workshop at sunrise.", "translation": "Key sentence describing morning routine", "audio_url": ""},
                {"text": "Learners gather to study literacy.", "translation": "Key sentence describing collaborative learning", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "Workshop", "translation": "Learning space", "meaning": "A room or building where education and practical work occur", "example": "The workshop is bright and welcoming."},
                {"word": "Literacy", "translation": "Education", "meaning": "The ability to read, write, and understand language", "example": "Literacy empowers every individual."},
                {"word": "Thrive", "translation": "Prosper", "meaning": "To grow vigorously and develop successfully", "example": "Communities thrive through knowledge."}
            ],
            "xp_reward": 35,
            "quizzes": [
                {"quiz_type": "mcq", "question": "When does Aarav open the workshop?", "options": ["At sunrise", "At midnight", "In the afternoon", "Only on Sundays"], "correct_answer": "At sunrise", "explanation": "The text states he opens it every morning at sunrise.", "difficulty": "Easy", "points": 10},
                {"quiz_type": "mcq", "question": "What equipment is present in the workshop?", "options": ["Solar lights and tablets", "Diesel engines only", "Heavy industrial machinery", "Televisions exclusively"], "correct_answer": "Solar lights and tablets", "explanation": "The workshop features solar-powered lights and digital tablets.", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 5,
            "title": "Everyday Conversations & Inquiries",
            "description": "Engage in everyday dialogues at markets, transport hubs, and public offices.",
            "category": "Conversation",
            "level": "Intermediate",
            "reading_material": "Real-world conversations require confidence and clarity. When asking for directions, inquiring about public transport, or shopping for groceries, using concise questions and polite responses ensures clear understanding.",
            "examples": [
                {"text": "Could you please tell me the departure time?", "translation": "Polite inquiry about schedules", "audio_url": ""},
                {"text": "How much is a kilogram of fresh apples?", "translation": "Practical market price inquiry", "audio_url": ""},
                {"text": "I would appreciate your guidance on this form.", "translation": "Formal polite request for assistance", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "Inquiry", "translation": "Question", "meaning": "An act of asking for information", "example": "She made an inquiry at the desk."},
                {"word": "Departure", "translation": "Leaving", "meaning": "The action of leaving, especially on a journey", "example": "The train departure is scheduled for noon."},
                {"word": "Guidance", "translation": "Direction", "meaning": "Helpful advice or information given by an expert", "example": "Teacher guidance is invaluable."}
            ],
            "xp_reward": 40,
            "quizzes": [
                {"quiz_type": "mcq", "question": "Which phrase is most polite when asking for assistance?", "options": ["Could you please help me?", "Do this now!", "Give me that!", "Move aside!"], "correct_answer": "Could you please help me?", "explanation": "'Could you please' is the standard polite modal construction.", "difficulty": "Easy", "points": 10},
                {"quiz_type": "mcq", "question": "What is an 'inquiry'?", "options": ["An act of asking for information", "A loud argument", "A silent walk", "A closed door"], "correct_answer": "An act of asking for information", "explanation": "An inquiry is a formal question or search for details.", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 6,
            "title": "Grammar: Parts of Speech and Tenses",
            "description": "Understand nouns, verbs, adjectives, adverbs, and past, present, future tenses.",
            "category": "Grammar",
            "level": "Advanced",
            "reading_material": "Grammar governs language coherence. Nouns name entities (student, city, idea). Verbs convey actions (study, innovate). Adjectives describe nouns (diligent student). Adverbs modify verbs (studied diligently). Tenses establish temporal context across past, present, and future.",
            "examples": [
                {"text": "The diligent learner studied consistently yesterday.", "translation": "Past tense narrative sentence", "audio_url": ""},
                {"text": "She understands complex grammatical structures.", "translation": "Present tense declarative statement", "audio_url": ""},
                {"text": "We will achieve full language fluency tomorrow.", "translation": "Future tense affirmative commitment", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "Diligent", "translation": "Hardworking", "meaning": "Having or showing care and conscientiousness in one's work", "example": "Diligent practice ensures mastery."},
                {"word": "Coherence", "translation": "Logical clarity", "meaning": "The quality of being logical, orderly, and clear", "example": "Grammar provides structural coherence."},
                {"word": "Fluency", "translation": "Mastery", "meaning": "The ability to express oneself easily and articulately", "example": "Daily reading builds rapid fluency."}
            ],
            "xp_reward": 50,
            "quizzes": [
                {"quiz_type": "mcq", "question": "In 'The diligent student reads quickly', what part of speech is 'quickly'?", "options": ["Adverb", "Noun", "Adjective", "Preposition"], "correct_answer": "Adverb", "explanation": "'Quickly' modifies the verb 'reads', making it an adverb.", "difficulty": "Medium", "points": 10},
                {"quiz_type": "mcq", "question": "Which sentence is written in the future tense?", "options": ["We will achieve our goals.", "We achieved our goals.", "We achieve our goals.", "We are achieving our goals."], "correct_answer": "We will achieve our goals.", "explanation": "'Will achieve' indicates future tense action.", "difficulty": "Easy", "points": 10}
            ]
        }
    ],

    "Hindi": [
        {
            "order_index": 1,
            "title": "वर्णमाला और मूल ध्वनियाँ",
            "description": "हिंदी देवनागरी वर्णमाला के स्वर और व्यंजन अक्षरों का शुद्ध उच्चारण और पहचान सीखें।",
            "category": "Alphabet",
            "level": "Beginner",
            "reading_material": "हिंदी देवनागरी लिपि अत्यंत वैज्ञानिक और समृद्ध है। इसमें मुख्य रूप से ११ स्वर (अ, आ, इ, ई, उ, ऊ, ऋ, ए, ऐ, ओ, औ) तथा ३३ मूल व्यंजन (क वर्ग, च वर्ग, ट वर्ग, त वर्ग, प वर्ग आदि) होते हैं। प्रत्येक वर्ण का एक निश्चित और स्पष्ट उच्चारण स्थान होता है।",
            "examples": [
                {"text": "अ से अनार", "translation": "स्वर 'अ' • मीठा और रसीला फल", "audio_url": ""},
                {"text": "आ से आम", "translation": "स्वर 'आ' • फलों का राजा", "audio_url": ""},
                {"text": "क से कमल", "translation": "व्यंजन 'क' • राष्ट्रीय पुष्प", "audio_url": ""},
                {"text": "ख से खरगोश", "translation": "व्यंजन 'ख' • चंचल और प्यारा जीव", "audio_url": ""},
                {"text": "ग से गमला", "translation": "व्यंजन 'ग' • पौधों का पात्र", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "अनार", "translation": "फल", "meaning": "एक लाल और पौष्टिक फल", "example": "अनार स्वास्थ्य के लिए उत्तम है।"},
                {"word": "कमल", "translation": "फूल", "meaning": "जल में खिलने वाला पवित्र पुष्प", "example": "सरोवर में सुंदर कमल खिला है।"},
                {"word": "किताब", "translation": "पुस्तक", "meaning": "ज्ञान का लिखित संग्रह", "example": "नियमित रूप से किताब पढ़ें।"},
                {"word": "विद्यार्थी", "translation": "छात्र", "meaning": "विद्या ग्रहण करने वाला व्यक्ति", "example": "विद्यार्थी मन लगाकर पढ़ता है।"}
            ],
            "xp_reward": 20,
            "quizzes": [
                {"quiz_type": "mcq", "question": "हिंदी वर्णमाला का पहला स्वर कौन सा है?", "options": ["अ", "क", "च", "म"], "correct_answer": "अ", "explanation": "देवनागरी वर्णमाला का प्रथम स्वर 'अ' है।", "difficulty": "Easy", "points": 10},
                {"quiz_type": "mcq", "question": "इनमें से कौन सा अक्षर व्यंजन है?", "options": ["क", "आ", "ई", "ऊ"], "correct_answer": "क", "explanation": "'क' कवर्ग का प्रथम व्यंजन वर्ण है।", "difficulty": "Easy", "points": 10},
                {"quiz_type": "sound", "question": "ध्वनि पहचानें 🔊: 'अ' की ध्वनि वाला शब्द कौन सा है?", "options": ["अनार", "किताब", "सूरज", "पेड़"], "correct_answer": "अनार", "explanation": "'अनार' शब्द 'अ' स्वर से आरंभ होता है।", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 2,
            "title": "दैनिक बोलचाल के शब्द और शिष्टाचार",
            "description": "घर, परिवार और समाज में अभिवादन तथा आदरसूचक शब्दों का सही प्रयोग।",
            "category": "Words",
            "level": "Beginner",
            "reading_material": "शिष्टाचार और मधुर वाणी समाज में आदर दिलाती है। हिंदी में 'नमस्ते', 'धन्यवाद', 'कृपया', और 'स्वागत है' जैसे शब्दों का प्रयोग बातचीत को आत्मीय और प्रभावशाली बनाता है।",
            "examples": [
                {"text": "नमस्ते, आप कैसे हैं?", "translation": "आदरपूर्वक कुशल-क्षेम पूछना", "audio_url": ""},
                {"text": "आपका बहुत-बहुत धन्यवाद।", "translation": "कृतज्ञता प्रकट करना", "audio_url": ""},
                {"text": "सुप्रभात! आपका दिन शुभ हो।", "translation": "प्रातःकालीन शुभ अभिवादन", "audio_url": ""},
                {"text": "हमारे घर में आपका स्वागत है।", "translation": "अतिथि सत्कार का वाक्य", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "नमस्ते", "translation": "अभिवादन", "meaning": "हाथ जोड़कर किया जाने वाला पारंपरिक प्रणाम", "example": "बड़ों को आदर से नमस्ते कहें।"},
                {"word": "धन्यवाद", "translation": "आभार", "meaning": "कृतज्ञता दर्शाने वाला शब्द", "example": "सहायता के लिए धन्यवाद।"},
                {"word": "परिवार", "translation": "कुटुंब", "meaning": "एक साथ रहने वाले आत्मीय जन", "example": "परिवार में सुख-शांति रहती है।"}
            ],
            "xp_reward": 25,
            "quizzes": [
                {"quiz_type": "mcq", "question": "सुबह के समय कौन सा अभिवादन उपयुक्त है?", "options": ["सुप्रभात", "शुभ रात्रि", "अलविदा", "नमस्ते केवल"], "correct_answer": "सुप्रभात", "explanation": "प्रातःकाल में 'सुप्रभात' कहा जाता है।", "difficulty": "Easy", "points": 10},
                {"quiz_type": "mcq", "question": "किसी का आभार व्यक्त करने के लिए क्या कहते हैं?", "options": ["धन्यवाद", "क्षमा करें", "रुकिए", "जाइए"], "correct_answer": "धन्यवाद", "explanation": "'धन्यवाद' से कृतज्ञता व्यक्त होती है।", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 3,
            "title": "सरल वाक्य रचना (कर्ता + कर्म + क्रिया)",
            "description": "हिंदी में सही क्रम के साथ स्पष्ट और अर्थपूर्ण वाक्य बनाना सीखें।",
            "category": "Sentences",
            "level": "Beginner",
            "reading_material": "हिंदी भाषा में वाक्य की सामान्य संरचना 'कर्ता + कर्म + क्रिया' होती है। कर्ता कार्य करने वाला होता है, कर्म जिस पर कार्य हो, और क्रिया कार्य को दर्शाती है। उदाहरण: 'आरव पुस्तक पढ़ता है।' यहाँ आरव कर्ता, पुस्तक कर्म तथा पढ़ता है क्रिया है।",
            "examples": [
                {"text": "आरव प्रतिदिन पुस्तक पढ़ता है।", "translation": "कर्ता: आरव • कर्म: पुस्तक • क्रिया: पढ़ता है", "audio_url": ""},
                {"text": "हम स्वच्छ जल पीते हैं।", "translation": "कर्ता: हम • कर्म: जल • क्रिया: पीते हैं", "audio_url": ""},
                {"text": "बच्चे मैदान में खेलते हैं।", "translation": "कर्ता: बच्चे • स्थान: मैदान • क्रिया: खेलते हैं", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "कर्ता", "translation": "कार्य करने वाला", "meaning": "वाक्य में कार्य को संपन्न करने वाला पद", "example": "वाक्य में कर्ता मुख्य होता है।"},
                {"word": "क्रिया", "translation": "कार्य", "meaning": "जिस शब्द से किसी कार्य के करने का बोध हो", "example": "पढ़ना और लिखना क्रियाएँ हैं।"}
            ],
            "xp_reward": 30,
            "quizzes": [
                {"quiz_type": "mcq", "question": "'आरव पुस्तक पढ़ता है' वाक्य में क्रिया क्या है?", "options": ["पढ़ता है", "आरव", "पुस्तक", "है केवल"], "correct_answer": "पढ़ता है", "explanation": "'पढ़ता है' शब्द कार्य को दर्शाने वाली क्रिया है।", "difficulty": "Easy", "points": 10},
                {"quiz_type": "mcq", "question": "हिंदी भाषा का सही वाक्य क्रम कौन सा है?", "options": ["कर्ता + कर्म + क्रिया", "क्रिया + कर्ता + कर्म", "कर्म + क्रिया + कर्ता", "क्रिया + कर्म + कर्ता"], "correct_answer": "कर्ता + कर्म + क्रिया", "explanation": "हिंदी में वाक्य क्रम कर्ता, कर्म और अंत में क्रिया होता है।", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 4,
            "title": "पठन अभ्यास: गाँव का पुस्तकालय",
            "description": "सरल गद्यांश पढ़कर समझने और प्रश्नों के उत्तर देने की क्षमता विकसित करें।",
            "category": "Reading",
            "level": "Intermediate",
            "reading_material": "सुंदरपुर गाँव में एक नया सामुदायिक पुस्तकालय खुला है। वहाँ सभी आयु के लोग ज्ञानवर्धक पुस्तकें और समाचार पत्र पढ़ने आते हैं। सौर ऊर्जा की रोशनी में शाम को बच्चे अपनी पढ़ाई करते हैं। शिक्षा के प्रसार से गाँव का सर्वांगीण विकास हो रहा है।",
            "examples": [
                {"text": "पुस्तकालय में सभी लोग ज्ञानवर्धक पुस्तकें पढ़ते हैं।", "translation": "गद्यांश का मुख्य भाव", "audio_url": ""},
                {"text": "शिक्षा के प्रसार से गाँव का विकास हो रहा है।", "translation": "सकारात्मक सामाजिक प्रभाव", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "पुस्तकालय", "translation": "ग्रंथालय", "meaning": "पुस्तकों का व्यवस्थित संग्रह स्थल", "example": "गाँव का पुस्तकालय बहुत उपयोगी है।"},
                {"word": "सामुदायिक", "translation": "सामाजिक", "meaning": "पूरे समुदाय से संबंधित", "example": "सामुदायिक सहयोग से कार्य सरल होता है।"}
            ],
            "xp_reward": 35,
            "quizzes": [
                {"quiz_type": "mcq", "question": "गाँव में क्या खुला है?", "options": ["सामुदायिक पुस्तकालय", "बड़ा कारखाना", "सिनेमा हॉल", "हवाई अड्डा"], "correct_answer": "सामुदायिक पुस्तकालय", "explanation": "गद्यांश के अनुसार गाँव में पुस्तकालय खुला है।", "difficulty": "Easy", "points": 10},
                {"quiz_type": "mcq", "question": "शाम के समय बच्चे किसकी रोशनी में पढ़ते हैं?", "options": ["सौर ऊर्जा", "मोमबत्ती", "अलाव", "तारों की"], "correct_answer": "सौर ऊर्जा", "explanation": "पुस्तकालय में सौर ऊर्जा की रोशनी की व्यवस्था है।", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 5,
            "title": "दैनिक वार्तालाप और संवाद",
            "description": "दुकान, कार्यालय और यात्रा के दौरान आत्मविश्वास से हिंदी में संवाद करना।",
            "category": "Conversation",
            "level": "Intermediate",
            "reading_material": "दैनिक जीवन में स्पष्ट और नम्र संवाद से हर कार्य सुगमता से संपन्न होता है। चाहे बाज़ार से सामग्री खरीदनी हो या रेलगाड़ी का समय पूछना हो, सही शब्दों का चुनाव आवश्यक है।",
            "examples": [
                {"text": "कृपया मुझे इस पुस्तक का मूल्य बताएँ।", "translation": "बाज़ार में मूल्य पूछने का वाक्य", "audio_url": ""},
                {"text": "क्या आप मुझे रास्ता बताने में सहायता करेंगे?", "translation": "मार्गदर्शन हेतु नम्र निवेदन", "audio_url": ""},
                {"text": "अगली रेलगाड़ी कितने बजे प्रस्थान करेगी?", "translation": "यातायात संबंधी पूछताछ", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "संवाद", "translation": "बातचीत", "meaning": "दो या अधिक व्यक्तियों के बीच विचार-विमर्श", "example": "सार्थक संवाद से समस्या हल होती है।"},
                {"word": "प्रस्थान", "translation": "रवानगी", "meaning": "किसी स्थान से आगे की यात्रा आरंभ करना", "example": "बस का प्रस्थान समय पर हुआ।"}
            ],
            "xp_reward": 40,
            "quizzes": [
                {"quiz_type": "mcq", "question": "मार्ग पूछने के लिए सबसे विनम्र वाक्य कौन सा है?", "options": ["कृपया मुझे रास्ता बताने में सहायता करें।", "जल्दी रास्ता बताओ!", "हटो यहाँ से!", "तुम कहाँ जा रहे हो?"], "correct_answer": "कृपया मुझे रास्ता बताने में सहायता करें।", "explanation": "'कृपया' शब्द संवाद में आदर जोड़ता है।", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 6,
            "title": "व्याकरण: संज्ञा, सर्वनाम, विशेषण और काल",
            "description": "हिंदी व्याकरण के मुख्य घटकों और तीनों कालों (भूत, वर्तमान, भविष्य) का गहन अध्ययन।",
            "category": "Grammar",
            "level": "Advanced",
            "reading_material": "व्याकरण भाषा का प्राणतत्व है। संज्ञा किसी व्यक्ति, वस्तु या स्थान का नाम है। सर्वनाम संज्ञा के स्थान पर प्रयुक्त होता है। विशेषण संज्ञा की विशेषता बताता है। काल क्रिया के होने के समय (भूतकाल, वर्तमानकाल, भविष्यतकाल) का ज्ञान कराता है।",
            "examples": [
                {"text": "परिश्रमी विद्यार्थी ने कल उत्कृष्ट निबंध लिखा था।", "translation": "भूतकाल का उदाहरण वाक्य", "audio_url": ""},
                {"text": "वह प्रतिदिन नई भाषा सीखता है।", "translation": "वर्तमानकाल का उदाहरण वाक्य", "audio_url": ""},
                {"text": "हम सब मिलकर समाज को साक्षर बनाएँगे।", "translation": "भविष्यतकाल का संकल्प वाक्य", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "संज्ञा", "translation": "नाम", "meaning": "किसी व्यक्ति, वस्तु या भाव का नाम", "example": "'दिल्ली' और 'किताब' संज्ञा शब्द हैं।"},
                {"word": "विशेषण", "translation": "गुण", "meaning": "संज्ञा की विशेषता बताने वाला शब्द", "example": "'परिश्रमी' शब्द विशेषण है।"}
            ],
            "xp_reward": 50,
            "quizzes": [
                {"quiz_type": "mcq", "question": "'हम कल दिल्ली जाएँगे' वाक्य किस काल में है?", "options": ["भविष्यतकाल", "भूतकाल", "वर्तमानकाल", "अपूर्ण भूतकाल"], "correct_answer": "भविष्यतकाल", "explanation": "'जाएँगे' क्रिया से आने वाले समय (भविष्य) का बोध होता है।", "difficulty": "Medium", "points": 10}
            ]
        }
    ],

    "Tamil": [
        {
            "order_index": 1,
            "title": "தமிழ் எழுத்துக்களும் ஒலிகளும்",
            "description": "உயிர் எழுத்துக்கள் (12) மற்றும் மெய் எழுத்துக்கள் (18) ஆகியவற்றின் தூய உச்சரிப்பும் வடிவமும்.",
            "category": "Alphabet",
            "level": "Beginner",
            "reading_material": "தமிழ் மொழி உலகின் தொன்மையான செம்மொழிகளில் ஒன்றாகும். தமிழ் எழுத்துக்களில் 12 உயிர் எழுத்துக்களும் (அ முதல் ஔ வரை), 18 மெய் எழுத்துக்களும் (க் முதல் ன் வரை), ஒரு ஆய்த எழுத்தும் (ஃ) உள்ளன. இவை இணைந்து 216 உயிர்மெய் எழுத்துக்களாக மலர்கின்றன.",
            "examples": [
                {"text": "அ - அம்மா", "translation": "உயிர் எழுத்து 'அ' • அன்பின் வடிவம்", "audio_url": ""},
                {"text": "ஆ - ஆடு", "translation": "உயிர் எழுத்து 'ஆ' • சாதுவான விலங்கு", "audio_url": ""},
                {"text": "இ - இலை", "translation": "உயிர் எழுத்து 'இ' • பசுமையான தாவர உறுப்பு", "audio_url": ""},
                {"text": "ஈ - ஈட்டி", "translation": "உயிர் எழுத்து 'ஈ' • கூர்மையான கருவி", "audio_url": ""},
                {"text": "உ - உலகம்", "translation": "உயிர் எழுத்து 'உ' • பூமி மற்றும் மக்கள்", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "அம்மா", "translation": "தாய்", "meaning": "அன்பு செலுத்தும் பெற்ற தாய்", "example": "அம்மா சுவையான உணவு சமைத்தார்."},
                {"word": "நூல்", "translation": "புத்தகம்", "meaning": "அறிவை வளர்க்கும் ஏடு", "example": "தினமும் நல்ல நூல் வாசிப்போம்."},
                {"word": "கல்வி", "translation": "அறிவு", "meaning": "வாழ்க்கைக்கு வழிகாட்டும் நல் அறிவு", "example": "கல்வி மனிதனை உயர்த்தும்."}
            ],
            "xp_reward": 20,
            "quizzes": [
                {"quiz_type": "mcq", "question": "தமிழ் உயிர் எழுத்துக்களின் எண்ணிக்கை எத்தனை?", "options": ["12", "18", "216", "30"], "correct_answer": "12", "explanation": "தமிழில் அ முதல் ஔ வரை 12 உயிர் எழுத்துக்கள் உள்ளன.", "difficulty": "Easy", "points": 10},
                {"quiz_type": "mcq", "question": "முதல் உயிர் எழுத்து எது?", "options": ["அ", "ஆ", "க்", "இ"], "correct_answer": "அ", "explanation": "'அ' தமிழ் எழுத்துக்களின் முதல் எழுத்து.", "difficulty": "Easy", "points": 10},
                {"quiz_type": "sound", "question": "ஒலியை அடையாளம் காணவும் 🔊: 'அம்மா' சொல்லின் முதல் எழுத்து எது?", "options": ["அ", "இ", "உ", "எ"], "correct_answer": "அ", "explanation": "'அம்மா' சொல் 'அ' என்ற உயிர் எழுத்தில் தொடங்குகிறது.", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 2,
            "title": "அன்றாட பயன்பாட்டுச் சொற்களும் வணக்கமும்",
            "description": "வணக்கம், நன்றி, குடும்ப உறவுகள் மற்றும் சமூக நல்வாழ்வுச் சொற்கள்.",
            "category": "Words",
            "level": "Beginner",
            "reading_material": "இனிய சொற்களைப் பேசுவது மனித உறவுகளைப் பலப்படுத்தும். தமிழில் 'வணக்கம்', 'நன்றி', 'நல்வரவு' போன்ற மரியாதைச் சொற்கள் அன்றாட வாழ்வில் பெரும் மதிப்பைப் பெற்றுள்ளன.",
            "examples": [
                {"text": "வணக்கம், நீங்கள் நலமாக இருக்கிறீர்களா?", "translation": "மரியாதையான நலம் விசாரிப்பு", "audio_url": ""},
                {"text": "உங்கள் உதவிக்கு மிக்க நன்றி.", "translation": "நன்றி தெரிவிக்கும் வாக்கியம்", "audio_url": ""},
                {"text": "காலை வணக்கம்! இனிய நாளாக அமையட்டும்.", "translation": "காலை நேர வாழ்த்து", "audio_url": ""},
                {"text": "எங்கள் இல்லத்திற்கு நல்வரவு.", "translation": "விருந்தினர் வரவேற்பு", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "வணக்கம்", "translation": "முகமன்", "meaning": "இரு கைகூப்பித் தெரிவிக்கும் நல் வாழ்த்து", "example": "பெரியவர்களுக்கு வணக்கம் செலுத்துவோம்."},
                {"word": "நன்றி", "translation": "மகிழ்ச்சி", "meaning": "உதவிக்குத் தெரிவிக்கும் சொல்", "example": "உதவிய நண்பருக்கு நன்றி கூறினேன்."}
            ],
            "xp_reward": 25,
            "quizzes": [
                {"quiz_type": "mcq", "question": "தமிழில் உதவி செய்தவருக்கு என்ன சொல்வோம்?", "options": ["நன்றி", "போய் வாருங்கள்", "நில்லுங்கள்", "பார்க்கலாம்"], "correct_answer": "நன்றி", "explanation": "உதவிக்கு நன்றி சொல்வது நற்பண்பு.", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 3,
            "title": "எளிய வாக்கிய அமைப்பு (எழுவாய் + செயப்படுபொருள் + பயனிலை)",
            "description": "தமிழில் தெளிவான மற்றும் சரியான வாக்கியங்களை அமைக்கும் முறையைக் கற்றல்.",
            "category": "Sentences",
            "level": "Beginner",
            "reading_material": "தமிழ் வாக்கிய அமைப்பில் பொதுவாக 'எழுவாய் + செயப்படுபொருள் + பயனிலை' என்ற வரிசை அமையும். செயலைச் செய்பவர் எழுவாய், செயலுக்குரிய பொருள் செயப்படுபொருள், வினையை முடிப்பது பயனிலை ஆகும். எடுத்துக்காட்டு: 'முகிலன் புத்தகம் படித்தான்.'",
            "examples": [
                {"text": "முகிலன் புத்தகம் படித்தான்.", "translation": "எழுவாய்: முகிலன் • பொருள்: புத்தகம் • பயனிலை: படித்தான்", "audio_url": ""},
                {"text": "நாங்கள் நல்ல நீர் அருந்துகிறோம்.", "translation": "எழுவாய்: நாங்கள் • பொருள்: நீர் • பயனிலை: அருந்துகிறோம்", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "எழுவாய்", "translation": "வினைமுதல்", "meaning": "வாக்கியத்தில் செயலைச் செய்யும் முதன்மைப் பெயர்", "example": "எழுவாய் வாக்கியத்தின் தொடக்கத்தில் வரும்."},
                {"word": "பயனிலை", "translation": "வினைமுடிவு", "meaning": "வாக்கியத்தை நிறைவு செய்யும் வினைச்சொல்", "example": "பயனிலை வாக்கியத்தின் முடிவில் அமையும்."}
            ],
            "xp_reward": 30,
            "quizzes": [
                {"quiz_type": "mcq", "question": "'முகிலன் பாடம் படித்தான்' என்பதில் பயனிலை எது?", "options": ["படித்தான்", "முகிலன்", "பாடம்", "எதுவுமில்லை"], "correct_answer": "படித்தான்", "explanation": "'படித்தான்' என்பது வினையை முடிக்கும் பயனிலை.", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 4,
            "title": "வாசிப்புப் பயிற்சி: கிராம நூலகம்",
            "description": "சிற்றூரின் கல்வி வளர்ச்சி மற்றும் நூலகப் பயன்பாடு குறித்த வாசிப்புப் பத்தி.",
            "category": "Reading",
            "level": "Intermediate",
            "reading_material": "சோழவந்தான் கிராமத்தில் புதிய பொது நூலகம் ஒன்று தொடங்கப்பட்டுள்ளது. அங்கு நாளிதழ்கள், வரலாற்று நூல்கள் மற்றும் கணினி வசதிகள் உள்ளன. மாலை வேளையில் மாணவர்கள் ஆர்வத்துடன் கல்வி கற்கின்றனர். வாசிப்புப் பழக்கம் கிராமத்து மக்களின் சிந்தனையை உயர்த்துகிறது.",
            "examples": [
                {"text": "நூலகத்தில் அனைத்துத் தரப்பினரும் பயன் பெறுகின்றனர்.", "translation": "பொது நூலகத்தின் பயன்", "audio_url": ""},
                {"text": "வாசிப்புப் பழக்கம் சிந்தனையை உயர்த்துகிறது.", "translation": "கல்வியின் முக்கியத்துவம்", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "நூலகம்", "translation": "ஏடகம்", "meaning": "நூல்கள் சேமித்து வைக்கப்பட்டுள்ள இடம்", "example": "நூலகத்திற்குச் சென்று வாசிப்போம்."},
                {"word": "சிந்தனை", "translation": "அறிவு", "meaning": "ஆழ்ந்து சிந்திக்கும் மன ஆற்றல்", "example": "நல்ல நூல்கள் உயரிய சிந்தனையைத் தரும்."}
            ],
            "xp_reward": 35,
            "quizzes": [
                {"quiz_type": "mcq", "question": "கிராமத்தில் தொடங்கப்பட்டது எது?", "options": ["பொது நூலகம்", "வணிக வளாகம்", "விளையாட்டரங்கம்", "திரையரங்கம்"], "correct_answer": "பொது நூலகம்", "explanation": "பத்தியின்படி கிராமத்தில் நூலகம் தொடங்கப்பட்டுள்ளது.", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 5,
            "title": "தினசரி உரையாடல்களும் பயன்பாடும்",
            "description": "அங்காடி, பேருந்து நிலையம் மற்றும் பொது இடங்களில் தன்னம்பிக்கையுடன் உரையாடுதல்.",
            "category": "Conversation",
            "level": "Intermediate",
            "reading_material": "சமூகத்தில் தெளிவான உரையாடல் திறமை அனைவராலும் போற்றப்படுகிறது. பொது இடங்களில் பணிவுடன் பேசுவது காரியங்களை எளிதில் நிறைவேற்ற உதவும்.",
            "examples": [
                {"text": "தயவுசெய்து இந்த புத்தகத்தின் விலையைக் கூறுங்கள்.", "translation": "அங்காடியில் விசாரிக்கும் முறை", "audio_url": ""},
                {"text": "அடுத்த பேருந்து எப்போது புறப்படும்?", "translation": "பேருந்து நிலையத்தில் கேட்கும் வினா", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "உரையாடல்", "translation": "பேச்சு", "meaning": "இருவருக்கு இடையே நிகழும் கருத்துப் பரிமாற்றம்", "example": "இனிய உரையாடல் மகிழ்வைத் தரும்."}
            ],
            "xp_reward": 40,
            "quizzes": [
                {"quiz_type": "mcq", "question": "பயணத்தின் போது நேரம் கேட்கும் சரியான வாக்கியம் எது?", "options": ["அடுத்த பேருந்து எப்போது புறப்படும்?", "விரைவாகப் போ!", "எங்கே போகிறாய்?", "நில்லுங்கள்!"], "correct_answer": "அடுத்த பேருந்து எப்போது புறப்படும்?", "explanation": "நேரத்தை அறிய இதுவே சரியான வாக்கியம்.", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 6,
            "title": "இலக்கணம்: பெயர்ச்சொல், வினைச்சொல் மற்றும் காலங்கள்",
            "description": "இறந்தகாலம், நிகழ்காலம் மற்றும் எதிர்கால வாக்கியங்களை ஆழமாகக் கற்றல்.",
            "category": "Grammar",
            "level": "Advanced",
            "reading_material": "இலக்கணம் மொழியின் சட்டமாகும். பெயர்ச்சொல் ஒன்றன் பெயரைக் குறிக்கும் (மரம், ஊர்). வினைச்சொல் தொழிலைக் குறிக்கும் (நடந்தான், பாடினான்). காலம் மூன்று வகைப்படும்: இறந்தகாலம் (செய்து முடிந்தது), நிகழ்காலம் (நிகழ்வது), எதிர்காலம் (நிகழவிருப்பது).",
            "examples": [
                {"text": "மாணவன் நேற்று தேர்வை நன்றாக எழுதினான்.", "translation": "இறந்தகால வாக்கியம்", "audio_url": ""},
                {"text": "அவள் தினமும் புதிய நூல்களை வாசிக்கிறாள்.", "translation": "நிகழ்கால வாக்கியம்", "audio_url": ""},
                {"text": "நாம் அனைவரும் வெற்றி பெறுவோம்.", "translation": "எதிர்கால வாக்கியம்", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "காலம்", "translation": "பொழுது", "meaning": "தொழில் நிகழ்ந்த நேரம் (இறப்பு, நிகழ்வு, எதிர்வு)", "example": "காலமறிந்து செயல்பட வேண்டும்."}
            ],
            "xp_reward": 50,
            "quizzes": [
                {"quiz_type": "mcq", "question": "'நாம் வெற்றி பெறுவோம்' என்பது எந்தக் காலம்?", "options": ["எதிர்காலம்", "இறந்தகாலம்", "நிகழ்காலம்", "எதுவுமில்லை"], "correct_answer": "எதிர்காலம்", "explanation": "'பெறுவோம்' என்ற சொல் இனி நிகழவிருக்கும் எதிர்காலத்தைக் காட்டுகிறது.", "difficulty": "Medium", "points": 10}
            ]
        }
    ],

    "Telugu": [
        {
            "order_index": 1,
            "title": "అక్షరమాల మరియు మూల ధ్వనులు",
            "description": "తెలుగు అచ్చులు (16) మరియు హల్లులు (36) యొక్క స్పష్టమైన ఉచ్చారణ మరియు అక్షర రూపాలు.",
            "category": "Alphabet",
            "level": "Beginner",
            "reading_material": "తెలుగు భాషను ఇటాలియన్ ఆఫ్ ది ఈస్ట్ అని పిలుస్తారు. తెలుగు అక్షరమాలలో 16 అచ్చులు (అ నుండి అః వరకు), 36 హల్లులు (క నుండి ఱ వరకు) ఉంటాయి. తెలుగులో ప్రతి అక్షరానికి నిర్దిష్టమైన ధ్వని ఉంటుంది.",
            "examples": [
                {"text": "అ - అమ్మ", "translation": "అచ్చు 'అ' • ప్రేమమూర్తి", "audio_url": ""},
                {"text": "ఆ - ఆవు", "translation": "అచ్చు 'ఆ' • సాధు జంతువు", "audio_url": ""},
                {"text": "ఇ - ఇల్లు", "translation": "అచ్చు 'ఇ' • నివాస గృహం", "audio_url": ""},
                {"text": "ఈ - ఈగ", "translation": "అచ్చు 'ఈ' • చిన్న కీటకం", "audio_url": ""},
                {"text": "ఉ - ఉడుత", "translation": "అచ్చు 'ఉ' • చురుకైన జీవి", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "అమ్మ", "translation": "తల్లి", "meaning": "జన్మనిచ్చిన కన్నతల్లి", "example": "అమ్మ ప్రేమ అమూల్యమైనది."},
                {"word": "పుస్తకం", "translation": "గ్రంథం", "meaning": "జ్ఞానాన్ని అందించే గ్రంథం", "example": "రోజూ మంచి పుస్తకం చదవాలి."}
            ],
            "xp_reward": 20,
            "quizzes": [
                {"quiz_type": "mcq", "question": "తెలుగు అక్షరమాలలో మొదటి అచ్చు ఏది?", "options": ["అ", "ఆ", "క", "ఇ"], "correct_answer": "అ", "explanation": "'అ' అనేది తెలుగు వర్ణమాలలో ప్రథమ అక్షరం.", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 2,
            "title": "నిత్య జీవిత పదాలు మరియు మర్యాద పూర్వక సంభాషణ",
            "description": "నమస్కారం, ధన్యవాదాలు మరియు కుటుంబ సంబంధిత పదాల సద్వినియోగం.",
            "category": "Words",
            "level": "Beginner",
            "reading_material": "మంచి మాటలు సమాజంలో గౌరవాన్ని పెంచుతాయి. 'నమస్కారం', 'ధన్యవాదాలు', 'స్వాగతం' వంటి పదాలు రోజువారీ సంభాషణలో ఆప్యాయతను నింపుతాయి.",
            "examples": [
                {"text": "నమస్కారం, మీరు ఎలా ఉన్నారు?", "translation": "మర్యాదపూర్వక కుశల ప్రశ్న", "audio_url": ""},
                {"text": "మీ సహాయానికి చాలా ధన్యవాదాలు.", "translation": "కృతజ్ఞతా భావం", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "నమస్కారం", "translation": "వందనం", "meaning": "చేతులు జోడించి చేసే గౌరవ వందనం", "example": "పెద్దలకు నమస్కారం చేయాలి."}
            ],
            "xp_reward": 25,
            "quizzes": [
                {"quiz_type": "mcq", "question": "కృతజ్ఞత తెలపడానికి ఏ పదం వాడతాము?", "options": ["ధన్యవాదాలు", "వెళ్లిరండి", "ఆగండి", "వద్దు"], "correct_answer": "ధన్యవాదాలు", "explanation": "సహాయం పొందినప్పుడు ధన్యవాదాలు చెబుతాము.", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 3,
            "title": "సరళ వాక్యాల నిర్మాణం (కర్త + కర్మ + క్రియ)",
            "description": "తెలుగులో స్పష్టమైన మరియు సరైన వాక్యాలను నిర్మించడం.",
            "category": "Sentences",
            "level": "Beginner",
            "reading_material": "తెలుగు వాక్య నిర్మాణంలో కర్త మొదట, కర్మ మధ్యలో, క్రియ చివరన వస్తాయి. ఉదాహరణ: 'రాము పుస్తకం చదివాడు.'",
            "examples": [
                {"text": "రాము పుస్తకం చదివాడు.", "translation": "కర్త: రాము • కర్మ: పుస్తకం • క్రియ: చదివాడు", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "కర్త", "translation": "చేసేవాడు", "meaning": "పనిని చేసే వ్యక్తి", "example": "వాక్యంలో కర్త ప్రధానం."}
            ],
            "xp_reward": 30,
            "quizzes": [
                {"quiz_type": "mcq", "question": "'రాము పుస్తకం చదివాడు' లో క్రియ ఏది?", "options": ["చదివాడు", "రాము", "పుస్తకం", "ఏదీ కాదు"], "correct_answer": "చదివాడు", "explanation": "'చదివాడు' అనేది పనిని తెలిపే క్రియ.", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 4,
            "title": "పఠనాభ్యాసం: గ్రామ గ్రంథాలయం",
            "description": "గ్రామీణ విజ్ఞాన వికాసంపై పఠన పాఠం.",
            "category": "Reading",
            "level": "Intermediate",
            "reading_material": "రామాపురం గ్రామంలో ఒక చక్కని గ్రంథాలయం ఉంది. అక్కడ పిల్లలు, పెద్దలు రోజూ వార్తాపత్రికలు, పుస్తకాలు చదువుతారు. చదువు వల్ల ఊరి ప్రజల ఆలోచనా సరళి మెరుగుపడింది.",
            "examples": [
                {"text": "గ్రంథాలయం ప్రజల విజ్ఞానాన్ని పెంచుతుంది.", "translation": "గ్రామ వికాసం", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "గ్రంథాలయం", "translation": "పుస్తకాల నిలయం", "meaning": "పుస్తకాలు భద్రపరిచే చోటు", "example": "గ్రంథాలయంలో నిశ్శబ్దంగా చదవాలి."}
            ],
            "xp_reward": 35,
            "quizzes": [
                {"quiz_type": "mcq", "question": "గ్రామంలో అందరూ చదువుకోవడానికి ఏముంది?", "options": ["గ్రంథాలయం", "సినిమా హాల్", "షాపింగ్ మాల్", "ఫ్యాక్టరీ"], "correct_answer": "గ్రంథాలయం", "explanation": "గ్రామంలో గ్రంథాలయం ఉంది.", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 5,
            "title": "దైనందిన సంభాషణలు",
            "description": "సంత, ప్రయాణ కేంద్రాలు మరియు కార్యాలయాల్లో ధైర్యంగా సంభాషించడం.",
            "category": "Conversation",
            "level": "Intermediate",
            "reading_material": "నిత్య జీవితంలో మృదువైన సంభాషణ మనకు ఎన్నో విజయాలను చేకూరుస్తుంది.",
            "examples": [
                {"text": "దయచేసి ఈ చిరునామా ఎక్కడుందో చెబుతారా?", "translation": "మర్యాదపూర్వక ప్రశ్న", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "సంభాషణ", "translation": "మాటలు", "meaning": "ఇద్దరి మధ్య జరిగే చర్చ", "example": "మంచి సంభాషణ ఆనందాన్ని ఇస్తుంది."}
            ],
            "xp_reward": 40,
            "quizzes": [
                {"quiz_type": "mcq", "question": "సహాయం అడగడానికి సరైన వాక్యం ఏది?", "options": ["దయచేసి నాకు సహాయం చేస్తారా?", "నా పని చేయ్!", "నువ్వు ఎవరు?", "వెళ్లిపో!"], "correct_answer": "దయచేసి నాకు సహాయం చేస్తారా?", "explanation": "ఇది మర్యాదపూర్వకమైన వాక్యం.", "difficulty": "Easy", "points": 10}
            ]
        },
        {
            "order_index": 6,
            "title": "వ్యాకరణం: నామవాచకం, సర్వనామం, క్రియ మరియు కాలాలు",
            "description": "భూత, వర్తమాన, భవిష్యత్ కాలాల వాక్య నిర్మాణం.",
            "category": "Grammar",
            "level": "Advanced",
            "reading_material": "వ్యాకరణం భాషకు సౌందర్యాన్ని ఇస్తుంది. కాలాలు మూడు: భూతకాలం (జరిగినది), వర్తమాన కాలం (జరుగుతున్నది), భవిష్యత్ కాలం (జరగబోయేది).",
            "examples": [
                {"text": "మేము రేపు పరీక్ష రాస్తాము.", "translation": "భవిష్యత్ కాల వాక్యం", "audio_url": ""}
            ],
            "vocabulary_cards": [
                {"word": "కాలము", "translation": "సమయము", "meaning": "పని జరిగిన సమయం", "example": "సమయం చాలా విలువైనది."}
            ],
            "xp_reward": 50,
            "quizzes": [
                {"quiz_type": "mcq", "question": "'మేము రేపు వస్తాము' ఏ కాలం?", "options": ["భవిష్యత్ కాలం", "భూతకాలం", "వర్తమాన కాలం", "ఏదీ కాదు"], "correct_answer": "భవిష్యత్ కాలం", "explanation": "రాబోయే సమయాన్ని సూచించేది భవిష్యత్ కాలం.", "difficulty": "Medium", "points": 10}
            ]
        }
    ]
}

# Define datasets for Kannada, Malayalam, Marathi, Gujarati, Bengali, Punjabi
KANNADA_LESSONS = [
    {
        "order_index": 1, "title": "ಅಕ್ಷರಮಾಲೆ ಮತ್ತು ಮೂಲ ಧ್ವನಿಗಳು", "description": "ಕನ್ನಡ ಸ್ವರಗಳು (14) ಮತ್ತು ವ್ಯಂಜನಗಳು (34) ಶುದ್ಧ ಉಚ್ಚಾರಣೆ.",
        "category": "Alphabet", "level": "Beginner",
        "reading_material": "ಕನ್ನಡ ಅಕ್ಷರಮಾಲೆಯು ಅತ್ಯಂತ ಸುಂದರ ಹಾಗೂ ವೈಜ್ಞಾನಿಕವಾಗಿದೆ. ಇದರಲ್ಲಿ 14 ಸ್ವರಗಳು (ಅ ಇಂದ ಔ) ಮತ್ತು 34 ವ್ಯಂಜನಗಳು (ಕ ಇಂದ ಳ) ಇವೆ.",
        "examples": [{"text": "ಅ - ಅರಸ", "translation": "ಸ್ವರ 'ಅ' • ನಾಡಿನ ದೊರೆ", "audio_url": ""}, {"text": "ಆ - ಆನೆ", "translation": "ಸ್ವರ 'ಆ' • ಬೃಹತ್ ಪ್ರಾಣಿ", "audio_url": ""}],
        "vocabulary_cards": [{"word": "ಅರಸ", "translation": "ರಾಜ", "meaning": "ನಾಡನ್ನಾಳುವ ದೊರೆ", "example": "ಅರಸನು ಪ್ರಜೆಗಳನ್ನು ಪ್ರೀತಿಸುತ್ತಿದ್ದನು."}, {"word": "ಪುಸ್ತಕ", "translation": "ಗ್ರಂಥ", "meaning": "ಜ್ಞಾನವನ್ನು ಕೊಡುವ ಹೊತ್ತಿಗೆ", "example": "ದಿನವೂ ಪುಸ್ತಕ ಓದಿರಿ."}],
        "xp_reward": 20, "quizzes": [{"quiz_type": "mcq", "question": "ಕನ್ನಡ ವರ್ಣಮಾಲೆಯ ಮೊದಲ ಅಕ್ಷರ ಯಾವುದು?", "options": ["ಅ", "ಆ", "ಕ", "ಇ"], "correct_answer": "ಅ", "explanation": "'ಅ' ಕನ್ನಡದ ಪ್ರಥಮ ಸ್ವರಾಕ್ಷರ.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 2, "title": "ದೈನಂದಿನ ಉಪಯುಕ್ತ ಪದಗಳು", "description": "ನಮಸ್ಕಾರ, ಧನ್ಯವಾದಗಳು ಮತ್ತು ಮನೆ-ಕುಟುಂಬದ ಪದಗಳು.",
        "category": "Words", "level": "Beginner",
        "reading_material": "ಶಿಷ್ಟಾಚಾರದ ಮಾತುಗಳು ಬಾಂಧವ್ಯವನ್ನು ಹೆಚ್ಚಿಸುತ್ತವೆ. 'ನಮಸ್ಕಾರ', 'ಧನ್ಯವಾದ', 'ಸ್ವಾಗತ' ಪದಗಳು ದೈನಂದಿನ ಗೌರವದ ಸಂಕೇತ.",
        "examples": [{"text": "ನಮಸ್ಕಾರ, ನೀವು ಹೇಗಿದ್ದೀರಿ?", "translation": "ಕುಶಲ ವಿಚಾರಣೆ", "audio_url": ""}, {"text": "ನಿಮ್ಮ ಸಹಾಯಕ್ಕೆ ಧನ್ಯವಾದಗಳು.", "translation": "ಕೃತಜ್ಞತೆ", "audio_url": ""}],
        "vocabulary_cards": [{"word": "ನಮಸ್ಕಾರ", "translation": "ವಂದನೆ", "meaning": "ಗೌರವ ಪೂರ್ವಕ ವಂದನೆ", "example": "ಗುರುಗಳಿಗೆ ನಮಸ್ಕಾರ ಮಾಡಿರಿ."}],
        "xp_reward": 25, "quizzes": [{"quiz_type": "mcq", "question": "ಸಹಾಯ ಮಾಡಿದಾಗ ಏನು ಹೇಳಬೇಕು?", "options": ["ಧನ್ಯವಾದಗಳು", "ಹೋಗಿ ಬನ್ನಿ", "ನಿಲ್ಲು", "ಬೇಡ"], "correct_answer": "ಧನ್ಯವಾದಗಳು", "explanation": "ಕೃತಜ್ಞತೆ ಸಲ್ಲಿಸಲು ಧನ್ಯವಾದ ಹೇಳುತ್ತೇವೆ.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 3, "title": "ಸರಳ ವಾಕ್ಯ ರಚನೆ (ಕರ್ತೃ + ಕರ್ಮ + ಕ್ರಿಯಾಪದ)", "description": "ಕನ್ನಡದಲ್ಲಿ ಸ್ಪಷ್ಟ ವಾಕ್ಯಗಳನ್ನು ರಚಿಸುವುದು.",
        "category": "Sentences", "level": "Beginner",
        "reading_material": "ಕನ್ನಡ ವಾಕ್ಯದಲ್ಲಿ ಕರ್ತೃ ಮೊದಲು, ಕರ್ಮ ನಡುವೆ ಮತ್ತು ಕ್ರಿಯಾಪದ ಕೊನೆಯಲ್ಲಿ ಬರುತ್ತದೆ. ಉದಾಹರಣೆ: 'ರಾಜು ಪುಸ್ತಕ ಓದಿದನು.'",
        "examples": [{"text": "ರಾಜು ಪುಸ್ತಕ ಓದಿದನು.", "translation": "ಕರ್ತೃ: ರಾಜು • ಕರ್ಮ: ಪುಸ್ತಕ • ಕ್ರಿಯಾಪದ: ಓದಿದನು", "audio_url": ""}],
        "vocabulary_cards": [{"word": "ಕ್ರಿಯಾಪದ", "translation": "ಕೆಲಸ", "meaning": "ಕೆಲಸವನ್ನು ಸೂಚಿಸುವ ಪದ", "example": "'ಓದಿದನು' ಕ್ರಿಯಾಪದವಾಗಿದೆ."}],
        "xp_reward": 30, "quizzes": [{"quiz_type": "mcq", "question": "'ರಾಜು ಪುಸ್ತಕ ಓದಿದನು' ವಾಕ್ಯದಲ್ಲಿ ಕ್ರಿಯಾಪದ ಯಾವುದು?", "options": ["ಓದಿದನು", "ರಾಜು", "ಪುಸ್ತಕ", "ಯಾವುದೂ ಅಲ್ಲ"], "correct_answer": "ಓದಿದನು", "explanation": "'ಓದಿದನು' ಕ್ರಿಯೆಯನ್ನು ಸೂಚಿಸುತ್ತದೆ.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 4, "title": "ಓದುವ ಅಭ್ಯಾಸ: ಗ್ರಾಮೀಣ ಗ್ರಂಥಾಲಯ", "description": "ಗ್ರಾಮದ ಪ್ರಗತಿ ಮತ್ತು ವಾಚನಾಲಯ ಕುರಿತ ಪಾಠ.",
        "category": "Reading", "level": "Intermediate",
        "reading_material": "ಶಾಂತಿನಗರ ಗ್ರಾಮದಲ್ಲಿ ಸುಂದರ ಗ್ರಂಥಾಲಯವಿದೆ. ಅಲ್ಲಿ ಪ್ರತಿದಿನ ಮಕ್ಕಳು, ಯುವಕರು ಪುಸ್ತಕಗಳನ್ನು ಓದಿ ಜ್ಞಾನ ಬೆಳೆಸಿಕೊಳ್ಳುತ್ತಾರೆ.",
        "examples": [{"text": "ಗ್ರಂಥಾಲಯವು ಗ್ರಾಮದ ಬೆಳವಣಿಗೆಗೆ ಸಹಕಾರಿ.", "translation": "ಶಿಕ್ಷಣದ ಮಹತ್ವ", "audio_url": ""}],
        "vocabulary_cards": [{"word": "ಗ್ರಂಥಾಲಯ", "translation": "ವಾಚನಾಲಯ", "meaning": "ಪುಸ್ತಕಗಳ ಸಂಗ್ರಹ ತಾಣ", "example": "ದಿನಾಲೂ ಗ್ರಂಥಾಲಯಕ್ಕೆ ಹೋಗಿ."}],
        "xp_reward": 35, "quizzes": [{"quiz_type": "mcq", "question": "ಗ್ರಾಮದಲ್ಲಿ ಜ್ಞಾನಾರ್ಜನೆಗೆ ಏನಿದೆ?", "options": ["ಗ್ರಂಥಾಲಯ", "ಚಿತ್ರಮಂದಿರ", "ಕಾರ್ಖಾನೆ", "ಮಾರುಕಟ್ಟೆ"], "correct_answer": "ಗ್ರಂಥಾಲಯ", "explanation": "ಗ್ರಾಮದಲ್ಲಿ ಗ್ರಂಥಾಲಯವಿದೆ.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 5, "title": "ದೈನಂದಿನ ಸಂಭಾಷಣೆಗಳು", "description": "ಮಾರುಕಟ್ಟೆ ಮತ್ತು ಪ್ರಯಾಣದಲ್ಲಿ ಸರಾಗ ಕನ್ನಡ ಸಂಭಾಷಣೆ.",
        "category": "Conversation", "level": "Intermediate",
        "reading_material": "ಸಹಜ ಸಂಭಾಷಣೆಯು ನಮ್ಮ ವ್ಯಕ್ತಿತ್ವವನ್ನು ಸುಂದರವಾಗಿಸುತ್ತದೆ.",
        "examples": [{"text": "ದಯವಿಟ್ಟು ನನಗೆ ದಾರಿ ತೋರಿಸುವಿರಾ?", "translation": "ವಿನಮ್ರ ವಿನಂತಿ", "audio_url": ""}],
        "vocabulary_cards": [{"word": "ಸಂಭಾಷಣೆ", "translation": "ಮಾತುಕತೆ", "meaning": "ಪರಸ್ಪರ ವಿಚಾರ ವಿನಿಮಯ", "example": "ಮಧುರ ಸಂಭಾಷಣೆ ಮುಖ್ಯ."}],
        "xp_reward": 40, "quizzes": [{"quiz_type": "mcq", "question": "ಮರ್ಯಾದೆಯಿಂದ ದಾರಿ ಕೇಳಲು ಸೂಕ್ತ ವಾಕ್ಯ ಯಾವುದು?", "options": ["ದಯವಿಟ್ಟು ದಾರಿ ತೋರಿಸಿ.", "ಬೇಗ ಹೇಳು!", "ನಿಲ್ಲು!", "ಯಾರು ನೀನು?"], "correct_answer": "ದಯವಿಟ್ಟು ದಾರಿ ತೋರಿಸಿ.", "explanation": "ಇದು ವಿನಮ್ರವಾದ ವಾಕ್ಯ.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 6, "title": "ವ್ಯಾಕರಣ: ನಾಮಪದ, ಕ್ರಿಯಾಪದ ಮತ್ತು ಕಾಲಗಳು", "description": "ಭೂತ, ವರ್ತಮಾನ, ಭವಿಷ್ಯತ್ ಕಾಲಗಳ ಪರಿಚಯ.",
        "category": "Grammar", "level": "Advanced",
        "reading_material": "ಕಾಲಗಳು ಮೂರು: ಭೂತಕಾಲ (ಕಳೆದದ್ದು), ವರ್ತಮಾನ ಕಾಲ (ನಡೆಯುತ್ತಿರುವುದು), ಭವಿಷ್ಯತ್ ಕಾಲ (ಮುಂದೆ ಆಗುವುದು).",
        "examples": [{"text": "ನಾವು ನಾಳೆ ಬೆಂಗಳೂರಿಗೆ ಹೋಗುತ್ತೇವೆ.", "translation": "ಭವಿಷ್ಯತ್ ಕಾಲ ವಾಕ್ಯ", "audio_url": ""}],
        "vocabulary_cards": [{"word": "ಕಾಲ", "translation": "ಸಮಯ", "meaning": "ಕೆಲಸ ನಡೆಯುವ ಸಮಯ", "example": "ಕಾಲ ಅಮೂಲ್ಯವಾದದ್ದು."}],
        "xp_reward": 50, "quizzes": [{"quiz_type": "mcq", "question": "'ನಾವು ನಾಳೆ ಬರುತ್ತೇವೆ' ಯಾವ ಕಾಲ?", "options": ["ಭವಿಷ್ಯತ್ ಕಾಲ", "ಭೂತಕಾಲ", "ವರ್ತಮಾನ ಕಾಲ", "ಯಾವುದೂ ಅಲ್ಲ"], "correct_answer": "ಭವಿಷ್ಯತ್ ಕಾಲ", "explanation": "ಮುಂದಿನ ಸಮಯ ಸೂಚಿಸುವುದು ಭವಿಷ್ಯತ್ ಕಾಲ.", "difficulty": "Medium", "points": 10}]
    }
]

MALAYALAM_LESSONS = [
    {
        "order_index": 1, "title": "അക്ഷരമാലയും ശബ്ദങ്ങളും", "description": "മലയാളം സ്വരാക്ഷരങ്ങളും (15) വ്യഞ്ജനാക്ഷരങ്ങളും (36).",
        "category": "Alphabet", "level": "Beginner",
        "reading_material": "മലയാള ഭാഷ മനോഹരമായ പദസമ്പത്താൽ സമ്പന്നമാണ്. മലയാളത്തിൽ 15 സ്വരാക്ഷരങ്ങളും 36 വ്യഞ്ജനാക്ഷരങ്ങളും ഉണ്ട്.",
        "examples": [{"text": "അ - അമ്മ", "translation": "സ്വരാക്ഷരം 'അ' • സ്നേഹസ്വരൂപിണി", "audio_url": ""}, {"text": "ആ - ആന", "translation": "സ്വരാക്ഷരം 'ആ' • വലിയ ജീവി", "audio_url": ""}],
        "vocabulary_cards": [{"word": "അമ്മ", "translation": "മാതാവ്", "meaning": "സ്നേഹം നൽകുന്ന മാതാവ്", "example": "അമ്മ ഭക്ഷണം നൽകി."}, {"word": "പുസ്തകം", "translation": "ഗ്രന്ഥം", "meaning": "അറിവ് നൽകുന്ന ഗ്രന്ഥം", "example": "നല്ല പുസ്തകം വായിക്കുക."}],
        "xp_reward": 20, "quizzes": [{"quiz_type": "mcq", "question": "മലയാള അക്ഷരമാലയിലെ ആദ്യ അക്ഷരം ഏത്?", "options": ["അ", "ആ", "ക", "ഇ"], "correct_answer": "അ", "explanation": "'അ' ആദ്യത്തെ സ്വരാക്ഷരമാണ്.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 2, "title": "നിത്യജീവിതത്തിലെ വാക്കുകൾ", "description": "നമസ്കാരം, നന്ദി, കുടുംബം തുടങ്ങിയ പദങ്ങൾ.",
        "category": "Words", "level": "Beginner",
        "reading_material": "മര്യാദയുള്ള സംസാരം സൗഹൃദം വളർത്തുന്നു. 'നമസ്കാരം', 'നന്ദി' തുടങ്ങിയ വാക്കുകൾ പരസ്പര ബഹുമാനം പ്രകടിപ്പിക്കുന്നു.",
        "examples": [{"text": "നമസ്കാരം, സുഖമാണോ?", "translation": "കുശലാന്വേഷണം", "audio_url": ""}, {"text": "വളരെ നന്ദി.", "translation": "കൃതജ്ഞത", "audio_url": ""}],
        "vocabulary_cards": [{"word": "നമസ്കാരം", "translation": "അഭിവാദ്യം", "meaning": "ആദരവ് പ്രകടിപ്പിക്കുന്ന വാക്ക്", "example": "മുതിർന്നവരെ നമസ്കരിക്കുക."}],
        "xp_reward": 25, "quizzes": [{"quiz_type": "mcq", "question": "സഹായത്തിന് നന്ദി പറയാൻ ഏത് വാക്ക് ഉപയോഗിക്കുന്നു?", "options": ["നന്ദി", "വരൂ", "പോകൂ", "വേണ്ട"], "correct_answer": "നന്ദി", "explanation": "നന്ദി കൃതജ്ഞത പ്രകടിപ്പിക്കുന്നു.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 3, "title": "ലളിതമായ വാക്യരചന (കർത്താവ് + കർമ്മം + ക്രിയ)", "description": "മലയാളത്തിൽ ശരിയായ വാക്യങ്ങൾ നിർമ്മിക്കാൻ പഠിക്കുക.",
        "category": "Sentences", "level": "Beginner",
        "reading_material": "മലയാള വാക്യത്തിൽ കർത്താവ് ആദ്യം, കർമ്മം മധ്യത്തിൽ, ക്രിയ ഒടുവിൽ വരുന്നു. ഉദാഹരണം: 'രാഹുൽ പുസ്തകം വായിച്ചു.'",
        "examples": [{"text": "രാഹുൽ പുസ്തകം വായിച്ചു.", "translation": "കർത്താവ്: രാഹുൽ • കർമ്മം: പുസ്തകം • ക്രിയ: വായിച്ചു", "audio_url": ""}],
        "vocabulary_cards": [{"word": "ക്രിയ", "translation": "പ്രവർത്തി", "meaning": "പ്രവൃത്തിയെ സൂചിപ്പിക്കുന്ന വാക്ക്", "example": "'വായിച്ചു' എന്നത് ക്രിയയാണ്."}],
        "xp_reward": 30, "quizzes": [{"quiz_type": "mcq", "question": "'രാഹുൽ പുസ്തകം വായിച്ചു' എന്നതിൽ ക്രിയ ഏത്?", "options": ["വായിച്ചു", "രാഹുൽ", "പുസ്തകം", "ഒന്നുമല്ല"], "correct_answer": "വായിച്ചു", "explanation": "'വായിച്ചു' എന്നത് ക്രിയയാണ്.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 4, "title": "വായനാ പരിശീലനം: ഗ്രാമ വായനശാല", "description": "ഗ്രാമത്തിലെ വായനശാലയും അറിവിന്റെ പ്രസക്തിയും.",
        "category": "Reading", "level": "Intermediate",
        "reading_material": "ഗ്രാമത്തിൽ നല്ലൊരു വായനശാലയുണ്ട്. അവിടെ എല്ലാവരും പുസ്തകങ്ങളും ദിനപത്രങ്ങളും വായിച്ച് അറിവ് സമ്പാദിക്കുന്നു.",
        "examples": [{"text": "വായനശാല ഗ്രാമത്തിന്റെ വിളക്കാണ്.", "translation": "വിജ്ഞാന കേന്ദ്രം", "audio_url": ""}],
        "vocabulary_cards": [{"word": "വായനശാല", "translation": "ഗ്രന്ഥശാല", "meaning": "പുസ്തകങ്ങൾ ഉള്ള സ്ഥലം", "example": "വായനശാലയിൽ പുസ്തകങ്ങൾ ഉണ്ട്."}],
        "xp_reward": 35, "quizzes": [{"quiz_type": "mcq", "question": "ഗ്രാമത്തിൽ അറിവ് നേടാൻ എവിടെ പോകുന്നു?", "options": ["വായനശാല", "തിയേറ്റർ", "ഫാക്ടറി", "മാർക്കറ്റ്"], "correct_answer": "വായനശാല", "explanation": "വായനശാലയിൽ പോകുന്നു.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 5, "title": "ദൈനംദിന സംഭാഷണങ്ങൾ", "description": "കടകളിലും യാത്രകളിലും ആത്മവിശ്വാസത്തോടെ സംസാരിക്കാം.",
        "category": "Conversation", "level": "Intermediate",
        "reading_material": "വ്യക്തമായ ആശയവിനിമയം കാര്യങ്ങൾ എളുപ്പമാക്കുന്നു.",
        "examples": [{"text": "ദയവായി വഴി പറഞ്ഞുതരുമോ?", "translation": "വിനീതമായ ചോദ്യം", "audio_url": ""}],
        "vocabulary_cards": [{"word": "സംഭാഷണം", "translation": "സംസാരം", "meaning": "ആശയവിനിമയം", "example": "നല്ല സംഭാഷണം സന്തോഷം നൽകുന്നു."}],
        "xp_reward": 40, "quizzes": [{"quiz_type": "mcq", "question": "വഴി ചോദിക്കാൻ അനുയോജ്യമായ വാക്യം ഏത്?", "options": ["ദയവായി വഴി പറഞ്ഞുതരുമോ?", "വേഗം പോ!", "നിൽക്കൂ!", "ആരാണ് നീ?"], "correct_answer": "ദയവായി വഴി പറഞ്ഞുതരുമോ?", "explanation": "ഇത് മാന്യമായ വാക്യമാണ്.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 6, "title": "വ്യാകരണം: നാമം, ക്രിയ, കാലങ്ങൾ", "description": "ഭൂതകാലം, വർത്തമാനകാലം, ഭാവികാലം.",
        "category": "Grammar", "level": "Advanced",
        "reading_material": "കാലങ്ങൾ മൂന്ന്: ഭൂതകാലം (കഴിഞ്ഞത്), വർത്തമാനകാലം (നടക്കുന്നത്), ഭാവികാലം (ഇനി നടക്കാനുള്ളത്).",
        "examples": [{"text": "ഞങ്ങൾ നാളെ യാത്ര പോകും.", "translation": "ഭാവികാല വാക്യം", "audio_url": ""}],
        "vocabulary_cards": [{"word": "കാലം", "translation": "സമയം", "meaning": "പ്രവർത്തി നടന്ന സമയം", "example": "സമയം വിലപ്പെട്ടതാണ്."}],
        "xp_reward": 50, "quizzes": [{"quiz_type": "mcq", "question": "'ഞങ്ങൾ നാളെ വരും' ഏത് കാലമാണ്?", "options": ["ഭാവികാലം", "ഭൂതകാലം", "വർത്തമാനകാലം", "ഒന്നുമല്ല"], "correct_answer": "ഭാവികാലം", "explanation": "ഇനി നടക്കാനിരിക്കുന്നതിനെ ഭാവികാലം എന്ന് പറയുന്നു.", "difficulty": "Medium", "points": 10}]
    }
]

MARATHI_LESSONS = [
    {
        "order_index": 1, "title": "वर्णमाला आणि ध्वनी", "description": "मराठी देवनागरी स्वर आणि व्यंजन अक्षरांची ओळख.",
        "category": "Alphabet", "level": "Beginner",
        "reading_material": "मराठी भाषा समृद्ध आणि गोड आहे. मराठी वर्णमालेत स्वर आणि व्यंजनांचा अचूक उच्चार असतो.",
        "examples": [{"text": "अ - अननस", "translation": "स्वर 'अ' • रसाळ फळ", "audio_url": ""}, {"text": "आ - आंबा", "translation": "स्वर 'आ' • फळांचा राजा", "audio_url": ""}],
        "vocabulary_cards": [{"word": "अननस", "translation": "फळ", "meaning": "एक गोड व रसाळ फळ", "example": "अननस आरोग्यासाठी चांगले असते."}, {"word": "पुस्तक", "translation": "ग्रंथ", "meaning": "ज्ञान देणारे साधन", "example": "दररोज पुस्तक वाचावे."}],
        "xp_reward": 20, "quizzes": [{"quiz_type": "mcq", "question": "मराठी वर्णमालेतील पहिला स्वर कोणता?", "options": ["अ", "आ", "क", "इ"], "correct_answer": "अ", "explanation": "'अ' हा मराठीतील पहिला स्वर आहे.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 2, "title": "दैनंदिन उपयुक्त शब्द", "description": "नमस्कार, धन्यवाद आणि घरातील संभाषण शब्द.",
        "category": "Words", "level": "Beginner",
        "reading_material": "गोड बोलण्याने समाजात आदर मिळतो. 'नमस्कार', 'धन्यवाद' हे आदरयुक्त शब्द आहेत.",
        "examples": [{"text": "नमस्कार, आपण कसे आहात?", "translation": "कुशल विचारपूस", "audio_url": ""}, {"text": "तुमचे मनापासून धन्यवाद.", "translation": "आभार", "audio_url": ""}],
        "vocabulary_cards": [{"word": "नमस्कार", "translation": "प्रणाम", "meaning": "हात जोडून केलेला आदर", "example": "मोठ्यांना नमस्कार करावा."}],
        "xp_reward": 25, "quizzes": [{"quiz_type": "mcq", "question": "आभार मानण्यासाठी कोणता शब्द वापरतात?", "options": ["धन्यवाद", "थांबा", "जा", "नको"], "correct_answer": "धन्यवाद", "explanation": "आभार मानण्यासाठी धन्यवाद म्हणतात.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 3, "title": "साधे वाक्य तयार करणे (कर्ता + कर्म + क्रियापद)", "description": "मराठीत योग्य वाक्यरचना करणे.",
        "category": "Sentences", "level": "Beginner",
        "reading_material": "मराठीत कर्ता प्रथम, कर्म मध्ये आणि क्रियापद शेवटी येते. उदाहरण: 'अमित पुस्तक वाचतो.'",
        "examples": [{"text": "अमित पुस्तक वाचतो.", "translation": "कर्ता: अमित • कर्म: पुस्तक • क्रियापद: वाचतो", "audio_url": ""}],
        "vocabulary_cards": [{"word": "क्रियापद", "translation": "कृती", "meaning": "वाक्य पूर्ण करणारा शब्द", "example": "'वाचतो' हे क्रियापद आहे."}],
        "xp_reward": 30, "quizzes": [{"quiz_type": "mcq", "question": "'अमित पुस्तक वाचतो' या वाक्यात क्रियापद कोणते?", "options": ["वाचतो", "अमित", "पुस्तक", "काही नाही"], "correct_answer": "वाचतो", "explanation": "'वाचतो' हे क्रिया दर्शवणारे क्रियापद आहे.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 4, "title": "वाचन सराव: गावचे वाचनालय", "description": "गावातील वाचनालय आणि अभ्यासाचा पाठ.",
        "category": "Reading", "level": "Intermediate",
        "reading_material": "गावात एक छान वाचनालय आहे. तिथे मुले व ज्येष्ठ नागरिक दररोज वृत्तपत्रे व पुस्तके वाचतात.",
        "examples": [{"text": "वाचनालयामुळे गावात ज्ञानाचा प्रसार होतो.", "translation": "ज्ञानाचे महत्त्व", "audio_url": ""}],
        "vocabulary_cards": [{"word": "वाचनालय", "translation": "ग्रंथालय", "meaning": "पुस्तके ठेवण्याची जागा", "example": "वाचनालयात शांतता ठेवावी."}],
        "xp_reward": 35, "quizzes": [{"quiz_type": "mcq", "question": "गावात वाचनासाठी काय आहे?", "options": ["वाचनालय", "सिनेमागृह", "कारखाना", "बाजार"], "correct_answer": "वाचनालय", "explanation": "गावात वाचनालय आहे.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 5, "title": "दैनंदिन संवाद", "description": "बाजार व प्रवासात मराठीत संवाद.",
        "category": "Conversation", "level": "Intermediate",
        "reading_material": "स्पष्ट संवादामुळे कामे सोपी होतात.",
        "examples": [{"text": "कृपया मला रस्ता सांगाल का?", "translation": "नम्र विनंती", "audio_url": ""}],
        "vocabulary_cards": [{"word": "संवाद", "translation": "चर्चा", "meaning": "दोन व्यक्तींमधील संभाषण", "example": "चांगला संवाद महत्त्वाचा असतो."}],
        "xp_reward": 40, "quizzes": [{"quiz_type": "mcq", "question": "रस्ता विचारण्यासाठी योग्य वाक्य कोणते?", "options": ["कृपया मला रस्ता सांगा.", "लवकर सांग!", "थांब!", "तू कोण आहेस?"], "correct_answer": "कृपया मला रस्ता सांगा.", "explanation": "हे नम्र वाक्य आहे.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 6, "title": "व्याकरण: नाम, सर्वनाम, क्रियापद आणि काळ", "description": "भूतकाळ, वर्तमानकाळ आणि भविष्यकाळ.",
        "category": "Grammar", "level": "Advanced",
        "reading_material": "काळ तीन प्रकारचे असतात: भूतकाळ (घडलेली घटना), वर्तमानकाळ (चालू वेळ), भविष्यकाळ (येणारा काळ).",
        "examples": [{"text": "आम्ही उद्या पुण्याला जाऊ.", "translation": "भविष्यकाळ वाक्य", "audio_url": ""}],
        "vocabulary_cards": [{"word": "काळ", "translation": "वेळ", "meaning": "कृती घडण्याची वेळ", "example": "वेळ खूप महत्त्वाची असते."}],
        "xp_reward": 50, "quizzes": [{"quiz_type": "mcq", "question": "'आम्ही उद्या खेळू' हा कोणता काळ आहे?", "options": ["भविष्यकाळ", "भूतकाळ", "वर्तमानकाळ", "काही नाही"], "correct_answer": "भविष्यकाळ", "explanation": "पुढील कृती दाखवणारा भविष्यकाळ असतो.", "difficulty": "Medium", "points": 10}]
    }
]

GUJARATI_LESSONS = [
    {
        "order_index": 1, "title": "મૂળાક્ષરો અને ધ્વનિ", "description": "ગુજરાતી કક્કો અને સ્વરોની સાચી ઓળખ.",
        "category": "Alphabet", "level": "Beginner",
        "reading_material": "ગુજરાતી ભાષા મીઠી અને સરળ છે. ગુજરાતીમાં સ્વરો અને વ્યંજનોનો ચોક્કસ ઉચ્ચાર હોય છે.",
        "examples": [{"text": "અ - અનાનસ", "translation": "સ્વર 'અ' • મીઠું ફળ", "audio_url": ""}, {"text": "આ - કેરી (આમ)", "translation": "સ્વર 'આ' • ફળોનો રાજા", "audio_url": ""}],
        "vocabulary_cards": [{"word": "અનાનસ", "translation": "ફળ", "meaning": "એક સ્વાદિષ્ટ ફળ", "example": "અનાનસ મીઠું હોય છે."}, {"word": "પુસ્તક", "translation": "ચોપડી", "meaning": "જ્ઞાન આપતું પુસ્તક", "example": "રોજ પુસ્તક વાંચવું જોઈએ."}],
        "xp_reward": 20, "quizzes": [{"quiz_type": "mcq", "question": "ગુજરાતી કક્કાનો પહેલો સ્વર કયો છે?", "options": ["અ", "આ", "ક", "ઇ"], "correct_answer": "અ", "explanation": "'અ' પ્રથમ સ્વર છે.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 2, "title": "દૈનિક ઉપયોગી શબ્દો", "description": "નમસ્તે, આભાર અને પરિવારના શબ્દો.",
        "category": "Words", "level": "Beginner",
        "reading_material": "મીઠું બોલવાથી સંબંધો મજબૂત બને છે. 'નમસ્તે', 'આભાર' શબ્દો આદર આપે છે.",
        "examples": [{"text": "નમસ્તે, તમે કેમ છો?", "translation": "ખબરઅંતર પૂછવા", "audio_url": ""}, {"text": "તમારો ખૂબ ખૂબ આભાર.", "translation": "કૃતજ્ઞતા", "audio_url": ""}],
        "vocabulary_cards": [{"word": "નમસ્તે", "translation": "પ્રણામ", "meaning": "હાથ જોડીને કરાતો પ્રણામ", "example": "વડીલોને નમસ્તે કરો."}],
        "xp_reward": 25, "quizzes": [{"quiz_type": "mcq", "question": "કોઈનો આભાર માનવા માટે શું કહેવાય?", "options": ["આભાર", "જાવ", "ઊભા રહો", "ના"], "correct_answer": "આભાર", "explanation": "આભાર માનવો એ સારી ટેવ છે.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 3, "title": "સરળ વાક્ય રચના (કર્તા + કર્મ + ક્રિયાપદ)", "description": "ગુજરાતીમાં વાક્ય બનાવવાની સાચી રીત.",
        "category": "Sentences", "level": "Beginner",
        "reading_material": "ગુજરાતીમાં કર્તા પહેલાં, કર્મ વચ્ચે અને ક્રિયાપદ છેલ્લે આવે છે. ઉદાહરણ: 'આરવ પુસ્તક વાંચે છે.'",
        "examples": [{"text": "આરવ પુસ્તક વાંચે છે.", "translation": "કર્તા: આરવ • કર્મ: પુસ્તક • ક્રિયાપદ: વાંચે છે", "audio_url": ""}],
        "vocabulary_cards": [{"word": "ક્રિયાપદ", "translation": "કામ", "meaning": "વાક્ય પૂરું કરતો શબ્દ", "example": "'વાંચે છે' ક્રિયાપદ છે."}],
        "xp_reward": 30, "quizzes": [{"quiz_type": "mcq", "question": "'આરવ પુસ્તક વાંચે છે' માં ક્રિયાપદ કયું છે?", "options": ["વાંચે છે", "આરવ", "પુસ્તક", "કોઈ નહીં"], "correct_answer": "વાંચે છે", "explanation": "'વાંચે છે' કામ દર્શાવે છે.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 4, "title": "વાંચન મહાવરો: ગામનું પુસ્તકાલય", "description": "ગામડાનું જ્ઞાનકેન્દ્ર અને પુસ્તકોનું મહત્વ.",
        "category": "Reading", "level": "Intermediate",
        "reading_material": "ગામમાં એક સરસ પુસ્તકાલય છે. ત્યાં બધા રોજ છાપાં અને પુસ્તકો વાંચવા આવે છે.",
        "examples": [{"text": "પુસ્તકાલયથી ગામનો વિકાસ થાય છે.", "translation": "જ્ઞાનનું મહત્વ", "audio_url": ""}],
        "vocabulary_cards": [{"word": "પુસ્તકાલય", "translation": "વાંચનાલય", "meaning": "પુસ્તકો રાખવાની જગ્યા", "example": "પુસ્તકાલયમાં શાંતિ રાખો."}],
        "xp_reward": 35, "quizzes": [{"quiz_type": "mcq", "question": "ગામમાં વાંચવા માટે શું છે?", "options": ["પુસ્તકાલય", "સિનેમા", "કારખાનું", "બજાર"], "correct_answer": "પુસ્તકાલય", "explanation": "ગામમાં પુસ્તકાલય છે.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 5, "title": "રોજિંદી વાતચીત", "description": "બજાર અને મુસાફરીમાં વાતચીત.",
        "category": "Conversation", "level": "Intermediate",
        "reading_material": "સ્પષ્ટ સંવાદથી કામ સરળ બને છે.",
        "examples": [{"text": "કૃપા કરીને મને રસ્તો બતાવશો?", "translation": "નમ્ર વિનંતી", "audio_url": ""}],
        "vocabulary_cards": [{"word": "વાતચીત", "translation": "સંવાદ", "meaning": "વિચારોની આપ-લે", "example": "મીઠી વાતચીત ગમે છે."}],
        "xp_reward": 40, "quizzes": [{"quiz_type": "mcq", "question": "રસ્તો પૂછવા યોગ્ય વાક્ય કયું?", "options": ["કૃપા કરીને રસ્તો બતાવો.", "જલ્દી બોલ!", "ઊભો રહે!", "તું કોણ છે?"], "correct_answer": "કૃપા કરીને રસ્તો બતાવો.", "explanation": "આ નમ્ર વાક્ય છે.", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 6, "title": "વ્યાકરણ: નામ, ક્રિયાપદ અને કાળ", "description": "ભૂતકાળ, વર્તમાનકાળ અને ભવિષ્યકાળ.",
        "category": "Grammar", "level": "Advanced",
        "reading_material": "કાળ ત્રણ છે: ભૂતકાળ (વીતી ગયેલો સમય), વર્તમાનકાળ (ચાલુ સમય), ભવિષ્યકાળ (આવનારો સમય).",
        "examples": [{"text": "અમે કાલે અમદાવાદ જઈશું.", "translation": "ભવિષ્યકાળ વાક્ય", "audio_url": ""}],
        "vocabulary_cards": [{"word": "કાળ", "translation": "સમય", "meaning": "ક્રિયા થવાનો સમય", "example": "સમય કિંમતી છે."}],
        "xp_reward": 50, "quizzes": [{"quiz_type": "mcq", "question": "'અમે કાલે આવીશું' કયો કાળ છે?", "options": ["ભવિષ્યકાળ", "ભૂતકાળ", "વર્તમાનકાળ", "કોઈ નહીં"], "correct_answer": "ભવિષ્યકાળ", "explanation": "આવતી કાલની વાત ભવિષ્યકાળ કહેવાય.", "difficulty": "Medium", "points": 10}]
    }
]

BENGALI_LESSONS = [
    {
        "order_index": 1, "title": "বর্ণমালা এবং ধ্বনি", "description": "বাংলা স্বরবর্ণ ও ব্যঞ্জনবর্ণের সঠিক উচ্চারণ ও লিখন।",
        "category": "Alphabet", "level": "Beginner",
        "reading_material": "বাংলা ভাষা অত্যন্ত মিষ্টি ও সমৃদ্ধ। বাংলা বর্ণমালায় স্বরবর্ণ ও ব্যঞ্জনবর্ণের স্পষ্ট উচ্চারণ রয়েছে।",
        "examples": [{"text": "অ - অজগর", "translation": "স্বরবর্ণ 'অ' • সাপ", "audio_url": ""}, {"text": "আ - আম", "translation": "স্বরবর্ণ 'আ' • মিষ্টি ফল", "audio_url": ""}],
        "vocabulary_cards": [{"word": "আম", "translation": "ফল", "meaning": "একটি সুস্বাদু ফল", "example": "আম খেতে খুব মিষ্টি।"}, {"word": "বই", "translation": "পুস্তক", "meaning": "জ্ঞানের ভাণ্ডার", "example": "প্রতিদিন বই পড়া উচিত।"}],
        "xp_reward": 20, "quizzes": [{"quiz_type": "mcq", "question": "বাংলা বর্ণমালার প্রথম স্বরবর্ণ কোনটি?", "options": ["অ", "আ", "ক", "ই"], "correct_answer": "অ", "explanation": "'অ' হলো প্রথম স্বরবর্ণ।", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 2, "title": "দৈনন্দিন ব্যবহারের শব্দ", "description": "নমস্কার, ধন্যবাদ এবং পরিবারের প্রয়োজনীয় শব্দ।",
        "category": "Words", "level": "Beginner",
        "reading_material": "নম্র ও মধুর ভাষা পারস্পরিক সম্পর্ক দৃঢ় করে। 'নমস্কার', 'ধন্যবাদ' ইত্যাদি শব্দ শ্রদ্ধার প্রতীক।",
        "examples": [{"text": "নমস্কার, আপনি কেমন আছেন?", "translation": "কুশল বিনিময়", "audio_url": ""}, {"text": "আপনাকে অনেক ধন্যবাদ।", "translation": "কৃতজ্ঞতা", "audio_url": ""}],
        "vocabulary_cards": [{"word": "নমস্কার", "translation": "প্রণাম", "meaning": "হাত জোড় করে করা অভিবাদন", "example": "গুরুজনকে নমস্কার করো।"}],
        "xp_reward": 25, "quizzes": [{"quiz_type": "mcq", "question": "কৃতজ্ঞতা জানাতে কোন শব্দটি ব্যবহার করা হয়?", "options": ["ধন্যবাদ", "যাও", "থামো", "না"], "correct_answer": "ধন্যবাদ", "explanation": "কৃতজ্ঞতা প্রকাশে ধন্যবাদ বলি।", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 3, "title": "সহজ বাক্য গঠন (কর্তা + কর্ম + ক্রিয়া)", "description": "বাংলায় সঠিক বাক্য গঠনের নিয়ম।",
        "category": "Sentences", "level": "Beginner",
        "reading_material": "বাংলা বাক্যে সাধারণত কর্তা প্রথমে, কর্ম মাঝে এবং ক্রিয়া শেষে বসে। উদাহরণ: 'রাহুল বই পড়ে।'",
        "examples": [{"text": "রাহুল বই পড়ে।", "translation": "কর্তা: রাহুল • কর্ম: বই • ক্রিয়া: পড়ে", "audio_url": ""}],
        "vocabulary_cards": [{"word": "ক্রিয়া", "translation": "কাজ", "meaning": "কাজ বোঝায় এমন শব্দ", "example": "'পড়ে' একটি ক্রিয়াপদ।"}],
        "xp_reward": 30, "quizzes": [{"quiz_type": "mcq", "question": "'রাহুল বই পড়ে' বাক্যে ক্রিয়া কোনটি?", "options": ["পড়ে", "রাহুল", "বই", "কোনটিই নয়"], "correct_answer": "পড়ে", "explanation": "'পড়ে' হলো ক্রিয়াপদ।", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 4, "title": "পাঠ অনুশীলন: গ্রামের পাঠাগার", "description": "গ্রামের গ্রন্থাগার এবং শিক্ষার আলো।",
        "category": "Reading", "level": "Intermediate",
        "reading_material": "গ্রামের পাঠাগারে প্রতিদিন বহু মানুষ বই ও খবরের কাগজ পড়তে আসেন। শিক্ষার আলোয় গ্রামের উন্নতি ঘটছে।",
        "examples": [{"text": "পাঠাগার জ্ঞানের আলো ছড়ায়।", "translation": "শিক্ষার প্রসার", "audio_url": ""}],
        "vocabulary_cards": [{"word": "পাঠাগার", "translation": "গ্রন্থাগার", "meaning": "বই রাখার স্থান", "example": "পাঠাগারে গিয়ে বই পড়ো।"}],
        "xp_reward": 35, "quizzes": [{"quiz_type": "mcq", "question": "গ্রামে বই পড়ার জন্য কী আছে?", "options": ["পাঠাগার", "সিনেমা হল", "কারখানা", "বাজার"], "correct_answer": "পাঠাগার", "explanation": "গ্রামে পাঠাগার আছে।", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 5, "title": "দৈনন্দিন কথোপকথন", "description": "দোকান ও ভ্রমণে সাবলীল বাংলা কথোপকথন।",
        "category": "Conversation", "level": "Intermediate",
        "reading_material": "সুন্দর কথোপকথনে সব কাজ সহজ হয়।",
        "examples": [{"text": "দয়া করে আমাকে পথটি বলে দেবেন?", "translation": "ভদ্রভাবে জিজ্ঞাসা", "audio_url": ""}],
        "vocabulary_cards": [{"word": "কথোপকথন", "translation": "আলাপ", "meaning": "পরস্পর কথা বলা", "example": "সুন্দর কথোপকথন ভালো লাগে।"}],
        "xp_reward": 40, "quizzes": [{"quiz_type": "mcq", "question": "পথ জিজ্ঞাসা করতে কোন বাক্যটি উপযুক্ত?", "options": ["দয়া করে পথটি বলুন।", "তাড়াতাড়ি বলো!", "থামো!", "কে তুমি?"], "correct_answer": "দয়া করে পথটি বলুন।", "explanation": "এটি মার্জিত বাক্য।", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 6, "title": "ব্যাকরণ: বিশেষ্য, ক্রিয়া ও কাল", "description": "অতীত, বর্তমান ও ভবিষ্যৎ কালের পরিচয়।",
        "category": "Grammar", "level": "Advanced",
        "reading_material": "কাল তিন প্রকার: অতীতকাল (যা হয়ে গেছে), বর্তমানকাল (যা হচ্ছে), ভবিষ্যৎকাল (যা হবে)।",
        "examples": [{"text": "আমরা আগামীকাল কলকাতা যাব।", "translation": "ভবিষ্যৎকালের বাক্য", "audio_url": ""}],
        "vocabulary_cards": [{"word": "কাল", "translation": "সময়", "meaning": "কাজ হওয়ার সময়", "example": "সময় অত্যন্ত মূল্যবান।"}],
        "xp_reward": 50, "quizzes": [{"quiz_type": "mcq", "question": "'আমরা কাল আসব' কোন কাল?", "options": ["ভবিষ্যৎকাল", "অতীতকাল", "বর্তমানকাল", "কোনটিই নয়"], "correct_answer": "ভবিষ্যৎকাল", "explanation": "আগামীকালের কথা ভবিষ্যৎকাল।", "difficulty": "Medium", "points": 10}]
    }
]

PUNJABI_LESSONS = [
    {
        "order_index": 1, "title": "ਵਰਣਮਾਲਾ ਅਤੇ ਧੁਨੀਆਂ", "description": "ਗੁਰਮੁਖੀ ਵਰਣਮਾਲਾ ਦੇ ਅੱਖਰਾਂ ਦੀ ਸਹੀ ਪਛਾਣ ਅਤੇ ਉਚਾਰਨ।",
        "category": "Alphabet", "level": "Beginner",
        "reading_material": "ਪੰਜਾਬੀ ਭਾਸ਼ਾ ਬਹੁਤ ਮਿੱਠੀ ਅਤੇ ਅਮੀਰ ਹੈ। ਗੁਰਮੁਖੀ ਲਿੱਪੀ ਵਿੱਚ ਸਵਰ ਅਤੇ ਵਿਅੰਜਨ ਅੱਖਰ ਬਹੁਤ ਵਿਗਿਆਨਕ ਹਨ।",
        "examples": [{"text": "ੳ - ਊਠ", "translation": "ਅੱਖਰ 'ੳ' • ਰੇਗਿਸਤਾਨ ਦਾ ਜਹਾਜ਼", "audio_url": ""}, {"text": "ਅ - ਅੰਬ", "translation": "ਅੱਖਰ 'ਅ' • ਮਿੱਠਾ ਫਲ", "audio_url": ""}],
        "vocabulary_cards": [{"word": "ਅੰਬ", "translation": "ਫਲ", "meaning": "ਇੱਕ ਬਹੁਤ ਹੀ ਮਿੱਠਾ ਫਲ", "example": "ਅੰਬ ਬਹੁਤ ਸੁਆਦ ਹੈ।"}, {"word": "ਕਿਤਾਬ", "translation": "ਪੋਥੀ", "meaning": "ਗਿਆਨ ਦੇਣ ਵਾਲੀ ਪੁਸਤਕ", "example": "ਰੋਜ਼ ਕਿਤਾਬ ਪੜ੍ਹੋ।"}],
        "xp_reward": 20, "quizzes": [{"quiz_type": "mcq", "question": "ਗੁਰਮੁਖੀ ਵਰਣਮਾਲਾ ਦਾ ਪਹਿਲਾ ਅੱਖਰ ਕਿਹੜਾ ਹੈ?", "options": ["ੳ", "ਅ", "ੲ", "ਸ"], "correct_answer": "ੳ", "explanation": "'ੳ' ਗੁਰਮੁਖੀ ਦਾ ਪਹਿਲਾ ਅੱਖਰ ਹੈ।", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 2, "title": "ਰੋਜ਼ਾਨਾ ਵਰਤੋਂ ਦੇ ਸ਼ਬਦ", "description": "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ, ਧੰਨਵਾਦ ਅਤੇ ਪਰਿਵਾਰ ਦੇ ਸ਼ਬਦ।",
        "category": "Words", "level": "Beginner",
        "reading_material": "ਮਿੱਠੀ ਬੋਲੀ ਸਭ ਦਾ ਦਿਲ ਜਿੱਤ ਲੈਂਦੀ ਹੈ। 'ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ' ਅਤੇ 'ਧੰਨਵਾਦ' ਸਤਿਕਾਰਤ ਸ਼ਬਦ ਹਨ।",
        "examples": [{"text": "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ, ਤੁਸੀਂ ਕਿਵੇਂ ਹੋ?", "translation": "ਸਤਿਕਾਰਤ ਸੁੱਖ-ਸਾਂਦ ਪੁੱਛਣਾ", "audio_url": ""}, {"text": "ਤੁਹਾਡਾ ਬਹੁਤ ਧੰਨਵਾਦ।", "translation": "ਸ਼ੁਕਰਗੁਜ਼ਾਰੀ", "audio_url": ""}],
        "vocabulary_cards": [{"word": "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ", "translation": "ਨਮਸਕਾਰ", "meaning": "ਸਤਿਕਾਰ ਨਾਲ ਕੀਤਾ ਜਾਂਦਾ ਸਵਾਗਤ", "example": "ਵੱਡਿਆਂ ਨੂੰ ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ ਬੁਲਾਓ।"}],
        "xp_reward": 25, "quizzes": [{"quiz_type": "mcq", "question": "ਸ਼ੁਕਰਗੁਜ਼ਾਰੀ ਲਈ ਕਿਹੜਾ ਸ਼ਬਦ ਵਰਤਿਆ ਜਾਂਦਾ ਹੈ?", "options": ["ਧੰਨਵਾਦ", "ਜਾਓ", "ਖੜ੍ਹੋ", "ਨਹੀਂ"], "correct_answer": "ਧੰਨਵਾਦ", "explanation": "ਧੰਨਵਾਦ ਕਹਿਣਾ ਚੰਗੀ ਆਦਤ ਹੈ।", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 3, "title": "ਸਰਲ ਵਾਕ ਰਚਨਾ (ਕਰਤਾ + ਕਰਮ + ਕਿਰਿਆ)", "description": "ਪੰਜਾਬੀ ਵਿੱਚ ਸ਼ੁੱਧ ਵਾਕ ਬਣਾਉਣਾ ਸਿੱਖੋ।",
        "category": "Sentences", "level": "Beginner",
        "reading_material": "ਪੰਜਾਬੀ ਵਿੱਚ ਕਰਤਾ ਪਹਿਲਾਂ, ਕਰਮ ਵਿਚਕਾਰ ਅਤੇ ਕਿਰਿਆ ਅਖੀਰ ਵਿੱਚ ਆਉਂਦੀ ਹੈ। ਉਦਾਹਰਨ: 'ਅਮਨ ਕਿਤਾਬ ਪੜ੍ਹਦਾ ਹੈ।'",
        "examples": [{"text": "ਅਮਨ ਕਿਤਾਬ ਪੜ੍ਹਦਾ ਹੈ।", "translation": "ਕਰਤਾ: ਅਮਨ • ਕਰਮ: ਕਿਤਾਬ • ਕਿਰਿਆ: ਪੜ੍ਹਦਾ ਹੈ", "audio_url": ""}],
        "vocabulary_cards": [{"word": "ਕਿਰਿਆ", "translation": "ਕੰਮ", "meaning": "ਕੰਮ ਦਾ ਬੋਧ ਕਰਵਾਉਣ ਵਾਲਾ ਸ਼ਬਦ", "example": "'ਪੜ੍ਹਦਾ ਹੈ' ਕਿਰਿਆ ਹੈ।"}],
        "xp_reward": 30, "quizzes": [{"quiz_type": "mcq", "question": "'ਅਮਨ ਕਿਤਾਬ ਪੜ੍ਹਦਾ ਹੈ' ਵਿੱਚ ਕਿਰਿਆ ਕਿਹੜੀ ਹੈ?", "options": ["ਪੜ੍ਹਦਾ ਹੈ", "ਅਮਨ", "ਕਿਤਾਬ", "ਕੋਈ ਨਹੀਂ"], "correct_answer": "ਪੜ੍ਹਦਾ ਹੈ", "explanation": "'ਪੜ੍ਹਦਾ ਹੈ' ਕਿਰਿਆ ਸ਼ਬਦ ਹੈ।", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 4, "title": "ਪੜ੍ਹਨ ਅਭਿਆਸ: ਪਿੰਡ ਦੀ ਲਾਇਬ੍ਰੇਰੀ", "description": "ਪਿੰਡ ਦੀ ਲਾਇਬ੍ਰੇਰੀ ਅਤੇ ਪੜ੍ਹਾਈ ਦੀ ਅਹਿਮੀਅਤ।",
        "category": "Reading", "level": "Intermediate",
        "reading_material": "ਪਿੰਡ ਵਿੱਚ ਇੱਕ ਸੁੰਦਰ ਲਾਇਬ੍ਰੇਰੀ ਹੈ। ਉੱਥੇ ਰੋਜ਼ ਬੱਚੇ ਅਤੇ ਬਜ਼ੁਰਗ ਕਿਤਾਬਾਂ ਤੇ ਅਖ਼ਬਾਰ ਪੜ੍ਹਦੇ ਹਨ।",
        "examples": [{"text": "ਲਾਇਬ੍ਰੇਰੀ ਨਾਲ ਪਿੰਡ ਵਿੱਚ ਗਿਆਨ ਫੈਲ ਰਿਹਾ ਹੈ।", "translation": "ਸਿੱਖਿਆ ਦਾ ਮਹੱਤਵ", "audio_url": ""}],
        "vocabulary_cards": [{"word": "ਲਾਇਬ੍ਰੇਰੀ", "translation": "ਪੁਸਤਕਾਲਾ", "meaning": "ਕਿਤਾਬਾਂ ਰੱਖਣ ਦੀ ਥਾਂ", "example": "ਲਾਇਬ੍ਰੇਰੀ ਵਿੱਚ ਸ਼ਾਂਤੀ ਰੱਖੋ।"}],
        "xp_reward": 35, "quizzes": [{"quiz_type": "mcq", "question": "ਪਿੰਡ ਵਿੱਚ ਪੜ੍ਹਨ ਲਈ ਕੀ ਬਣਿਆ ਹੈ?", "options": ["ਲਾਇਬ੍ਰੇਰੀ", "ਸਿਨੇਮਾ ਘਰ", "ਫੈਕਟਰੀ", "ਮਾਰਕੀਟ"], "correct_answer": "ਲਾਇਬ੍ਰੇਰੀ", "explanation": "ਪਿੰਡ ਵਿੱਚ ਲਾਇਬ੍ਰੇਰੀ ਹੈ।", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 5, "title": "ਰੋਜ਼ਾਨਾ ਗੱਲਬਾਤ", "description": "ਬਾਜ਼ਾਰ ਅਤੇ ਸਫ਼ਰ ਵਿੱਚ ਗੱਲਬਾਤ ਕਰਨੀ।",
        "category": "Conversation", "level": "Intermediate",
        "reading_material": "ਸਾਫ਼ ਅਤੇ ਮਿੱਠੀ ਗੱਲਬਾਤ ਨਾਲ ਹਰ ਕੰਮ ਸੌਖਾ ਹੋ ਜਾਂਦਾ ਹੈ।",
        "examples": [{"text": "ਕਿਰਪਾ ਕਰਕੇ ਮੈਨੂੰ ਰਸਤਾ ਦੱਸ ਦਿਓ।", "translation": "ਨਿਮਰਤਾ ਸਹਿਤ ਪੁੱਛਣਾ", "audio_url": ""}],
        "vocabulary_cards": [{"word": "ਗੱਲਬਾਤ", "translation": "ਸੰਵਾਦ", "meaning": "ਆਪਸੀ ਵਿਚਾਰ ਵਟਾਂਦਰਾ", "example": "ਚੰਗੀ ਗੱਲਬਾਤ ਖ਼ੁਸ਼ੀ ਦਿੰਦੀ ਹੈ।"}],
        "xp_reward": 40, "quizzes": [{"quiz_type": "mcq", "question": "ਰਸਤਾ ਪੁੱਛਣ ਲਈ ਸਹੀ ਵਾਕ ਕਿਹੜਾ ਹੈ?", "options": ["ਕਿਰਪਾ ਕਰਕੇ ਰਸਤਾ ਦੱਸੋ।", "ਛੇਤੀ ਦੱਸ!", "ਖਲੋ ਜਾਓ!", "ਤੂੰ ਕੌਣ ਹੈਂ?"], "correct_answer": "ਕਿਰਪਾ ਕਰਕੇ ਰਸਤਾ ਦੱਸੋ।", "explanation": "ਇਹ ਨਿਮਰ ਵਾਕ ਹੈ।", "difficulty": "Easy", "points": 10}]
    },
    {
        "order_index": 6, "title": "ਵਿਆਕਰਨ: ਨਾਂਵ, ਕਿਰਿਆ ਅਤੇ ਕਾਲ", "description": "ਭੂਤਕਾਲ, ਵਰਤਮਾਨ ਕਾਲ ਅਤੇ ਭਵਿੱਖਤ ਕਾਲ।",
        "category": "Grammar", "level": "Advanced",
        "reading_material": "ਕਾਲ ਤਿੰਨ ਪ੍ਰਕਾਰ ਦੇ ਹਨ: ਭੂਤਕਾਲ (ਬੀਤ ਚੁੱਕਾ ਸਮਾਂ), ਵਰਤਮਾਨ ਕਾਲ (ਚੱਲ ਰਿਹਾ ਸਮਾਂ), ਭਵਿੱਖਤ ਕਾਲ (ਆਉਣ ਵਾਲਾ ਸਮਾਂ)।",
        "examples": [{"text": "ਅਸੀਂ ਕੱਲ੍ਹ ਅੰਮ੍ਰਿਤਸਰ ਜਾਵਾਂਗੇ।", "translation": "ਭਵਿੱਖਤ ਕਾਲ ਵਾਕ", "audio_url": ""}],
        "vocabulary_cards": [{"word": "ਕਾਲ", "translation": "ਸਮਾਂ", "meaning": "ਕੰਮ ਹੋਣ ਦਾ ਸਮਾਂ", "example": "ਸਮਾਂ ਬਹੁਤ ਕੀਮਤੀ ਹੈ।"}],
        "xp_reward": 50, "quizzes": [{"quiz_type": "mcq", "question": "'ਅਸੀਂ ਕੱਲ੍ਹ ਆਵਾਂਗੇ' ਕਿਹੜਾ ਕਾਲ ਹੈ?", "options": ["ਭਵਿੱਖਤ ਕਾਲ", "ਭੂਤਕਾਲ", "ਵਰਤਮਾਨ ਕਾਲ", "ਕੋਈ ਨਹੀਂ"], "correct_answer": "ਭਵਿੱਖਤ ਕਾਲ", "explanation": "ਆਉਣ ਵਾਲੇ ਸਮੇਂ ਨੂੰ ਭਵਿੱਖਤ ਕਾਲ ਕਹਿੰਦੇ ਹਨ।", "difficulty": "Medium", "points": 10}]
    }
]

# Attach other languages
MULTILINGUAL_LESSON_DATA["Kannada"] = KANNADA_LESSONS
MULTILINGUAL_LESSON_DATA["Malayalam"] = MALAYALAM_LESSONS
MULTILINGUAL_LESSON_DATA["Marathi"] = MARATHI_LESSONS
MULTILINGUAL_LESSON_DATA["Gujarati"] = GUJARATI_LESSONS
MULTILINGUAL_LESSON_DATA["Bengali"] = BENGALI_LESSONS
MULTILINGUAL_LESSON_DATA["Punjabi"] = PUNJABI_LESSONS


def seed_all_multilingual_lessons(db: Session, force_clean: bool = True):
    """Seeds 100% pure target-language lessons and quizzes for all 10 languages."""
    Base.metadata.create_all(bind=engine)
    
    from app.models.models import LessonAnswer, LessonAttempt, UserLesson, LearningPlanItem, VoiceRecording, AIConversation
    if force_clean:
        print("Cleaning old lessons & quizzes to guarantee 100% pure language content...")
        db.query(VoiceRecording).delete()
        db.query(LessonAnswer).delete()
        db.query(LessonAttempt).delete()
        db.query(LearningPlanItem).delete()
        db.query(UserLesson).delete()
        db.query(Quiz).delete()
        db.query(Lesson).delete()
        db.commit()

    total_lessons = 0
    total_quizzes = 0

    try:
        from enrich_multilingual_lessons import VOCABULARY_LESSONS
    except ImportError:
        VOCABULARY_LESSONS = {}

    for lang, lessons in MULTILINGUAL_LESSON_DATA.items():
        all_lessons = list(lessons)
        # Check if vocabulary lesson is already included, if not add it
        has_vocab = any(l.get("category") == "Vocabulary" for l in all_lessons)
        if not has_vocab and lang in VOCABULARY_LESSONS:
            all_lessons.append(VOCABULARY_LESSONS[lang])

        print(f"Seeding {len(all_lessons)} lessons for language: {lang}...")
        for les_data in all_lessons:
            quizzes_data = les_data.get("quizzes", [])
            new_lesson = Lesson(
                title=les_data["title"],
                description=les_data["description"],
                target_language=lang,
                native_language=lang,
                level=les_data.get("level", "Beginner"),
                category=les_data.get("category", "General"),
                order_index=les_data.get("order_index", 1),
                estimated_minutes=15,
                reading_material=les_data.get("reading_material", ""),
                examples=les_data.get("examples", []),
                vocabulary_cards=les_data.get("vocabulary_cards", []),
                xp_reward=les_data.get("xp_reward", 20)
            )
            db.add(new_lesson)
            db.commit()
            db.refresh(new_lesson)
            total_lessons += 1

            for q_data in quizzes_data:
                quiz = Quiz(
                    lesson_id=new_lesson.id,
                    quiz_type=q_data.get("quiz_type", "mcq"),
                    question=q_data["question"],
                    options=q_data["options"],
                    correct_answer=q_data["correct_answer"],
                    explanation=q_data.get("explanation", ""),
                    difficulty=q_data.get("difficulty", "Easy"),
                    points=q_data.get("points", 10)
                )
                db.add(quiz)
                total_quizzes += 1

            db.commit()

    print(f"Successfully seeded {total_lessons} lessons and {total_quizzes} quizzes across 10 languages!")

if __name__ == "__main__":
    db = SessionLocal()
    seed_all_multilingual_lessons(db, force_clean=True)
    db.close()
