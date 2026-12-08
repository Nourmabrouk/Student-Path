
% =====================================
% SKILL GAP AND ROADMAP
% =====================================


% =====================================
% 1. BASIC LIST OPERATIONS
% =====================================

% Check if an element exists in a list

my_member(X, [X|_]).

my_member(X, [_|Tail]) :-
    my_member(X, Tail).


% Join two lists

my_append([], List, List).

my_append([Head|Tail], List, [Head|Result]) :-
    my_append(Tail, List, Result).


% Remove all occurrences of an element

my_remove(_, [], []).

my_remove(X, [X|Tail], Result) :-
    my_remove(X, Tail, Result).

my_remove(X, [Head|Tail], [Head|Result]) :-
    X \= Head,
    my_remove(X, Tail, Result).


% Remove duplicates while keeping the first occurrence

my_unique(List, Unique) :-
    my_unique_acc(List, [], Unique).

my_unique_acc([], _, []).

my_unique_acc([Head|Tail], Seen, Result) :-
    my_member(Head, Seen), !,
    my_unique_acc(Tail, Seen, Result).

my_unique_acc([Head|Tail], Seen, [Head|Result]) :-
    my_unique_acc(Tail, [Head|Seen], Result).


% Count list elements

my_length([], 0).

my_length([_|Tail], N) :-
    my_length(Tail, N1),
    N is N1 + 1.


% =====================================
% 2. CONNECT PREREQUISITES
% =====================================

% Connect with prerequisites/2 in knowledge_base.pl

skill_prerequisites(Skill, List) :-
    prerequisites(Skill, List).

% Skills without prerequisites

skill_prerequisites(Skill, []) :-
    \+ prerequisites(Skill, _).


% =====================================
% 3. CHECK STUDENT SKILLS
% =====================================

has_skill(StudentID, Skill) :-
    student_skill(StudentID, Skill), !.

has_skill(StudentID, Skill) :-
    completed_courses(StudentID, Course),
    course(Course, Skill), !.

has_skill(StudentID, Skill) :-
    completed_projects(StudentID, Project),
    project(Project, Skill).


% =====================================
% 4. FILTER LISTS
% =====================================

% Get skills the student already has

filter_have([], _, []).

filter_have([Skill|Tail], StudentID, [Skill|Result]) :-
    has_skill(StudentID, Skill), !,
    filter_have(Tail, StudentID, Result).

filter_have([_|Tail], StudentID, Result) :-
    filter_have(Tail, StudentID, Result).


% Get skills the student is missing

filter_missing([], _, []).

filter_missing([Skill|Tail], StudentID, [Skill|Result]) :-
    \+ has_skill(StudentID, Skill), !,
    filter_missing(Tail, StudentID, Result).

filter_missing([_|Tail], StudentID, Result) :-
    filter_missing(Tail, StudentID, Result).


% =====================================
% 5. MISSING REQUIRED SKILLS
% =====================================

missing_required_skills(StudentID, Career, Missing) :-
    required_skills(Career, Required),
    filter_missing(Required, StudentID, Missing).


% =====================================
% 6. GET ALL PREREQUISITES
% =====================================

all_prerequisites(Skill, AllPrereqs) :-
    skill_prerequisites(Skill, Direct),
    all_prerequisites_many(Direct, [Skill], Found),
    my_unique(Found, AllPrereqs).


all_prerequisites_many([], _, []).

% Skip a skill if we already visited it

all_prerequisites_many([Skill|Rest], Seen, Result) :-
    my_member(Skill, Seen), !,
    all_prerequisites_many(Rest, Seen, Result).

% Visit a new prerequisite

all_prerequisites_many([Skill|Rest], Seen, [Skill|Result]) :-
    skill_prerequisites(Skill, Direct),
    my_append(Direct, Rest, NewQueue),
    all_prerequisites_many(NewQueue, [Skill|Seen], Result).


% =====================================
% 7. MISSING PREREQUISITES
% =====================================

missing_prerequisites(StudentID, Skill, Missing) :-
    all_prerequisites(Skill, Prereqs),
    filter_missing(Prereqs, StudentID, Missing).


% =====================================
% 8. COLLECT PREREQUISITE GAPS
% =====================================

collect_prerequisite_gaps([], _, []).

collect_prerequisite_gaps([Skill|Tail], StudentID, Result) :-
    missing_prerequisites(StudentID, Skill, Missing),
    collect_prerequisite_gaps(Tail, StudentID, Rest),
    my_append(Missing, Rest, Result).


% =====================================
% 9. COMPLETE SKILL GAP
% =====================================

skill_gap(StudentID, Career, Gap) :-
    missing_required_skills(StudentID, Career, MissingRequired),
    collect_prerequisite_gaps(MissingRequired, StudentID, PrereqGaps),
    my_append(MissingRequired, PrereqGaps, AllGap),
    my_unique(AllGap, Gap).


% =====================================
% 10. CHECK WHAT STUDENT CAN LEARN NOW
% =====================================

can_learn_now(StudentID, Skill) :-
    skill_prerequisites(Skill, Prereqs),
    filter_missing(Prereqs, StudentID, Missing),
    Missing = [].


filter_ready([], _, _, []).

filter_ready([Skill|Tail], Gap, Done, [Skill|Result]) :-
    ready(Gap, Done, Skill), !,
    filter_ready(Tail, Gap, Done, Result).

filter_ready([_|Tail], Gap, Done, Result) :-
    filter_ready(Tail, Gap, Done, Result).


ready(Gap, Done, Skill) :-
    skill_prerequisites(Skill, Prereqs),
    check_prerequisites(Prereqs, Gap, Done).


check_prerequisites([], _, _).

check_prerequisites([P|Tail], Gap, Done) :-
    ( my_member(P, Gap)
    -> my_member(P, Done)
    ; true
    ),
    check_prerequisites(Tail, Gap, Done).


next_skills_to_learn(StudentID, Career, NextSkills) :-
    skill_gap(StudentID, Career, Gap),
    filter_can_learn(Gap, StudentID, NextSkills).


filter_can_learn([], _, []).

filter_can_learn([Skill|Tail], StudentID, [Skill|Result]) :-
    can_learn_now(StudentID, Skill), !,
    filter_can_learn(Tail, StudentID, Result).

filter_can_learn([_|Tail], StudentID, Result) :-
    filter_can_learn(Tail, StudentID, Result).


% =====================================
% 11. ORDERED ROADMAP
% =====================================

roadmap(StudentID, Career, Ordered) :-
    skill_gap(StudentID, Career, Gap),
    order_skills(Gap, Gap, [], Ordered).


order_skills([], _, Done, Done).

order_skills(Remaining, Gap, Done, Ordered) :-
    filter_ready(Remaining, Gap, Done, Ready),
    Ready = [_|_],
    my_append(Done, Ready, NewDone),
    remove_ready(Remaining, Ready, NewRemaining),
    order_skills(NewRemaining, Gap, NewDone, Ordered).


remove_ready([], _, []).

remove_ready([Skill|Tail], Ready, Result) :-
    my_member(Skill, Ready), !,
    remove_ready(Tail, Ready, Result).

remove_ready([Skill|Tail], Ready, [Skill|Result]) :-
    remove_ready(Tail, Ready, Result).


% =====================================
% 12. SKILL PROGRESS
% =====================================

skill_progress(StudentID, Career, Have, Missing, Percentage) :-
    required_skills(Career, Required),

    filter_have(Required, StudentID, Have),

    filter_missing(Required, StudentID, Missing),

    my_length(Required, Total),

    my_length(Have, HaveCount),

    ( Total =:= 0
    -> Percentage = 0
    ; Percentage is round((HaveCount / Total) * 100)
    ).


% =====================================
% 13. DISPLAY SKILL GAP
% =====================================

show_skill_gap(StudentID, Career) :-

    skill_progress(
        StudentID,
        Career,
        Have,
        Missing,
        Percentage
    ),

    skill_gap(StudentID, Career, AllGap),

    format('~nSkill gap for student ~w -> ~w~n',
           [StudentID, Career]),

    format('Already have: ~w~n', [Have]),

    format('Missing required skills: ~w~n', [Missing]),

    format('All missing skills including prerequisites: ~w~n',
           [AllGap]),

    format('Progress: ~w%~n', [Percentage]).


% =====================================
% 14. DISPLAY ROADMAP
% =====================================

show_roadmap(StudentID, Career) :-

    roadmap(StudentID, Career, Steps),

    format('~nRoadmap for student ~w -> ~w~n',
           [StudentID, Career]),

    ( Steps = []
    -> format('Nothing left to learn.~n', [])
    ; print_steps(Steps, 1)
    ),

    next_skills_to_learn(StudentID, Career, Next),

    format('Can start now: ~w~n', [Next]).


% =====================================
% 15. PRINT ROADMAP STEPS
% =====================================

print_steps([], _).

print_steps([Skill|Rest], N) :-

    ( course(Course, Skill)
    -> true
    ; Course = no_course
    ),

    format('~w. ~w (course: ~w)~n',
           [N, Skill, Course]),

    N1 is N + 1,

    print_steps(Rest, N1).

