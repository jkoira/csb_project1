LINK: https://github.com/jkoira/csb_project1

Installation instructions are included in readme file.

## FLAW 1: Broken Access Control (A01:2021)
exact source link pinpointing flaw 1: https://github.com/jkoira/csb_project1/blob/bc13ea0fa919d889e61fc0b866f223bf7cc455ef/polls/views.py#L60

Description of flaw 1: Broken access control vulnerability is in the question editing functionality. The edit_question() function requires the user to be authenticated, but it does not verify whether the authenticated user owns the question being edited. So any authenticated user can modify another user’s question by accessing its edit URL.

I tested the vulnerability by logging in as a regular user (test-user1) and editing question owned by the administrator. 

How to fix it: Restrict editing to the question's owner. The database query should include an ownership check:
question = get_object_or_404(Question, pk=question_id, owner=request.user)
The ”owner=request.user” ensures that users can only access the editing functionality for their own questions. If a user attempts to edit another user’s question, Django returns a 404 error.
I tested the fix by attempting to edit the administrator’s question while logged in as test-user1. After applying the ownership check, the application denied access. I also tested that editing succeeded when I was logged in as the owner of the question.


## FLAW 2: Cryptographic Failures (A02:2021)

exact source link pinpointing flaw 2: https://github.com/jkoira/csb_project1/blob/bc13ea0fa919d889e61fc0b866f223bf7cc455ef/polls/views.py#L93
Description of flaw 2: The application uses SHA-256 without salt to store and verify question access codes. The vulnerability is located in the check_access_code() function in polls/views.py.

SHA-256 is not suitable for storing passwords because it is designed to be fast. Without a random salt, an attacker can test possible access codes efficiently and guess the password. 

I demonstrated the vulnerability by storing the SHA-256 hash of a test access code in the database. I used Django shell  to compare the stored hash against hashes generated from a small list of possible access codes. 

How to fix it: The vulnerability can be fixed by replacing the unsalted SHA-256 with Django’s built-in password hashing functions. 
The application should use to storing an access code: ”question.access_code_hash = make_password(access_code)” and for verifying the access code: ”if check_password(entered_code, question.access_code_hash):”

Django’s password hashing uses a random salt and a password-suitable hashing algorithm, so the guessing of the password is more difficult. 
I tested the fix by storing a new hash using make_password() and updating the verification function to use check_password(). I generated two hashes from the same access code with SHA-256 and Django’s password hashing and documented these in screenshots. I also tested the access code functionality in the browser. 


## FLAW 3: Injection (A03:2021)

exact source link pinpointing flaw 3: https://github.com/jkoira/csb_project1/blob/bc13ea0fa919d889e61fc0b866f223bf7cc455ef/polls/views.py#L158
Description of flaw 3: The application contains an SQL injection vulnerability in the question search functionality. It is located in the ”search_questions()” function in polls/views.py.

The function takes the search term entered by user and inserts it directly into a SQL query. Because the input is not handled as a query parameter, user can modify the SQL query’s structure instead of only searching for question text. 

I tested the vulnerability by entering the input ” ’ OR 1=1 --” into the search field. This changes the query to be always true. Because of that, application shows all questions in result, even if the input does not match the text. 

How to fix it: The vulnerability can be fixed by replacing the manual SQL query with Django’s ORM: ”question = Question.objects.filter(question_text__icontains=search_term)”. It handles user input as data and not insert it directly into SQL query. This way the search term can’t change the query’s structure. 
I tested the fix by entering the same SQL injection input again. Now the application shows ”No questions found” instead of returning all the questions. 


## FLAW 4: Identification and Authentication Failures (A07:2021)

exact source link pinpointing flaw 4: https://github.com/jkoira/csb_project1/blob/bc13ea0fa919d889e61fc0b866f223bf7cc455ef/mysite/settings.py#L130
and
https://github.com/jkoira/csb_project1/blob/bc13ea0fa919d889e61fc0b866f223bf7cc455ef/mysite/urls.py#L27

Description of flaw 4: The application contains an authentication security weakness because it does not limit the number of failed logins. The login page uses Django’s built-in LoginView, which does not include protection against brute-force password attacks. 
I tested the vulnerability using the application’s login page at account/login. I entered an incorrect password six times. The application shows normal error message and did not restrict new login attempts. 

How to fix it: The vulnerability can be fixed by installing django-axes package, which monitors failed login attempts and temporarily blocks new login attempts. The fix is located in settings.py. I set the attempt limit to five and after that the user can’t try login in five minutes. I tested that the limitations works and documented it in screenshots. 


## FLAW 5: Security Logging and Monitoring Failures (A09:2021)

exact source link pinpointing flaw 5: https://github.com/jkoira/csb_project1/blob/bc13ea0fa919d889e61fc0b866f223bf7cc455ef/polls/views.py#L68

Description of flaw 5: The application does not generate security audit logs for question edits. When a user edits a question, the application saves the change to the database, but does not record which user performed the edit or which question was edited. Because of the flaw 1, the broken access control vulnerability, the user can edit another user’s question, which is harder to investigate afterward because of missing log monitoring. 
I demostrated the vulnerability by editing a question and checking server output. This is documented in screenshots. 

How to fix it: The issue can be fixed by adding security logging to the edit_question() function using Python’s logging module. After a question edit, the application record the username and question id: ”logger.warning("Question edited: user=%s, question_id=%s", request.user.username, question.id,)”. These events are written to security.log file with timestamp. 
I tested the fix by editing the question again and verified that the log file contained a marking with username, question id and timestamp. 
