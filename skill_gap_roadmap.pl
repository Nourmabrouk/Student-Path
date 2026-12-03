:- use_module(library(lists)).

has_skill(StudentID, Skill) :-
    student_skill(StudentID, Skill), !.

has_skill(StudentID, Skill) :-
    completed_courses(StudentID, Course),
    course(Course, Skill).

has_skill(StudentID, Skill) :-
    completed_projects(StudentID, Project),
    project(Project, Skill).

missing_required_skills(StudentID, Career, Missing) :-
    findall(Skill,
        (required_skill(Career, Skill),
         \+ has_skill(StudentID, Skill)),
        Raw),
    sort(Raw, Missing).

all_prerequisites(Skill, AllPrereqs) :-
    findall(P, prerequisite(Skill, P), Direct),
    all_prerequisites_many(Direct, [Skill], Found),
    sort(Found, AllPrereqs).

all_prerequisites_many([], _, []).

all_prerequisites_many([Skill | Rest], Seen, Result) :-
    member(Skill, Seen), !,
    all_prerequisites_many(Rest, Seen, Result).

all_prerequisites_many([Skill | Rest], Seen, [Skill | Result]) :-
    findall(P, prerequisite(Skill, P), Direct),
    append(Direct, Rest, NewQueue),
    all_prerequisites_many(NewQueue, [Skill | Seen], Result).

missing_prerequisites(StudentID, Skill, Missing) :-
    all_prerequisites(Skill, Prereqs),
    findall(P,
        (member(P, Prereqs),
         \+ has_skill(StudentID, P)),
        Raw),
    sort(Raw, Missing).

can_learn_now(StudentID, Skill) :-
    findall(P, prerequisite(Skill, P), Prereqs),
    forall(member(P, Prereqs), has_skill(StudentID, P)).

skill_gap(StudentID, Career, Gap) :-
    missing_required_skills(StudentID, Career, MissingRequired),
    findall(P,
        (member(S, MissingRequired),
         missing_prerequisites(StudentID, S, Pre),
         member(P, Pre)),
        PrereqGaps),
    append(MissingRequired, PrereqGaps, AllGap),
    sort(AllGap, Gap).

next_skills_to_learn(StudentID, Career, NextSkills) :-
    skill_gap(StudentID, Career, Gap),
    include(can_learn_now(StudentID), Gap, Raw),
    sort(Raw, NextSkills).

roadmap(StudentID, Career, Ordered) :-
    skill_gap(StudentID, Career, Gap),
    order_skills(Gap, Gap, [], Ordered).

order_skills([], _, Done, Done) :- !.

order_skills(Remaining, Gap, Done, Ordered) :-
    include(ready(Gap, Done), Remaining, Ready),
    Ready \= [],
    append(Done, Ready, NewDone),
    subtract(Remaining, Ready, NewRemaining),
    order_skills(NewRemaining, Gap, NewDone, Ordered).

order_skills(Remaining, _, Done, Ordered) :-
    append(Done, Remaining, Ordered).

ready(Gap, Done, Skill) :-
    findall(P,
        (prerequisite(Skill, P), member(P, Gap)),
        NeededHere),
    forall(member(P, NeededHere), member(P, Done)).

skill_progress(StudentID, Career, Have, Missing, Percentage) :-
    findall(S, required_skill(Career, S), Raw),
    sort(Raw, Required),
    include(has_skill(StudentID), Required, Have),
    exclude(has_skill(StudentID), Required, Missing),
    length(Required, Total),
    length(Have, HaveCount),
    (Total =:= 0
    -> Percentage = 0
    ; Percentage is round((HaveCount / Total) * 100)).

show_skill_gap(StudentID, Career) :-
    skill_progress(StudentID, Career, Have, Missing, Percentage),
    skill_gap(StudentID, Career, AllGap),
    format('~nSkill gap for student ~w -> ~w~n',
           [StudentID, Career]),
    format('Already have: ~w~n', [Have]),
    format('Missing required skills: ~w~n', [Missing]),
    format('All missing skills including prerequisites: ~w~n',
           [AllGap]),
    format('Progress: ~w%~n', [Percentage]).

show_roadmap(StudentID, Career) :-
    roadmap(StudentID, Career, Steps),
    format('~nRoadmap for student ~w -> ~w~n',
           [StudentID, Career]),
    (Steps == []
    -> format('Nothing left to learn.~n', [])
    ; print_steps(Steps, 1)),
    next_skills_to_learn(StudentID, Career, Next),
    format('Can start now: ~w~n', [Next]).

print_steps([], _).

print_steps([Skill | Rest], N) :-
    (course(Course, Skill)
    -> true
    ; Course = no_course),
    format('~w. ~w (course: ~w)~n',
           [N, Skill, Course]),
    N1 is N + 1,
    print_steps(Rest, N1).
