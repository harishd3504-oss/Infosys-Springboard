"""
enrich_multilingual_lessons.py
Enriches MULTILINGUAL_LESSON_DATA with dedicated Vocabulary lessons for all 10 Indian languages.
Ensures zero empty states in 'Words' and 'Vocabulary' categories.
"""
from app.database import Base, engine, SessionLocal
from app.models.models import Lesson, Quiz, Achievement, User
from seed_multilingual_lessons import MULTILINGUAL_LESSON_DATA

VOCABULARY_LESSONS = {
    "English": {
        "order_index": 7,
        "title": "Essential Daily Vocabulary & Contextual Words",
        "description": "Expand your vocabulary with key everyday words, their meanings, and practical context.",
        "category": "Vocabulary",
        "level": "Beginner",
        "reading_material": "A strong vocabulary is the cornerstone of effective literacy. Learning words related to community, health, education, and nature empowers you to understand instructions, read notices, and express thoughts clearly.",
        "examples": [
            {"text": "Education empowers every individual and community.", "translation": "Key usage of Education & Empower", "audio_url": ""},
            {"text": "Clean drinking water is vital for good health.", "translation": "Key usage of Vital & Health", "audio_url": ""},
            {"text": "The local market provides fresh vegetables and fruits.", "translation": "Key usage of Market & Fresh", "audio_url": ""}
        ],
        "vocabulary_cards": [
            {"word": "Education", "translation": "Learning", "meaning": "The process of receiving or giving systematic instruction", "example": "Education opens doors to brighter futures."},
            {"word": "Health", "translation": "Wellness", "meaning": "The state of being free from illness or injury", "example": "Good nutrition supports lifelong health."},
            {"word": "Environment", "translation": "Nature / Surroundings", "meaning": "The surroundings or conditions in which a person lives", "example": "We must protect our natural environment."},
            {"word": "Opportunity", "translation": "Chance", "meaning": "A set of circumstances that makes it possible to do something", "example": "Literacy brings new employment opportunities."},
            {"word": "Progress", "translation": "Advancement", "meaning": "Forward or onward movement toward a destination or goal", "example": "Daily practice creates steady progress."}
        ],
        "xp_reward": 30,
        "quizzes": [
            {"quiz_type": "mcq", "question": "What word means the process of systematic learning?", "options": ["Education", "Exercise", "Entertainment", "Economy"], "correct_answer": "Education", "explanation": "Education refers to systematic learning and instruction.", "difficulty": "Easy", "points": 10},
            {"quiz_type": "mcq", "question": "Select the word that means a favorable chance or possibility:", "options": ["Opportunity", "Obstacle", "Opposition", "Operation"], "correct_answer": "Opportunity", "explanation": "An opportunity is a favorable chance or situation.", "difficulty": "Easy", "points": 10}
        ]
    },
    "Hindi": {
        "order_index": 7,
        "title": "दैनिक महत्वपूर्ण शब्दावली और अर्थ",
        "description": "रोज़मर्रा के आवश्यक शब्दों, उनके अर्थ और व्यावहारिक प्रयोग का अभ्यास करें।",
        "category": "Vocabulary",
        "level": "Beginner",
        "reading_material": "समृद्ध शब्दकोश भाषा की नींव है। समाज, स्वास्थ्य, शिक्षा और पर्यावरण से जुड़े नए शब्दों को सीखने से आत्मविश्वास बढ़ता है और विचार स्पष्ट होते हैं।",
        "examples": [
            {"text": "शिक्षा हर व्यक्ति को सशक्त और आत्मनिर्भर बनाती है।", "translation": "शिक्षा और सशक्तिकरण का वाक्य", "audio_url": ""},
            {"text": "स्वच्छ पर्यावरण से उत्तम स्वास्थ्य प्राप्त होता है।", "translation": "पर्यावरण और स्वास्थ्य का वाक्य", "audio_url": ""}
        ],
        "vocabulary_cards": [
            {"word": "शिक्षा", "translation": "ज्ञानार्जन", "meaning": "व्यवस्थित ज्ञान और संस्कार प्राप्त करने की प्रक्रिया", "example": "शिक्षा जीवन का सबसे बड़ा धन है।"},
            {"word": "स्वास्थ्य", "translation": "तंदुरुस्ती", "meaning": "शारीरिक और मानसिक रूप से निरोगी रहने की अवस्था", "example": "संतुलित आहार स्वास्थ्य के लिए आवश्यक है।"},
            {"word": "पर्यावरण", "translation": "आस-पास का परिवेश", "meaning": "हमारे आस-पास का प्राकृतिक और सामाजिक वातावरण", "example": "पेड़ लगाकर पर्यावरण को हरा-भरा रखें।"},
            {"word": "अवसर", "translation": "मौका", "meaning": "आगे बढ़ने या कार्य करने की अनुकूल स्थिति", "example": "साक्षरता नए रोजगार के अवसर लाती है।"},
            {"word": "प्रगति", "translation": "विकास", "meaning": "लगातार आगे बढ़ना और श्रेष्ठ बनना", "example": "निरंतर अभ्यास से प्रगति होती है।"}
        ],
        "xp_reward": 30,
        "quizzes": [
            {"quiz_type": "mcq", "question": "ज्ञान और संस्कार प्राप्त करने की प्रक्रिया को क्या कहते हैं?", "options": ["शिक्षा", "भोजन", "व्यापार", "विश्राम"], "correct_answer": "शिक्षा", "explanation": "शिक्षा व्यवस्थित ज्ञानार्जन का माध्यम है।", "difficulty": "Easy", "points": 10},
            {"quiz_type": "mcq", "question": "आगे बढ़ने की अनुकूल स्थिति को क्या कहते हैं?", "options": ["अवसर", "कठिनाई", "रुकावट", "अंधकार"], "correct_answer": "अवसर", "explanation": "अवसर का अर्थ अनुकूल मौका या स्थिति है।", "difficulty": "Easy", "points": 10}
        ]
    },
    "Tamil": {
        "order_index": 7,
        "title": "அத்தியாவசிய தினசரி சொல்லகராதி",
        "description": "தினசரி பயன்பாட்டுச் சொற்கள், அவற்றின் பொருள் மற்றும் சூழல் பயன்பாட்டை அறியுங்கள்.",
        "category": "Vocabulary",
        "level": "Beginner",
        "reading_material": "வளமான சொல்லகராதி பயனுள்ள வாசிப்பு மற்றும் எழுத்துக்கு மிகவும் இன்றியமையாதது. கல்வி, சுகாதாரம் மற்றும் சமூகம் சார்ந்த சொற்கள் தொடர்பை எளிதாக்குகின்றன.",
        "examples": [
            {"text": "கல்வி மனிதனை பண்படுத்துகிறது.", "translation": "கல்வியின் முக்கியத்துவம்", "audio_url": ""},
            {"text": "சுத்தமான நீர் நல்ல ஆரோக்கியத்தைத் தரும்.", "translation": "சுகாதாரத்தின் முக்கியத்துவம்", "audio_url": ""}
        ],
        "vocabulary_cards": [
            {"word": "கல்வி", "translation": "படிப்பறிவு", "meaning": "அறிவையும் நற்பண்புகளையும் வளர்க்கும் முறை", "example": "கல்வி சிறந்த எதிர்காலத்தை அமைக்கும்."},
            {"word": "சுகாதாரம்", "translation": "நல்வாழ்வு", "meaning": "உடல் மற்றும் மனம் நலமுடன் இருக்கும் நிலை", "example": "தூய்மையே சுகாதாரத்தின் அடிப்படை."},
            {"word": "சுற்றுச்சூழல்", "translation": "இயற்கைச் சூழல்", "meaning": "நம்மைச் சுற்றியுள்ள நிலம், நீர் மற்றும் காற்று", "example": "சுற்றுச்சூழலைப் பாதுகாப்பது நமது கடமை."},
            {"word": "வாய்ப்பு", "translation": "சந்தர்ப்பம்", "meaning": "முன்னேற்றத்திற்கான சாதகமான சூழல்", "example": "சாத்தியமான வாய்ப்புகளைப் பயன்படுத்த வேண்டும்."},
            {"word": "முன்னேற்றம்", "translation": "வளர்ச்சி", "meaning": "தொடர்ந்து முன்னோக்கிச் செல்லும் நிலை", "example": "முயற்சியே முன்னேற்றத்தின் திறவுகோல்."}
        ],
        "xp_reward": 30,
        "quizzes": [
            {"quiz_type": "mcq", "question": "அறிவை வளர்க்கும் முறையை என்னவென்று அழைக்கிறோம்?", "options": ["கல்வி", "விளையாட்டு", "தூக்கம்", "பயணம்"], "correct_answer": "கல்வி", "explanation": "கல்வி என்பது முறையான கற்றல் முறை.", "difficulty": "Easy", "points": 10}
        ]
    },
    "Telugu": {
        "order_index": 7,
        "title": "ముఖ్యమైన రోజువారీ పదజాలం మరియు అర్థాలు",
        "description": "నిత్య జీవితంలో ఉపయోగించే ముఖ్యమైన పదాలు, వాటి అర్థాలు మరియు వాక్య ప్రయోగాలు.",
        "category": "Vocabulary",
        "level": "Beginner",
        "reading_material": "సమృద్ధిగా ఉన్న పదజాలం భాషా నైపుణ్యానికి మూలస్తంభం. విద్య, ఆరోగ్యం మరియు పర్యావరణ పదాలు భావవ్యక్తీకరణను సులభతరం చేస్తాయి.",
        "examples": [
            {"text": "విద్య ప్రతి ఒక్కరికీ ఉజ్వల భవిష్యత్తును ఇస్తుంది.", "translation": "విద్య ప్రాముఖ్యత", "audio_url": ""},
            {"text": "పరిశుభ్రమైన వాతావరణం మంచి ఆరోగ్యాన్ని ఇస్తుంది.", "translation": "ఆరోగ్య ప్రాముఖ్యత", "audio_url": ""}
        ],
        "vocabulary_cards": [
            {"word": "విద్య", "translation": "చదువు", "meaning": "జ్ఞానాన్ని మరియు విలువలను నేర్పే ప్రక్రియ", "example": "విద్య అత్యంత శక్తివంతమైన సాధనం."},
            {"word": "ఆరోగ్యం", "translation": "క్షేమం", "meaning": "శారీరక మరియు మానసిక స్వస్థత", "example": "ఆరోగ్యమే మహాభాగ్యం."},
            {"word": "పర్యావరణం", "translation": "చుట్టూ ఉన్న ప్రకృతి", "meaning": "మనం జీవించే సహజ వాతావరణం", "example": "పర్యావరణాన్ని రక్షించాలి."},
            {"word": "అవకాశం", "translation": "సమయం", "meaning": "ముందుకు సాగడానికి అనుకూలమైన పరిస్థితి", "example": "సాక్షరత కొత్త అవకాశాలను తెస్తుంది."},
            {"word": "ప్రగతి", "translation": "అభివృద్ధి", "meaning": "నిరంతరం ముందుకు సాగడం", "example": "కృషితోనే ప్రగతి సాధ్యం."}
        ],
        "xp_reward": 30,
        "quizzes": [
            {"quiz_type": "mcq", "question": "జ్ఞానాన్ని అందించే ప్రక్రియ ఏమిటి?", "options": ["విద్య", "ఆట", "నిద్ర", "విశ్రాంతి"], "correct_answer": "విద్య", "explanation": "విద్య అనేది క్రమబద్ధమైన జ్ఞానార్జన.", "difficulty": "Easy", "points": 10}
        ]
    },
    "Kannada": {
        "order_index": 7,
        "title": "ಅಗತ್ಯ ದಿನನಿತ್ಯದ ಶಬ್ದಕೋಶ ಮತ್ತು ಬಳಕೆ",
        "description": "ದೈನಂದಿನ ಜೀವನದ ಪ್ರಮುಖ ಶಬ್ದಗಳು, ಅವುಗಳ ಅರ್ಥ ಮತ್ತು ವಾಕ್ಯ ಪ್ರಯೋಗವನ್ನು ಕಲಿಯಿರಿ.",
        "category": "Vocabulary",
        "level": "Beginner",
        "reading_material": "ಉತ್ತಮ ಶಬ್ದಕೋಶವು ಸುಲಲಿತ ಓದುವಿಕೆ ಮತ್ತು ಬರವಣಿಗೆಗೆ ಅತ್ಯಗತ್ಯ. ಶಿಕ್ಷಣ, ಆರೋಗ್ಯ ಮತ್ತು ಪರಿಸರಕ್ಕೆ ಸಂಬಂಧಿಸಿದ ಪದಗಳು ಸಂವಹನವನ್ನು ಸುಲಭಗೊಳಿಸುತ್ತವೆ.",
        "examples": [
            {"text": "ಶಿಕ್ಷಣವು ವ್ಯಕ್ತಿಯನ್ನು ಸಶಕ್ತಗೊಳಿಸುತ್ತದೆ.", "translation": "ಶಿಕ್ಷಣದ ಮಹತ್ವ", "audio_url": ""},
            {"text": "ಸ್ವಚ್ಛ ಪರಿಸರವು ಉತ್ತಮ ಆರೋಗ್ಯ ನೀಡುತ್ತದೆ.", "translation": "ಆರೋಗ್ಯದ ಮಹತ್ವ", "audio_url": ""}
        ],
        "vocabulary_cards": [
            {"word": "ಶಿಕ್ಷಣ", "translation": "ವಿದ್ಯಾಭ್ಯಾಸ", "meaning": "ಜ್ಞಾನ ಮತ್ತು ಮೌಲ್ಯಗಳನ್ನು ಕಲಿಯುವ ಪ್ರಕ್ರಿಯೆ", "example": "ಶಿಕ್ಷಣವು ಬದುಕಿನ ಬೆಳಕು."},
            {"word": "ಆರೋಗ್ಯ", "translation": "ಕ್ಷೇಮ", "meaning": "ಶಾರೀರಿಕ ಮತ್ತು ಮಾನಸಿಕ ಸುಸ್ಥಿತಿ", "example": "ಆರೋಗ್ಯವೇ ನಿಜವಾದ ಸಂಪತ್ತು."},
            {"word": "ಪರಿಸರ", "translation": "ನಿಸರ್ಗ", "meaning": "ನಮ್ಮ ಸುತ್ತಮುತ್ತಲಿನ ನೈಸರ್ಗಿಕ ವಾತಾವರಣ", "example": "ಪರಿಸರ ಸಂರಕ್ಷಣೆ ನಮ್ಮೆಲ್ಲರ ಹೊಣೆ."},
            {"word": "ಅವಕಾಶ", "translation": "ಸಂದರ್ಭ", "meaning": "ಮುನ್ನಡೆಯಲು ದೊರೆಯುವ ಅನುಕೂಲಕರ ಸ್ಥಿತಿ", "example": "ಸಾಕ್ಷರತೆ ಹೊಸ ಅವಕಾಶಗಳನ್ನು ಸೃಷ್ಟಿಸುತ್ತದೆ."},
            {"word": "ಪ್ರಗತಿ", "translation": "ಅಭಿವೃದ್ಧಿ", "meaning": "ನಿರಂತರ ಸುಧಾರಣೆ ಮತ್ತು ಬೆಳವಣಿಗೆ", "example": "ನಿರಂತರ ಪರಿಶ್ರಮದಿಂದ ಪ್ರಗತಿ ಸಾಧ್ಯ."}
        ],
        "xp_reward": 30,
        "quizzes": [
            {"quiz_type": "mcq", "question": "ಜ್ಞಾನವನ್ನು ಕಲಿಯುವ ಪ್ರಕ್ರಿಯೆಗೆ ಏನೆನ್ನುತ್ತಾರೆ?", "options": ["ಶಿಕ್ಷಣ", "ಆಟ", "ನಿದ್ರೆ", "ಊಟ"], "correct_answer": "ಶಿಕ್ಷಣ", "explanation": "ಶಿಕ್ಷಣವು ಜ್ಞಾನಾರ್ಜನೆಯ ವ್ಯವಸ್ಥಿತ ಮಾರ್ಗವಾಗಿದೆ.", "difficulty": "Easy", "points": 10}
        ]
    },
    "Malayalam": {
        "order_index": 7,
        "title": "അത്യാവശ്യ ദിനചര്യ പദാവലിയും അർത്ഥങ്ങളും",
        "description": "നിത്യജീവിതത്തിൽ ഉപയോഗിക്കുന്ന പ്രധാന വാക്കുകളും അവയുടെ പ്രയോഗങ്ങളും പഠിക്കുക.",
        "category": "Vocabulary",
        "level": "Beginner",
        "reading_material": "ശക്തമായ പദാവലി ഭാഷാ സ്വായത്തീകരണത്തിന് അത്യാവശ്യമാണ്. വിദ്യാഭ്യാസം, ആരോഗ്യം, പ്രകൃതി എന്നിവയുമായി ബന്ധപ്പെട്ട വാക്കുകൾ ആശയവിനിമയം എളുപ്പമാക്കുന്നു.",
        "examples": [
            {"text": "വിദ്യാഭ്യാസം സമൂഹത്തെ ശാക്തീകരിക്കുന്നു.", "translation": "വിദ്യാഭ്യാസത്തിന്റെ പ്രാധാന്യം", "audio_url": ""},
            {"text": "ശുദ്ധമായ പ്രകൃതി നല്ല ആരോഗ്യം നൽകുന്നു.", "translation": "ആരോഗ്യത്തിന്റെ പ്രാധാന്യം", "audio_url": ""}
        ],
        "vocabulary_cards": [
            {"word": "വിദ്യാഭ്യാസം", "translation": "പഠനം", "meaning": "അറിവും സംസ്കാരവും നേടുന്ന പ്രക്രിയ", "example": "വിദ്യാഭ്യാസം ജീവിതത്തിന് വെളിച്ചം നൽകുന്നു."},
            {"word": "ആരോഗ്യം", "translation": "സുഖം", "meaning": "ശാരീരികവും മാനസികവുമായ ക്ഷേമം", "example": "ആരോഗ്യ സംരക്ഷണം പ്രധാനമാണ്."},
            {"word": "പരിസ്ഥിതി", "translation": "പ്രകൃതി", "meaning": "നമുക്ക് ചുറ്റുമുള്ള പ്രകൃതിദത്ത സാഹചര്യം", "example": "പരിസ്ഥിതിയെ സംരക്ഷിക്കുക."},
            {"word": "അവസരം", "translation": "സാഹചര്യം", "meaning": "മുന്നേറാനുള്ള അനുകൂലാവസ്ഥ", "example": "സാക്ഷരത പുതിയ അവസരങ്ങൾ നൽകുന്നു."},
            {"word": "പുരോഗതി", "translation": "വികസനം", "meaning": "തുടർച്ചയായ മാറ്റവും വളർച്ചയും", "example": "അധ്വാനത്തിലൂടെ പുരോഗതി നേടാം."}
        ],
        "xp_reward": 30,
        "quizzes": [
            {"quiz_type": "mcq", "question": "അറിവ് നേടുന്ന പ്രക്രിയയെ എന്തു വിളിക്കുന്നു?", "options": ["വിദ്യാഭ്യാസം", "കളി", "ഉറക്കം", "യാത്ര"], "correct_answer": "വിദ്യാഭ്യാസം", "explanation": "വിദ്യാഭ്യാസം ക്രമാനുഗതമായ അറിവുനേടലാണ്.", "difficulty": "Easy", "points": 10}
        ]
    },
    "Marathi": {
        "order_index": 7,
        "title": "दैनिक आवश्यक शब्दसंग्रह आणि अर्थ",
        "description": "रोजच्या संवादातील महत्त्वाचे शब्द, त्यांचे अर्थ आणि योग्य वापर शिका.",
        "category": "Vocabulary",
        "level": "Beginner",
        "reading_material": "समृद्ध शब्दसंग्रह वाचन आणि लेखनाचा पाया आहे. शिक्षण, आरोग्य आणि पर्यावरणविषयक शब्दांमुळे संभाषण अधिक प्रभावी बनते.",
        "examples": [
            {"text": "शिक्षण प्रत्येकाला स्वावलंबी बनवते.", "translation": "शिक्षणाचे महत्त्व", "audio_url": ""},
            {"text": "स्वच्छ पर्यावरण उत्तम आरोग्यासाठी आवश्यक आहे.", "translation": "आरोग्याचे महत्त्व", "audio_url": ""}
        ],
        "vocabulary_cards": [
            {"word": "शिक्षण", "translation": "विद्याभ्यास", "meaning": "ज्ञान आणि सुसंस्कार प्राप्त करण्याची प्रक्रिया", "example": "शिक्षण हे प्रगतीचे साधन आहे."},
            {"word": "आरोग्य", "translation": "तंदुरुस्ती", "meaning": "शारीरिक आणि मानसिक निरोगी अवस्था", "example": "आरोग्य हीच खरी संपत्ती आहे."},
            {"word": "पर्यावरण", "translation": "निसर्ग", "meaning": "आपल्या सभोवतालचा परिसर", "example": "पर्यावरणाचे रक्षण करणे आपले कर्तव्य आहे."},
            {"word": "संधी", "translation": "सुसंधी", "meaning": "पुढे जाण्यासाठी अनुकूल परिस्थिती", "example": "साक्षरतेमुळे रोजगाराच्या संधी मिळतात."},
            {"word": "प्रगती", "translation": "विकास", "meaning": "सतत पुढे जाणे आणि सुधारणा होणे", "example": "कष्टाने जीवनात प्रगती होते."}
        ],
        "xp_reward": 30,
        "quizzes": [
            {"quiz_type": "mcq", "question": "ज्ञान आणि संस्कार देणाऱ्या प्रक्रियेला काय म्हणतात?", "options": ["शिक्षण", "खेळ", "झोप", "विश्रांती"], "correct_answer": "शिक्षण", "explanation": "शिक्षण ही ज्ञान मिळवण्याची पद्धत आहे.", "difficulty": "Easy", "points": 10}
        ]
    },
    "Gujarati": {
        "order_index": 7,
        "title": "દૈનિક આવશ્યક શબ્દભંડોળ અને અર્થ",
        "description": "રોજબરોજના ઉપયોગી શબ્દો, તેમના અર્થ અને વાક્ય પ્રયોગ શીખો.",
        "category": "Vocabulary",
        "level": "Beginner",
        "reading_material": "સારી શબ્દભંડોળ ભાષાની સમજણ અને પ્રગતિ માટે મહત્વપૂર્ણ છે. શિક્ષણ, આરોગ્ય અને કુદરતને લગતા શબ્દો સરળ સંવાદમાં મદદ કરે છે.",
        "examples": [
            {"text": "શિક્ષણ જીવનને ઉજ્જવળ બનાવે છે.", "translation": "શિક્ષણનું મહત્વ", "audio_url": ""},
            {"text": "સ્વચ્છ વાતાવરણ સારું આરોગ્ય આપે છે.", "translation": "આરોગ્યનું મહત્વ", "audio_url": ""}
        ],
        "vocabulary_cards": [
            {"word": "શિક્ષણ", "translation": "વિદ્યા", "meaning": "જ્ઞાન અને સંસ્કાર મેળવવાની પ્રક્રિયા", "example": "શિક્ષણ દરેક વ્યક્તિનો અધિકાર છે."},
            {"word": "આરોગ્ય", "translation": "તંદુરસ્તી", "meaning": "શારીરિક અને માનસિક સુખાકારી", "example": "આરોગ્ય એ સૌથી મોટી સંપત્તિ છે."},
            {"word": "પર્યાવરણ", "translation": "કુદરતી પરિસર", "meaning": "આપણી આસપાસનું કુદરતી વાતાવરણ", "example": "પર્યાવરણનું રક્ષણ કરવું જરૂરી છે."},
            {"word": "તક", "translation": "અવસર", "meaning": "આગળ વધવા માટેની અનુકૂળ સ્થિતિ", "example": "સાક્ષરતા નવી તકો લાવે છે."},
            {"word": "પ્રગતિ", "translation": "વિકાસ", "meaning": "સતત આગળ વધવું અને સુધારો થવો", "example": "મહેનતથી પ્રગતિ થાય છે."}
        ],
        "xp_reward": 30,
        "quizzes": [
            {"quiz_type": "mcq", "question": "જ્ઞાન પ્રાપ્ત કરવાની પ્રક્રિયાને શું કહે છે?", "options": ["શિક્ષણ", "રમત", "ઊંઘ", "વિશ્રામ"], "correct_answer": "શિક્ષણ", "explanation": "શિક્ષણ એટલે વ્યવસ્થિત રીતે જ્ઞાન મેળવવું.", "difficulty": "Easy", "points": 10}
        ]
    },
    "Bengali": {
        "order_index": 7,
        "title": "দৈনন্দিন প্রয়োজনীয় শব্দভাণ্ডার ও অর্থ",
        "description": "প্রতিদিনের গুরুত্বপূর্ণ শব্দ, তাদের অর্থ এবং বাক্যে ব্যবহারের সঠিক নিয়ম শিখুন।",
        "category": "Vocabulary",
        "level": "Beginner",
        "reading_material": "সমৃদ্ধ শব্দভাণ্ডার ভাষা শিক্ষার মূল ভিত্তি। শিক্ষা, স্বাস্থ্য এবং পরিবেশ সম্পর্কিত শব্দ যোগাযোগকে অত্যন্ত সহজ এবং সাবলীল করে তোলে।",
        "examples": [
            {"text": "শিক্ষা সমাজকে আলোকিত করে।", "translation": "শিক্ষার গুরুত্ব", "audio_url": ""},
            {"text": "পরিষ্কার পরিবেশ সুস্বাস্থ্য প্রদান করে।", "translation": "স্বাস্থ্যের গুরুত্ব", "audio_url": ""}
        ],
        "vocabulary_cards": [
            {"word": "শিক্ষা", "translation": "বিদ্যার্জন", "meaning": "পদ্ধতিগত জ্ঞান ও গুণাবলী অর্জনের প্রক্রিয়া", "example": "শিক্ষা জীবনের শ্রেষ্ঠ সম্পদ।"},
            {"word": "স্বাস্থ্য", "translation": "সুস্থতা", "meaning": "শারীরিক ও মানসিক সুস্থ থাকার অবস্থা", "example": "স্বাস্থ্য সুরক্ষায় পুষ্টিকর খাদ্য প্রয়োজন।"},
            {"word": "পরিবেশ", "translation": "প্রকৃতি", "meaning": "আমাদের চারপাশের প্রাকৃতিক পরিমণ্ডল", "example": "পরিবেশ রক্ষা করা আমাদের দায়িত্ব।"},
            {"word": "সুযোগ", "translation": "অনুকূল সময়", "meaning": "উন্নতি করার অনুকূল অবস্থা", "example": "সাক্ষরতা নতুন কাজের সুযোগ তৈরি করে।"},
            {"word": "উন্নতি", "translation": "প্রগতি", "meaning": "ক্রমাগত সামনে এগিয়ে চলা", "example": "পরিশ্রমে উন্নতি নিশ্চিত হয়।"}
        ],
        "xp_reward": 30,
        "quizzes": [
            {"quiz_type": "mcq", "question": "জ্ঞান অর্জনের প্রক্রিয়াকে কী বলা হয়?", "options": ["শিক্ষা", "খেলা", "ঘুম", "ভ্রমণ"], "correct_answer": "শিক্ষা", "explanation": "শিক্ষা হলো নিয়মতান্ত্রিক জ্ঞানার্জন।", "difficulty": "Easy", "points": 10}
        ]
    },
    "Punjabi": {
        "order_index": 7,
        "title": "ਰੋਜ਼ਾਨਾ ਜ਼ਰੂਰੀ ਸ਼ਬਦਾਵਲੀ ਅਤੇ ਅਰਥ",
        "description": "ਰੋਜ਼ਾਨਾ ਵਰਤੋਂ ਦੇ ਮੁੱਖ ਸ਼ਬਦ, ਉਹਨਾਂ ਦੇ ਅਰਥ ਅਤੇ ਵਾਕਾਂ ਵਿੱਚ ਵਰਤੋਂ ਸਿੱਖੋ।",
        "category": "Vocabulary",
        "level": "Beginner",
        "reading_material": "ਅਮੀਰ ਸ਼ਬਦਾਵਲੀ ਭਾਸ਼ਾ ਦੀ ਸਮਝ ਅਤੇ ਆਤਮ-ਵਿਸ਼ਵਾਸ ਨੂੰ ਵਧਾਉਂਦੀ ਹੈ। ਸਿੱਖਿਆ, ਸਿਹਤ ਅਤੇ ਵਾਤਾਵਰਣ ਨਾਲ ਜੁੜੇ ਸ਼ਬਦ ਗੱਲਬਾਤ ਨੂੰ ਸਪਸ਼ਟ ਕਰਦੇ ਹਨ।",
        "examples": [
            {"text": "ਸਿੱਖਿਆ ਹਰ ਇਨਸਾਨ ਨੂੰ ਕਾਬਲ ਬਣਾਉਂਦੀ ਹੈ।", "translation": "ਸਿੱਖਿਆ ਦਾ ਮਹੱਤਵ", "audio_url": ""},
            {"text": "ਸਾਫ਼ ਵਾਤਾਵਰਣ ਚੰਗੀ ਸਿਹਤ ਦਿੰਦਾ ਹੈ।", "translation": "ਸਿਹਤ ਦਾ ਮਹੱਤਵ", "audio_url": ""}
        ],
        "vocabulary_cards": [
            {"word": "ਸਿੱਖਿਆ", "translation": "ਪੜ੍ਹਾਈ", "meaning": "ਗਿਆਨ ਅਤੇ ਚੰਗੇ ਗੁਣ ਹਾਸਲ ਕਰਨ ਦੀ ਪ੍ਰਕਿਰਿਆ", "example": "ਸਿੱਖਿਆ ਜ਼ਿੰਦਗੀ ਦਾ ਚਾਨਣ ਹੈ।"},
            {"word": "ਸਿਹਤ", "translation": "ਤੰਦਰੁਸਤੀ", "meaning": "ਸਰੀਰਕ ਅਤੇ ਮਾਨਸਿਕ ਤੌਰ 'ਤੇ ਨਰੋਆ ਹੋਣਾ", "example": "ਸਿਹਤ ਸਭ ਤੋਂ ਵੱਡੀ ਦੌਲਤ ਹੈ।"},
            {"word": "ਵਾਤਾਵਰਣ", "translation": "ਕੁਦਰਤ", "meaning": "ਸਾਡੇ ਆਲੇ-ਦੁਆਲੇ ਦਾ ਕੁਦਰਤੀ ਮਾਹੌਲ", "example": "ਰੁੱਖ ਲਗਾ ਕੇ ਵਾਤਾਵਰਣ ਬਚਾਓ।"},
            {"word": "ਮੌਕਾ", "translation": "ਅਵਸਰ", "meaning": "ਤਰੱਕੀ ਕਰਨ ਲਈ ਅਨੁਕੂਲ ਹਾਲਾਤ", "example": "ਸਾਖਰਤਾ ਨਵੇਂ ਰੁਜ਼ਗਾਰ ਦੇ ਮੌਕੇ ਲਿਆਉਂਦੀ ਹੈ।"},
            {"word": "ਤਰੱਕੀ", "translation": "ਵਿਕਾਸ", "meaning": "ਲਗਾਤਾਰ ਅੱਗੇ ਵਧਣਾ", "example": "ਮਿਹਨਤ ਨਾਲ ਤਰੱਕੀ ਹੁੰਦੀ ਹੈ।"}
        ],
        "xp_reward": 30,
        "quizzes": [
            {"quiz_type": "mcq", "question": "ਗਿਆਨ ਹਾਸਲ ਕਰਨ ਦੀ ਪ੍ਰਕਿਰਿਆ ਨੂੰ ਕੀ ਕਹਿੰਦੇ ਹਨ?", "options": ["ਸਿੱਖਿਆ", "ਖੇਡ", "ਨੀਂਦ", "ਆਰਾਮ"], "correct_answer": "ਸਿੱਖਿਆ", "explanation": "ਸਿੱਖਿਆ ਗਿਆਨ ਹਾਸਲ ਕਰਨ ਦਾ ਸਾਧਨ ਹੈ।", "difficulty": "Easy", "points": 10}
        ]
    }
}

def seed_complete_catalog():
    from app.models.models import LessonAnswer, LessonAttempt, UserLesson, VoiceRecording, LearningPlanItem
    db = SessionLocal()
    try:
        # Delete dependent tables first
        db.query(VoiceRecording).delete()
        db.query(LearningPlanItem).delete()
        db.query(LessonAnswer).delete()
        db.query(LessonAttempt).delete()
        db.query(UserLesson).delete()
        db.query(Quiz).delete()
        db.query(Lesson).delete()
        db.commit()

        total_lessons = 0
        total_quizzes = 0

        for lang, lessons in MULTILINGUAL_LESSON_DATA.items():
            # Gather base lessons + vocabulary lesson
            all_lang_lessons = list(lessons)
            
            # Ensure Words category is properly labeled
            for les in all_lang_lessons:
                if les.get("order_index") == 2:
                    les["category"] = "Words"

            # Append Vocabulary lesson if not already present
            if lang in VOCABULARY_LESSONS:
                all_lang_lessons.append(VOCABULARY_LESSONS[lang])

            print(f"Seeding {len(all_lang_lessons)} lessons for language: {lang}...")

            for les_data in all_lang_lessons:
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

        print(f"[SUCCESS] Successfully seeded {total_lessons} lessons and {total_quizzes} quizzes across 10 languages!")
    finally:
        db.close()

if __name__ == "__main__":
    seed_complete_catalog()
