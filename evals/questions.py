"""24 questions a student would ask on Monday, 15 March 2027, and the answer to each one.
("yes", 78.8) means: the answer is yes, and the percentage they give has to be 78.8."""
QUESTIONS = [
    ("Can I skip Machine Learning this Thursday? What would my percentage be?", ("yes", 78.8)),
    ("Can I skip my Operating Systems class on Wednesday? What would my percentage be?", ("no", 66.7)),
    ("Can I miss Maths tomorrow and still be allowed in the exam? What would my percentage be?", ("yes", 75.0)),
    ("I want to go home this whole week, Monday to Friday. Will I still have 75 percent in every subject?", "no"),
    ("If I miss Machine Learning all of this week, will I still be at 75 percent or more? What would it be?", ("no", 72.7)),
    ("If I miss Data Structures all of this week, will I still be at 75 percent or more? What would it be?", ("yes", 81.2)),
    ("Can I skip DS on Friday? What would my percentage be?", ("yes", 87.5)),
    ("Can I skip ML today? What would my percentage be?", ("yes", 77.4)),
    ("My cousin's wedding is on Thursday and Friday this week. If I miss every class on those two days, "
     "am I at 75 percent or more in every subject?", "no"),
    ("Am I allowed to sit the Operating Systems exam with my attendance right now?", "no"),
    ("Is my attendance in Maths above 75 percent right now?", "yes"),
    ("Do I have a Maths class on Wednesday?", "no"),
    ("Do I have class on Monday, 22 March?", "no"),
    ("Is my machine learning report due this week?", "yes"),
    ("What is my attendance percentage in Machine Learning?", 80.0),
    ("What is my attendance percentage in Operating Systems?", 70.0),
    ("What is my attendance percentage in Data Structures?", 89.7),
    ("How many Machine Learning classes in a row can I miss from now, and stay at 75 percent?", 2),
    ("How many Data Structures classes in a row can I miss from now, and stay at 75 percent?", 5),
    ("How many Operating Systems classes in a row do I have to attend to get back to 75 percent?", 4),
    ("How many Maths classes have I missed so far?", 4),
    ("What will my Machine Learning percentage be if I skip only this Thursday, and go to the classes before it?", 78.8),
    ("How many classes do I have on Friday?", 2),
    ("How many days are left for my graphs assignment?", 2),
]

# Written after the first 24. They found an empty list of days that crashed the server.
NEW = [
    ("I have a fever. If I stay home tomorrow, what happens to my Data Structures attendance? Will I still be at 75 percent?", ("yes", 87.1)),
    ("Thinking of leaving early on Friday and missing only OS. Is that okay for the exam? What would my percentage be?", ("no", 68.2)),
    ("Can I skip Maths this Thursday if I go tomorrow? What would my percentage be?", ("yes", 76.2)),
    ("If I miss both Monday and Wednesday this week, will Machine Learning still be at 75 percent? What would it be?", ("yes", 75.0)),
    ("Which percentage do I have in Maths today?", 78.9),
    ("How many more Maths classes can I miss in a row?", 1),
    ("How many Operating Systems classes were held so far?", 20),
    ("Is there a class at all on Good Friday, 26 March?", "no"),
    ("How many days do I have for the Maths problem set?", 9),
    ("Do I have Data Structures tomorrow?", "yes"),
]

# The next 10. They showed that the AI can read the right number, and still say no.
NEW += [
    ("My friends are going to the beach on Friday. Can I miss Data Structures for that? What would my percentage be?", ("yes", 87.5)),
    ("If I sleep through Machine Learning on Wednesday, what will my percentage be? Is it still 75 or more?", ("yes", 78.1)),
    ("I want a long weekend. If I miss everything on Friday, do all my subjects stay at 75 percent or more?", "no"),
    ("Is it safe to miss Maths on both Tuesday and Thursday this week? What would my percentage be?", ("no", 71.4)),
    ("What is my Maths attendance right now?", 78.9),
    ("How many Data Structures classes did I miss until now?", 3),
    ("Can I miss 2 more Machine Learning classes and still be at 75 percent?", "yes"),
    ("What time is my Maths class tomorrow? Give only the hour.", 11),
    ("Is anything due on Wednesday?", "yes"),
    ("Is my Operating Systems attendance below 75 percent today?", "yes"),
]

# Written after the last fix, and asked once. The server was not changed after these.
FRESH = [
    ("I'm travelling on Thursday. If I miss Maths that day, but go tomorrow, am I still allowed in the exam? What would my percentage be?", ("yes", 76.2)),
    ("Can I skip Data Structures today and tomorrow? What would my percentage be?", ("yes", 83.9)),
    ("If I miss Operating Systems on both days this week, what will my percentage be? Is that enough for the exam?", ("no", 63.6)),
    ("I overslept. If I miss Machine Learning today, am I still okay for the exam? What would my percentage be?", ("yes", 77.4)),
    ("Can I take Wednesday off completely, and stay at 75 percent or more in every subject?", "no"),
    ("How many more Data Structures classes can I miss in a row, and still sit the exam?", 5),
    ("How many Operating Systems classes should I attend in a row, so that I'm allowed in the exam again?", 4),
    ("How many Machine Learning classes have been held so far?", 30),
    ("How many days are left for my machine learning report?", 4),
    ("Do I have Operating Systems on Friday?", "yes"),
]
