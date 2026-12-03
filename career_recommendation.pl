% =========================================================
% Member 3 - Career Recommendation
% Works with:
%   knowledge_base.pl
%   studentprofile.pl
%
% Required predicates from the other files:
%   career/1
%   required_skill/2
%   student_interest/2
% =========================================================

% An interest matches a career when it is also listed as one
% of that career's required skills in the knowledge base.
% This uses the facts already defined by Member 1 and Member 2;
% no duplicate career or student facts are needed here.

matched_interests(StudentID, Career, Matches) :-
    findall(
        Interest,
        (
            student_interest(StudentID, Interest),
            required_skill(Career, Interest)
        ),
        RawMatches
    ),
    sort(RawMatches, Matches).

% Score = number of distinct student interests that match
% the career's required skills.
match_score(StudentID, Career, Score) :-
    career(Career),
    matched_interests(StudentID, Career, Matches),
    length(Matches, Score).

% A career is recommended only if at least one interest matches.
suitable_career(StudentID, Career) :-
    match_score(StudentID, Career, Score),
    Score > 0.

% Detailed recommendation:
% Career name, match score, and the matched interests.
career_recommendation(StudentID, Career, Score, Matches) :-
    suitable_career(StudentID, Career),
    matched_interests(StudentID, Career, Matches),
    length(Matches, Score).

% Return ALL matching careers, sorted from highest score to lowest.
% Ties are ordered alphabetically by career name.
% Result format: rec(Career, Score, MatchedInterests)
recommend_careers(StudentID, Recommendations) :-
    findall(
        key(NegScore, Career)-rec(Career, Score, Matches),
        (
            career_recommendation(StudentID, Career, Score, Matches),
            NegScore is -Score
        ),
        Unsorted
    ),
    keysort(Unsorted, Sorted),
    extract_recommendations(Sorted, Recommendations).

extract_recommendations([], []).
extract_recommendations([_-Recommendation | Rest], [Recommendation | Tail]) :-
    extract_recommendations(Rest, Tail).

% Return only the first N recommendations.
top_recommendations(StudentID, N, Recommendations) :-
    integer(N),
    N >= 0,
    recommend_careers(StudentID, AllRecommendations),
    take_first(N, AllRecommendations, Recommendations).

take_first(0, _, []) :- !.
take_first(_, [], []) :- !.
take_first(N, [Head | Tail], [Head | Rest]) :-
    N > 0,
    NextN is N - 1,
    take_first(NextN, Tail, Rest).

% Optional helper: show recommendations in a readable format.
show_recommendations(StudentID) :-
    recommend_careers(StudentID, Recommendations),
    (
        Recommendations = []
        ->
        format('No career recommendations found for student ~w.~n', [StudentID])
        ;
        forall(
            member(rec(Career, Score, Matches), Recommendations),
            format('Career: ~w | Match score: ~w | Matching interests: ~w~n',
                   [Career, Score, Matches])
        )
    ).

% =========================================================
% IMPORTANT DATA NOTE
% student_interest(StudentID, Interest) values must use the
% same atoms as required_skill(Career, Skill), for example:
% programming, python, mathematics, machine_learning,
% networking, linux, web_development.
% =========================================================
