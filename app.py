
import streamlit as st
import pandas as pd

from prolog_bridge import (
    PrologBridge,
    PrologError,
    ValidationError,
    validate_student,
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Student Career Roadmap",
    page_icon="🎓",
    layout="wide"
)


# ==========================================
# SLATE + MINT DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #222C36;
    color: #E8EEF0;
}

[data-testid="stSidebar"] {
    background-color: #19232C;
    border-right: 1px solid #35434D;
}

h1, h2, h3 {
    color: #A8E6CF !important;
    font-weight: 700;
}

h1 {
    font-size: 34px !important;
}

p, label, .stMarkdown {
    color: #DCE5E8;
}

/* Buttons */
.stButton > button {
    background-color: #A8E6CF !important;
    color: #19232C !important;
    border: 1px solid #A8E6CF !important;
    border-radius: 10px !important;
    font-weight: 800 !important;
    padding: 10px 18px !important;
}

.stButton > button p,
.stButton > button span,
.stButton > button div {
    color: #19232C !important;
    font-weight: 800 !important;
}

.stButton > button:hover {
    background-color: #C6F5DF !important;
    color: #19232C !important;
    border-color: #C6F5DF !important;
}

/* Tabs */
.stTabs [data-baseweb="tab"] {
    color: #C5D0D5 !important;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    color: #A8E6CF !important;
}

/* Inputs */
.stTextInput input,
.stSelectbox [data-baseweb="select"],
.stMultiSelect [data-baseweb="select"] {
    background-color: #303D48;
    color: #FFFFFF !important;
    border-radius: 9px;
}

/* Metrics */
[data-testid="stMetric"] {
    background-color: #303D48;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #465A62;
}

[data-testid="stMetricValue"] {
    color: #A8E6CF !important;
}

[data-testid="stMetricLabel"] {
    color: #C5D0D5 !important;
}

/* Dataframes */
[data-testid="stDataFrame"] {
    background-color: #303D48;
    border: 1px solid #465A62;
    border-radius: 12px;
}

/* Progress */
.stProgress > div > div > div {
    background-color: #A8E6CF !important;
}

[data-testid="stAlert"] {
    border-radius: 10px;
}

hr {
    border-color: #465A62;
}

.stCaption {
    color: #AAB9BF !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# MAIN TITLE
# ==========================================

st.title("🎓 Student Career Recommendation System")

st.caption(
    "Discover your career path and build your learning roadmap."
)


# ==========================================
# PROLOG CONNECTION
# ==========================================

if "bridge" not in st.session_state:

    try:
        st.session_state.bridge = PrologBridge()
        st.session_state.catalog = (
            st.session_state.bridge.catalog()
        )

    except Exception as error:
        st.error(f"Could not connect to Prolog: {error}")
        st.stop()

bridge = st.session_state.bridge
catalog = st.session_state.catalog


# ==========================================
# SESSION DATA
# ==========================================

if "student" not in st.session_state:
    st.session_state.student = None

if "recommendations" not in st.session_state:
    st.session_state.recommendations = []

if "roadmap" not in st.session_state:
    st.session_state.roadmap = None

if "saved_students" not in st.session_state:
    st.session_state.saved_students = {}


def pretty(value):
    return str(value).replace("_", " ").title()


# ==========================================
# SIDEBAR - STUDENT PROFILE
# ==========================================

st.sidebar.title("👤 Student Profile")
st.sidebar.caption("Enter your academic information")

name = st.sidebar.text_input("Student Name")

year = st.sidebar.selectbox(
    "Academic Year",
    ["1", "2", "3", "4", "5"]
)

majors = [
    "Computer Science",
    "Information Technology",
    "Software Engineering",
    "Data Science",
    "Mathematics",
    "Other"
]

major = st.sidebar.selectbox("Major", majors)

interests = st.sidebar.multiselect(
    "Your Interests",
    catalog["interests"],
    format_func=pretty
)

skills = st.sidebar.multiselect(
    "Your Skills",
    catalog["skills"],
    format_func=pretty
)

courses = st.sidebar.multiselect(
    "Completed Courses",
    [course for course, skill in catalog["courses"]],
    format_func=pretty
)

projects = st.sidebar.multiselect(
    "Completed Projects",
    [project for project, skill in catalog["projects"]],
    format_func=pretty
)


# ==========================================
# SAVE PROFILE
# ==========================================

if st.sidebar.button("Save Profile & Recommend"):

    student = {
        "name": name,
        "year": year,
        "major": major,
        "interests": interests,
        "skills": skills,
        "courses": courses,
        "projects": projects
    }

    try:
        student = validate_student(student)

        recommendations = bridge.recommend(student)

        st.session_state.student = student
        st.session_state.recommendations = recommendations
        st.session_state.roadmap = None

        st.session_state.saved_students[name] = student

        st.sidebar.success("Profile saved successfully!")

    except (ValidationError, PrologError) as error:
        st.sidebar.error(str(error))


# ==========================================
# MAIN TABS
# ==========================================

profile_tab, career_tab, roadmap_tab, resources_tab = st.tabs([
    "👤 Profile",
    "🧭 Careers",
    "🗺️ Roadmap",
    "📚 Courses & Projects"
])


# ==========================================
# PROFILE TAB
# ==========================================

with profile_tab:

    st.header("Student Profile")

    student = st.session_state.student

    if student is None:
        st.info("Enter your information from the sidebar.")

    else:

        col1, col2, col3 = st.columns(3)

        col1.metric("Student Name", pretty(student["name"]))
        col2.metric("Academic Year", student["year"])
        col3.metric("Major", student["major"])

        st.subheader("💡 Interests")
        st.write(", ".join(map(pretty, student["interests"])) or "None")

        st.subheader("💻 Skills")
        st.write(", ".join(map(pretty, student["skills"])) or "None")

        st.subheader("📘 Completed Courses")
        st.write(", ".join(map(pretty, student["courses"])) or "None")

        st.subheader("🛠️ Completed Projects")
        st.write(", ".join(map(pretty, student["projects"])) or "None")


# ==========================================
# CAREER RECOMMENDATIONS TAB
# ==========================================

with career_tab:

    st.header("Career Recommendations")

    if st.session_state.student is None:

        st.info("Save your student profile first.")

    else:

        recommendations = st.session_state.recommendations

        if recommendations:

            rows = []

            for item in recommendations:

                rows.append({
                    "Career": pretty(item["career"]),
                    "Match Score": item["score"],
                    "Progress": f'{item["percent"]}%',
                    "Matching Interests": ", ".join(
                        map(pretty, item["shared"])
                    )
                })

            st.dataframe(
                pd.DataFrame(rows),
                hide_index=True,
                use_container_width=True
            )

        else:
            st.warning(
                "No matching careers found. Choose a career manually."
            )

        career = st.selectbox(
            "Choose Your Target Career",
            catalog["careers"],
            format_func=pretty
        )

        st.info(
            catalog["career_descriptions"].get(career, "")
        )

        st.subheader("Required Skills")

        st.write(", ".join(
            map(pretty, catalog["career_skills"].get(career, []))
        ))

        if st.button("Build My Roadmap"):

            try:

                st.session_state.roadmap = bridge.roadmap(
                    st.session_state.student,
                    career
                )

                st.session_state.selected_career = career

                st.success("Your roadmap is ready!")

            except (ValidationError, PrologError) as error:
                st.error(str(error))


# ==========================================
# ROADMAP TAB
# ==========================================

with roadmap_tab:

    st.header("Your Learning Roadmap")

    data = st.session_state.roadmap

    if data is None:

        st.info("Choose a career and build your roadmap first.")

    else:

        st.subheader(
            f"Career: {pretty(st.session_state.selected_career)}"
        )

        col1, col2 = st.columns(2)

        col1.metric("Overall Progress", f'{data["percent"]}%')

        col2.metric(
            "Completed Skills",
            f'{data["done_count"]} / {data["total"]}'
        )

        st.progress(data["percent"] / 100)

        st.subheader("✅ Skills You Already Have")

        st.write(
            ", ".join(map(pretty, data["have"])) or "None"
        )

        st.subheader("📌 Skills You Need")

        st.write(
            ", ".join(map(pretty, data["missing"])) or "None"
        )

        st.subheader("Learning Steps")

        rows = []

        for step in data["steps"]:

            rows.append({
                "Step": step["n"],
                "Skill": pretty(step["skill"]),
                "Prerequisites": ", ".join(
                    map(pretty, step["prereqs"])
                ) or "-",
                "Courses": ", ".join(
                    map(pretty, step["courses"])
                ) or "-",
                "Projects": ", ".join(
                    map(pretty, step["projects"])
                ) or "-",
                "Status": "Start Now" if step["ready"] else "Later"
            })

        if rows:

            st.dataframe(
                pd.DataFrame(rows),
                hide_index=True,
                use_container_width=True
            )

        else:
            st.success("You have completed all required skills!")


# ==========================================
# COURSES & PROJECTS TAB
# ==========================================

with resources_tab:

    st.header("Courses & Projects")

    data = st.session_state.roadmap

    if data is None:

        st.info("Build your roadmap first.")

    else:

        course_rows = []
        project_rows = []

        for step in data["steps"]:

            for course in step["courses"]:

                course_rows.append({
                    "Course": pretty(course),
                    "Related Skill": pretty(step["skill"])
                })

            for project in step["projects"]:

                project_rows.append({
                    "Project": pretty(project),
                    "Related Skill": pretty(step["skill"])
                })

        st.subheader("📘 Recommended Courses")

        if course_rows:

            st.dataframe(
                pd.DataFrame(course_rows),
                hide_index=True,
                use_container_width=True
            )

        else:
            st.info("No courses available.")

        st.subheader("🛠️ Recommended Projects")

        if project_rows:

            st.dataframe(
                pd.DataFrame(project_rows),
                hide_index=True,
                use_container_width=True
            )

        else:
            st.info("No projects available.")


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Student Career Recommendation System | Built with Prolog & Streamlit"
)
