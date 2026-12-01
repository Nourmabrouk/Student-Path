
% =====================================
 %  KNOWLEDGE BASE
 % Career Recommendation System
% =====================================
% 1. Career Paths

career(software_engineer).
career(data_scientist).
career(cybersecurity_specialist).
career(ai_engineer).


% 2. Required Skills for Each Career

% Software Engineer
required_skill(software_engineer, programming).
required_skill(software_engineer, data_structures).
required_skill(software_engineer, algorithms).
required_skill(software_engineer, databases).
required_skill(software_engineer, web_development).

% Data Scientist
required_skill(data_scientist, python).
required_skill(data_scientist, statistics).
required_skill(data_scientist, mathematics).
required_skill(data_scientist, data_analysis).
required_skill(data_scientist, machine_learning).

% Cybersecurity Specialist
required_skill(cybersecurity_specialist, networking).
required_skill(cybersecurity_specialist, linux).
required_skill(cybersecurity_specialist, programming).
required_skill(cybersecurity_specialist, cryptography).
required_skill(cybersecurity_specialist, ethical_hacking).

% AI Engineer
required_skill(ai_engineer, python).
required_skill(ai_engineer, mathematics).
required_skill(ai_engineer, statistics).
required_skill(ai_engineer, machine_learning).
required_skill(ai_engineer, deep_learning).

% 3. Skill Prerequisites
prerequisite(programming, computer_basics).
prerequisite(data_structures, programming).
prerequisite(algorithms, programming).
prerequisite(databases, computer_basics).
prerequisite(web_development, programming).
prerequisite(python, programming).
prerequisite(statistics, mathematics).
prerequisite(data_analysis, python).
prerequisite(machine_learning, python).
prerequisite(machine_learning, statistics).
prerequisite(networking, computer_basics).
prerequisite(linux, computer_basics).
prerequisite(cryptography, mathematics).
prerequisite(ethical_hacking, networking).
prerequisite(ethical_hacking, linux).
prerequisite(deep_learning, machine_learning).
prerequisite(deep_learning, mathematics).

% 4. Courses and Their Related Skills
course(introduction_to_programming, programming).
course(data_structures_course, data_structures).
course(algorithms_course, algorithms).
course(sql_database_course, databases).
course(web_development_course, web_development).
course(python_for_data_science, python).
course(statistics_course, statistics).
course(data_analysis_course, data_analysis).
course(machine_learning_course, machine_learning).
course(computer_networking_course, networking).
course(linux_fundamentals, linux).
course(cryptography_course, cryptography).
course(ethical_hacking_course, ethical_hacking).
course(deep_learning_course, deep_learning).

% 5. Projects and Their Related Skills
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

