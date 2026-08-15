const fs = require('fs');
const path = require('path');

const transPath = path.join(__dirname, '..', 'frontend', 'src', 'translations.js');
let content = fs.readFileSync(transPath, 'utf-8');

const newKeys = {
  English: {
    courseCompleted: "Course Completed",
    allLessonsCompletedTitle: "All Lessons Completed!",
    allLessonsCompletedDesc: "You have successfully finished all lessons in this course. You can review any lesson anytime or practice your speaking skills.",
    reviewLessonsBtn: "Review Lessons",
    practiceVoiceBtn: "Practice Speaking",
    reviewLessonBtn: "Review Lesson",
    completed: "Completed"
  },
  Hindi: {
    courseCompleted: "पाठ्यक्रम पूर्ण",
    allLessonsCompletedTitle: "सभी पाठ सफलतापूर्वक पूर्ण!",
    allLessonsCompletedDesc: "आपने इस पाठ्यक्रम के सभी पाठ पूरे कर लिए हैं। आप कभी भी किसी भी पाठ की समीक्षा कर सकते हैं या बोलने का अभ्यास कर सकते हैं।",
    reviewLessonsBtn: "पाठों की समीक्षा करें",
    practiceVoiceBtn: "बोलने का अभ्यास करें",
    reviewLessonBtn: "पाठ की समीक्षा करें",
    completed: "पूर्ण"
  },
  Tamil: {
    courseCompleted: "பாடம் நிறைவடைந்தது",
    allLessonsCompletedTitle: "அனைத்துப் பாடங்களும் நிறைவடைந்தன!",
    allLessonsCompletedDesc: "இந்த பாடத்திட்டத்தின் அனைத்துப் பாடங்களையும் நீங்கள் வெற்றிகரமாக முடித்துள்ளீர்கள். எப்போது வேண்டுமானாலும் பாடங்களை மீண்டும் படிக்கலாம் அல்லது பேசும் பயிற்சி செய்யலாம்.",
    reviewLessonsBtn: "பாடங்களை மீண்டும் பார்க்க",
    practiceVoiceBtn: "பேச்சுப் பயிற்சி செய்க",
    reviewLessonBtn: "பாடத்தை மீண்டும் பார்க்க",
    completed: "நிறைவுற்றது"
  },
  Telugu: {
    courseCompleted: "కోర్సు పూర్తయింది",
    allLessonsCompletedTitle: "అన్ని పాఠాలు పూర్తయ్యాయి!",
    allLessonsCompletedDesc: "మీరు ఈ కోర్సులోని అన్ని పాఠాలను విజయవంతంగా పూర్తి చేశారు. మీరు ఎప్పుడైనా పాఠాలను సమీక్షించవచ్చు లేదా సంభాషణ సాధన చేయవచ్చు.",
    reviewLessonsBtn: "పాఠాలను సమీక్షించండి",
    practiceVoiceBtn: "సంభాషణ సాధన చేయండి",
    reviewLessonBtn: "పాఠం సమీక్షించండి",
    completed: "పూర్తయింది"
  },
  Kannada: {
    courseCompleted: "ಕೋರ್ಸ್ ಪೂರ್ಣಗೊಂಡಿದೆ",
    allLessonsCompletedTitle: "ಎಲ್ಲಾ ಪಾಠಗಳು ಪೂರ್ಣಗೊಂಡಿವೆ!",
    allLessonsCompletedDesc: "ನೀವು ಈ ಕೋರ್ಸ್‌ನ ಎಲ್ಲಾ ಪಾಠಗಳನ್ನು ಯಶಸ್ವಿಯಾಗಿ ಮುಗಿಸಿದ್ದೀರಿ. ನೀವು ಯಾವುದೇ ಸಮಯದಲ್ಲಿ ಪಾಠಗಳನ್ನು ಪರಿಶೀಲಿಸಬಹುದು ಅಥವಾ ಮಾತನಾಡುವ ಅಭ್ಯಾಸ ಮಾಡಬಹುದು.",
    reviewLessonsBtn: "ಪಾಠಗಳನ್ನು ಪರಿಶೀಲಿಸಿ",
    practiceVoiceBtn: "ಮಾತನಾಡುವ ಅಭ್ಯಾಸ ಮಾಡಿ",
    reviewLessonBtn: "ಪಾಠ ಪರಿಶೀಲಿಸಿ",
    completed: "ಪೂರ್ಣಗೊಂಡಿದೆ"
  },
  Malayalam: {
    courseCompleted: "കോഴ്സ് പൂർത്തിയായി",
    allLessonsCompletedTitle: "എല്ലാ പാഠങ്ങളും പൂർത്തിയായി!",
    allLessonsCompletedDesc: "ഈ കോഴ്സിലെ എല്ലാ പാഠങ്ങളും നിങ്ങൾ വിജയകരമായി പൂർത്തിയാക്കി. നിങ്ങൾക്ക് എപ്പോൾ വേണമെങ്കിലും പാഠങ്ങൾ പുനരവലോകനം ചെയ്യാം അല്ലെങ്കിൽ സംസാരിക്കാൻ പരിശീലിക്കാം.",
    reviewLessonsBtn: "പാഠങ്ങൾ പുനരവലോകനം ചെയ്യുക",
    practiceVoiceBtn: "സംസാര പരിശീലനം ചെയ്യുക",
    reviewLessonBtn: "പാഠം പുനരവലോകനം ചെയ്യുക",
    completed: "പൂർത്തിയായി"
  },
  Marathi: {
    courseCompleted: "अभ्यासक्रम पूर्ण",
    allLessonsCompletedTitle: "सर्व पाठ यशस्वीरीत्या पूर्ण!",
    allLessonsCompletedDesc: "तुम्ही या अभ्यासक्रमातील सर्व पाठ यशस्वीपणे पूर्ण केले आहेत. तुम्ही कधीही पाठांची उजळणी करू शकता किंवा बोलण्याचा सराव करू शकता.",
    reviewLessonsBtn: "पाठांची उजळणी करा",
    practiceVoiceBtn: "बोलण्याचा सराव करा",
    reviewLessonBtn: "पाठाची उजळणी करा",
    completed: "पूर्ण"
  },
  Gujarati: {
    courseCompleted: "કોર્સ પૂર્ણ થયો",
    allLessonsCompletedTitle: "બધા પાઠ સફળતાપૂર્વક પૂર્ણ!",
    allLessonsCompletedDesc: "તમે આ કોર્સના તમામ પાઠ સફળતાપૂર્વક પૂર્ણ કર્યા છે. તમે ગમે ત્યારે પાઠનું પુનરાવર્તન કરી શકો છો અથવા બોલવાની પ્રેક્ટિસ કરી શકો છો.",
    reviewLessonsBtn: "પાઠોનું પુનરાવર્તન કરો",
    practiceVoiceBtn: "બોલવાની પ્રેક્ટિસ કરો",
    reviewLessonBtn: "પાઠનું પુનરાવર્તન કરો",
    completed: "પૂર્ણ"
  },
  Bengali: {
    courseCompleted: "কোর্স সমাপ্ত",
    allLessonsCompletedTitle: "সকল পাঠ সফলভাবে সম্পন্ন!",
    allLessonsCompletedDesc: "আপনি এই কোর্সের সমস্ত পাঠ সফলভাবে শেষ করেছেন। আপনি যেকোনো সময় পাঠের পুনরাবৃত্তি করতে পারেন বা কথা বলার অনুশীলন করতে পারেন।",
    reviewLessonsBtn: "পাঠ পুনরাবৃত্তি করুন",
    practiceVoiceBtn: "কথা বলার অনুশীলন করুন",
    reviewLessonBtn: "পাঠ পর্যালোচনা করুন",
    completed: "সম্পন্ন"
  },
  Punjabi: {
    courseCompleted: "ਕੋਰਸ ਪੂਰਾ ਹੋਇਆ",
    allLessonsCompletedTitle: "ਸਾਰੇ ਪਾਠ ਸਫਲਤਾਪੂਰਵਕ ਮੁਕੰਮਲ!",
    allLessonsCompletedDesc: "ਤੁਸੀਂ ਇਸ ਕੋਰਸ ਦੇ ਸਾਰੇ ਪਾਠ ਸਫਲਤਾਪੂਰਵਕ ਮੁਕੰਮਲ ਕਰ ਲਏ ਹਨ। ਤੁਸੀਂ ਕਿਸੇ ਵੀ ਸਮੇਂ ਪਾਠਾਂ ਦੀ ਦੁਹਰਾਈ ਕਰ ਸਕਦੇ ਹੋ ਜਾਂ ਬੋਲਣ ਦਾ ਅਭਿਆਸ ਕਰ ਸਕਦੇ ਹੋ।",
    reviewLessonsBtn: "ਪਾਠਾਂ ਦੀ ਦੁਹਰਾਈ ਕਰੋ",
    practiceVoiceBtn: "ਬੋਲਣ ਦਾ ਅਭਿਆਸ ਕਰੋ",
    reviewLessonBtn: "ਪਾਠ ਦੀ ਦੁਹਰਾਈ ਕਰੋ",
    completed: "ਮੁਕੰਮਲ"
  }
};

for (const [lang, keys] of Object.entries(newKeys)) {
  const langKey = `"${lang}": {`;
  const idx = content.indexOf(langKey);
  if (idx !== -1) {
    let insertion = `"${lang}": {\n`;
    for (const [k, v] of Object.entries(keys)) {
      insertion += `    "${k}": "${v}",\n`;
    }
    content = content.replace(langKey, insertion);
  }
}

fs.writeFileSync(transPath, content, 'utf-8');
console.log("Successfully injected course completion keys across all 10 languages!");
