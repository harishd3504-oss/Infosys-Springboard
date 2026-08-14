INSERT INTO assessments (id, title, description, language, total_questions) VALUES
(1, 'Initial Literacy Assessment', 'Basic reading, writing and comprehension assessment', 'English', 10)
ON CONFLICT (id) DO NOTHING;

INSERT INTO questions (assessment_id, question_text, question_type, option_a, option_b, option_c, option_d, correct_answer, marks) VALUES
(1, 'Which word is a noun?', 'MCQ', 'Run', 'Beautiful', 'Teacher', 'Quickly', 'C', 1),
(1, 'What is the opposite of "Hot"?', 'MCQ', 'Warm', 'Cold', 'Boiling', 'Sunny', 'B', 1),
(1, 'Identify the verb in the sentence: "The cat sleeps on the sofa."', 'MCQ', 'Cat', 'Sleeps', 'Sofa', 'The', 'B', 1),
(1, 'Choose the correct spelling:', 'MCQ', 'Recieve', 'Receive', 'Receeve', 'Recive', 'B', 1),
(1, 'Which punctuation mark ends a question?', 'MCQ', 'Period (.)', 'Comma (,)', 'Exclamation mark (!)', 'Question mark (?)', 'D', 1),
(1, 'What is the plural of "child"?', 'MCQ', 'Childs', 'Childrens', 'Children', 'Childes', 'C', 1),
(1, 'Which of these is a complete sentence?', 'MCQ', 'Running fast.', 'Because I said so.', 'She reads a book.', 'The tall tree.', 'C', 1),
(1, 'What does the word "Enormous" mean?', 'MCQ', 'Very small', 'Very fast', 'Very big', 'Very loud', 'C', 1),
(1, 'Fill in the blank: "He ______ to the store yesterday."', 'MCQ', 'Go', 'Goes', 'Went', 'Going', 'C', 1),
(1, 'Which sentence uses correct capitalization?', 'MCQ', 'i live in new york.', 'I live in New York.', 'I live in new York.', 'i Live In New york.', 'B', 1);

INSERT INTO lessons (title, content, difficulty_level, language) VALUES
('The Alphabet and Sounds', 'Learn the English alphabet and basic sounds. A is for Apple, B is for Boy, C is for Cat. Practice saying these letters out loud.', 'Beginner', 'English'),
('Basic Greetings', 'Learn how to greet people. Hello, How are you?, Good morning, Good night. Practice saying these phrases with a friend.', 'Beginner', 'English'),
('Forming Simple Sentences', 'A simple sentence has a subject and a verb. For example: "The dog barks." or "She is reading." Practice writing your own simple sentences.', 'Intermediate', 'English'),
('Everyday Vocabulary', 'Learn words for everyday items: Table, Chair, Book, Pen, Water, Food. Try to point to these items in your house and name them in English.', 'Intermediate', 'English'),
('Reading Comprehension: Short Story', 'Read the following story: "Once upon a time, there was a little bird. It wanted to fly high in the sky..." Practice reading it out loud and summarize it.', 'Advanced', 'English'),
('Writing Formal Emails', 'Learn how to structure a formal email. Start with a greeting like "Dear Mr. Smith," state your purpose clearly, and end with "Sincerely, [Your Name]."', 'Advanced', 'English');
