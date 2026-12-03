:-dynamic student/2.
:-dynamic student_year/2.
:- dynamic student_major/2.
:-dynamic student_interest/2.
:-dynamic student_skill/2.
:-dynamic completed_courses/2.
:-dynamic completed_projects/2.

add_student(ID,Name,Year,Major):- assertz(student(ID,Name)),assertz(student_year(ID,Year)),assertz(student_major(ID,Major)).
add_interest(ID,Interest):-assertz(student_interest(ID,Interest)).
add_skill(ID,Skill):-assertz(student_skill(ID,Skill)).
add_completed_courses(ID,Course):- assertz(completed_courses(ID,Course)).
add_completed_projects(ID,Project):- assertz(completed_projects(ID,Project)).

update_student_year(ID,NewYear):-retractall(student_year(ID,_)),assertz(student_year(ID,NewYear)).

student_profile(ID, Name, Year, Major) :- student(ID, Name),
student_year(ID, Year),student_major(ID, Major).


show_data(ID) :- student(ID, Name),
student_year(ID, Year),
student_major(ID, Major),
format('Name: ~w~nYear: ~w~nMajor: ~w~n',[Name, Year, Major]).

show_skill(ID) :- findall(Skill,student_skill(ID, Skill),Skills),
format('Skills: ~w~n', [Skills]).

show_interest(ID) :-findall(Interest, student_interest(ID, Interest),Interests),
format('Interests: ~w~n', [Interests]).

show_completed_courses(ID) :-completed_courses(ID, Course),
format('Completed Course: ~w~n', [Course]).

show_completed_projects(ID) :-completed_projects(ID, Project),
format('Completed Project: ~w~n', [Project]).

remove_interest(ID,Interest):-retract(student_interest(ID,Interest)).
remove_skill(ID,Skill):-retract(student_skill(ID,Skill)).

delete_student(ID):-retractall(student(ID,_)),retractall(student_yaer(ID,_)),
retractall(student_major(ID,_)),
retractall(student_interest(ID,_)),retractall(student_skill(ID,_)),retractall(completed_courses(ID,_)),retractall(completed_projects(ID,_)).
