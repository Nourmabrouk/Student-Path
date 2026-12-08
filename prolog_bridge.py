
from pathlib import Path
import re

from pyswip import Prolog


# ==========================================
# CUSTOM ERRORS
# ==========================================

class PrologError(Exception):
    pass


class ValidationError(Exception):
    pass


# ==========================================
# STUDENT VALIDATION
# ==========================================

def validate_student(student):

    if not isinstance(student, dict):
        raise ValidationError("Invalid student information.")

    name = str(student.get("name", "")).strip()

    if not name:
        raise ValidationError("Please enter your name.")

    year = str(student.get("year", ""))

    if year not in ["1", "2", "3", "4", "5"]:
        raise ValidationError("Invalid academic year.")

    list_fields = [
        "interests",
        "skills",
        "courses",
        "projects"
    ]

    for field in list_fields:

        if not isinstance(student.get(field, []), list):
            raise ValidationError(
                f"{field} must be a list."
            )

        for item in student.get(field, []):

            if not isinstance(item, str):
                raise ValidationError(
                    f"Invalid value in {field}."
                )

            if not re.fullmatch(r"[a-zA-Z0-9_]+", item):
                raise ValidationError(
                    f"Invalid value: {item}"
                )

    student["name"] = name

    return student


# ==========================================
# PROLOG BRIDGE
# ==========================================

class PrologBridge:

    STUDENT_ID = "current_student"

    def __init__(self):

        self.prolog = Prolog()

        base_path = Path(__file__).resolve().parent

        knowledge_base = base_path / "knowledge_base.pl"
        roadmap_file = base_path / "skill_gap_roadmap.pl"

        if not knowledge_base.exists():
            raise PrologError(
                "knowledge_base.pl was not found."
            )

        if not roadmap_file.exists():
            raise PrologError(
                "skill_gap_roadmap.pl was not found."
            )

        try:
            self.prolog.consult(str(knowledge_base))
            self.prolog.consult(str(roadmap_file))

        except Exception as error:
            raise PrologError(
                f"Could not load Prolog files: {error}"
            )

    # ======================================
    # QUERY HELPERS
    # ======================================

    def _query(self, query):

        try:
            return list(self.prolog.query(query))

        except Exception as error:
            raise PrologError(
                f"Prolog query failed: {error}"
            )

    def _safe_query(self, query):

        try:
            return list(self.prolog.query(query))

        except Exception:
            return []

    def _text(self, value):

        return str(value)

    def _list(self, value):

        if value is None:
            return []

        return [
            self._text(item)
            for item in value
        ]

    # ======================================
    # CATALOG
    # ======================================

    def catalog(self):

        careers = [
            self._text(result["Career"])
            for result in self._query(
                "career(Career)"
            )
        ]

        descriptions = {}

        for career in careers:

            results = self._query(
                f"career_description({career}, Description)"
            )

            if results:
                descriptions[career] = self._text(
                    results[0]["Description"]
                )

        interests = sorted(set(
            self._text(result["Interest"])
            for result in self._query(
                "career_interest(_, Interest)"
            )
        ))

        career_skills = {}

        for career in careers:

            # Try the singular predicate first
            results = self._safe_query(
                f"required_skill({career}, Skill)"
            )

            if results:
                career_skills[career] = [
                    self._text(result["Skill"])
                    for result in results
                ]

            else:
                # Alternative: required_skills(Career, List)
                results = self._safe_query(
                    f"required_skills({career}, Skills)"
                )

                if results:
                    career_skills[career] = self._list(
                        results[0]["Skills"]
                    )
                else:
                    career_skills[career] = []

        courses = [
            (
                self._text(result["Course"]),
                self._text(result["Skill"])
            )
            for result in self._query(
                "course(Course, Skill)"
            )
        ]

        projects = [
            (
                self._text(result["Project"]),
                self._text(result["Skill"])
            )
            for result in self._query(
                "project(Project, Skill)"
            )
        ]

        skills = set()

        for career_skills_list in career_skills.values():
            skills.update(career_skills_list)

        for course, skill in courses:
            skills.add(skill)

        for project, skill in projects:
            skills.add(skill)

        for result in self._safe_query(
            "prerequisites(Skill, _)"
        ):
            skills.add(self._text(result["Skill"]))

        return {
            "careers": careers,
            "career_descriptions": descriptions,
            "interests": interests,
            "career_skills": career_skills,
            "skills": sorted(skills),
            "courses": courses,
            "projects": projects
        }

    # ======================================
    # CLEAR OLD STUDENT DATA
    # ======================================

    def _clear_student(self):

        predicates = [
            "student_skill",
            "completed_courses",
            "completed_projects"
        ]

        for predicate in predicates:

            self._query(
                f"retractall({predicate}({self.STUDENT_ID}, _))"
            )

    # ======================================
    # LOAD STUDENT DATA
    # ======================================

    def _load_student(self, student):

        student = validate_student(student)

        self._clear_student()

        for skill in student["skills"]:

            self._query(
                f"assertz(student_skill({self.STUDENT_ID}, {skill}))"
            )

        for course in student["courses"]:

            self._query(
                f"assertz(completed_courses({self.STUDENT_ID}, {course}))"
            )

        for project in student["projects"]:

            self._query(
                f"assertz(completed_projects({self.STUDENT_ID}, {project}))"
            )

    # ======================================
    # GET STUDENT SKILLS
    # ======================================

    def _student_skills(self):

        results = self._query(
            f"has_skill({self.STUDENT_ID}, Skill)"
        )

        return [
            self._text(result["Skill"])
            for result in results
        ]

    # ======================================
    # CAREER RECOMMENDATIONS
    # ======================================

    def recommend(self, student):

        self._load_student(student)

        student_interests = set(student["interests"])
        student_skills = set(student["skills"])
        student_courses = set(student["courses"])
        student_projects = set(student["projects"])

        catalog = self.catalog()
        recommendations = []

        # Convert completed courses and projects into skills
        course_skills = {
            skill
            for course, skill in catalog["courses"]
            if course in student_courses
        }

        project_skills = {
            skill
            for project, skill in catalog["projects"]
            if project in student_projects
        }

        resource_skills = (
            course_skills | project_skills
        ) - student_skills

        # Get all student skills from Prolog once
        all_student_skills = set(self._student_skills())

        for career in catalog["careers"]:

            interest_results = self._query(
                f"career_interest({career}, Interest)"
            )

            career_interests = {
                self._text(result["Interest"])
                for result in interest_results
            }

            shared = student_interests & career_interests

            required = set(
                catalog["career_skills"].get(career, [])
            )

            total = len(required)

            if total == 0:
                continue

            # Interest matching: 50%
            interest_score = (
                len(shared) / len(career_interests) * 100
                if career_interests else 0
            )

            # Direct skills matching: 35%
            matched_skills = student_skills & required

            skill_score = (
                len(matched_skills) / total * 100
            )

            # Courses and projects matching: 15%
            matched_resources = resource_skills & required

            resource_score = (
                len(matched_resources) / total * 100
            )

            score = (
                interest_score * 0.50
                + skill_score * 0.35
                + resource_score * 0.15
            )

            covered = required & all_student_skills

            percent = round(
                len(covered) / total * 100
            )

            if score > 0:

                recommendations.append({
                    "career": career,
                    "score": round(score, 2),
                    "percent": percent,
                    "shared": list(shared)
                })

        recommendations.sort(
            key=lambda item: (
                item["score"],
                len(item["shared"])
            ),
            reverse=True
        )

        return recommendations

    # ======================================
    # BUILD LEARNING ROADMAP
    # ======================================

    def roadmap(self, student, career):

        self._load_student(student)

        student_id = self.STUDENT_ID

        # Get progress information
        progress_results = self._query(
            f"skill_progress({student_id}, {career}, Have, Missing, Percentage)"
        )

        if not progress_results:
            raise PrologError(
                "Could not calculate student progress."
            )

        progress = progress_results[0]

        have = self._list(progress["Have"])
        missing = self._list(progress["Missing"])
        percent = int(progress["Percentage"])

        # Get ordered roadmap
        roadmap_results = self._query(
            f"roadmap({student_id}, {career}, Ordered)"
        )

        ordered_skills = (
            self._list(roadmap_results[0]["Ordered"])
            if roadmap_results else []
        )

        steps = []

        for index, skill in enumerate(ordered_skills, start=1):

            # Get prerequisites
            prereq_results = self._safe_query(
                f"skill_prerequisites({skill}, Prerequisites)"
            )

            prereqs = (
                self._list(prereq_results[0]["Prerequisites"])
                if prereq_results else []
            )

            # Get related courses
            course_results = self._safe_query(
                f"course(Course, {skill})"
            )

            courses = [
                self._text(result["Course"])
                for result in course_results
            ]

            # Get related projects
            project_results = self._safe_query(
                f"project(Project, {skill})"
            )

            projects = [
                self._text(result["Project"])
                for result in project_results
            ]

            # Check whether the skill can be learned now
            ready_results = self._safe_query(
                f"can_learn_now({student_id}, {skill})"
            )

            ready = bool(ready_results)

            steps.append({
                "n": index,
                "skill": skill,
                "prereqs": prereqs,
                "courses": courses,
                "projects": projects,
                "ready": ready
            })

        return {
            "percent": percent,
            "done_count": len(have),
            "total": len(have) + len(missing),
            "have": have,
            "missing": missing,
            "steps": steps
        }
