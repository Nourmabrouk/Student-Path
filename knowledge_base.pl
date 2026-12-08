
% =====================================
% KNOWLEDGE BASE
% Student Career Recommendation System
% =====================================


% =====================================
% 1. Career Paths
% =====================================

career(software_engineer).
career(data_scientist).
career(cybersecurity_specialist).
career(ai_engineer).


% =====================================
% 2. Career Descriptions
% =====================================

career_description(software_engineer,
    'Develops software applications and systems').

career_description(data_scientist,
    'Analyzes data and builds predictive models').

career_description(cybersecurity_specialist,
    'Protects systems and networks from cyber threats').

career_description(ai_engineer,
    'Builds intelligent systems using AI and ML').


% =====================================
% 3. Career Interests
% =====================================

career_interest(software_engineer, programming).
career_interest(software_engineer, software_development).

career_interest(data_scientist, data).
career_interest(data_scientist, analytics).
career_interest(data_scientist, mathematics).

career_interest(cybersecurity_specialist, security).
career_interest(cybersecurity_specialist, networking).

career_interest(ai_engineer, artificial_intelligence).
career_interest(ai_engineer, machine_learning).
career_interest(ai_engineer, robotics).


% =====================================
% 4. Required Skills
% =====================================

required_skills(software_engineer,
    [programming,
     data_structures,
     algorithms,
     databases,
     web_development]).

required_skills(data_scientist,
    [python,
     statistics,
     mathematics,
     data_analysis,
     machine_learning]).

required_skills(cybersecurity_specialist,
    [networking,
     linux,
     programming,
     cryptography,
     ethical_hacking]).

required_skills(ai_engineer,
    [python,
     mathematics,
     statistics,
     machine_learning,
     deep_learning]).


% =====================================
% 5. Skill Prerequisites
% =====================================

prerequisites(programming, [computer_basics]).

prerequisites(data_structures, [programming]).

prerequisites(algorithms, [programming]).

prerequisites(databases, [computer_basics]).

prerequisites(web_development, [programming]).

prerequisites(python, [programming]).

prerequisites(statistics, [mathematics]).

prerequisites(data_analysis, [python]).

prerequisites(machine_learning, [python, statistics]).

prerequisites(networking, [computer_basics]).

prerequisites(linux, [computer_basics]).

prerequisites(cryptography, [mathematics]).

prerequisites(ethical_hacking, [networking, linux]).

prerequisites(deep_learning, [machine_learning, mathematics]).


% =====================================
% 6. Courses and Related Skills
% =====================================

course(computer_basics_course, computer_basics).

course(introduction_to_programming, programming).

course(data_structures_course, data_structures).

course(algorithms_course, algorithms).

course(sql_database_course, databases).

course(web_development_course, web_development).

course(python_for_data_science, python).

course(statistics_course, statistics).

course(mathematics_fundamentals, mathematics).

course(data_analysis_course, data_analysis).

course(machine_learning_course, machine_learning).

course(computer_networking_course, networking).

course(linux_fundamentals, linux).

course(cryptography_course, cryptography).

course(ethical_hacking_course, ethical_hacking).

course(deep_learning_course, deep_learning).


% =====================================
% 7. Projects and Related Skills
% =====================================

project(student_management_system, databases).

project(personal_portfolio_website, web_development).

project(algorithm_visualizer, algorithms).

project(data_analysis_dashboard, data_analysis).

project(house_price_prediction, machine_learning).

project(data_visualization_project, statistics).

project(network_scanner, networking).

project(password_security_checker, cryptography).

project(vulnerability_scanner, ethical_hacking).

project(image_classification_system, deep_learning).

project(chatbot_project, machine_learning).

project(ai_prediction_system, python).

project(basic_computer_lab, computer_basics).

project(simple_calculator, programming).

project(matrix_operations, mathematics).


% =====================================
% 8. Student Data
% =====================================

:- dynamic student_skill/2.
:- dynamic completed_courses/2.
:- dynamic completed_projects/2.

