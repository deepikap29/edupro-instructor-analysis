"""
app.py
------
EduPro — Instructor Performance and Course Quality Evaluation
Streamlit dashboard.

Run:
    streamlit run app.py

Modules:
    1. Instructor performance leaderboard
    2. Experience vs rating scatter plots
    3. Course quality heatmaps
    4. Expertise-wise performance comparisons

Filters:
    - Instructor expertise filter
    - Course category & level selectors
    - Rating range slider
"""

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.append(str(Path(__file__).parent / "src"))
from data_loader import (  # noqa: E402
    build_master_dataframe,
    teacher_level_summary,
    rating_consistency_index,
)

st.set_page_config(
    page_title="EduPro | Instructor & Course Quality",
    page_icon="🎓",
    layout="wide",
)


@st.cache_data
def load_data():
    master = build_master_dataframe()
    teachers_summary = teacher_level_summary(master)
    consistency_df = rating_consistency_index(master)
    return master, teachers_summary, consistency_df


master, teachers_summary, consistency_df = load_data()

# ----------------------------------------------------------------------------
# Sidebar filters
# ----------------------------------------------------------------------------
st.sidebar.header("🔎 Filters")

expertise_options = sorted(master["Expertise"].unique())
selected_expertise = st.sidebar.multiselect(
    "Instructor Expertise", expertise_options, default=expertise_options
)

category_options = sorted(master["CourseCategory"].unique())
selected_categories = st.sidebar.multiselect(
    "Course Category", category_options, default=category_options
)

level_options = sorted(master["CourseLevel"].unique())
selected_levels = st.sidebar.multiselect(
    "Course Level", level_options, default=level_options
)

rating_min, rating_max = st.sidebar.slider(
    "Teacher Rating Range",
    min_value=1.0, max_value=5.0, value=(1.0, 5.0), step=0.1,
)

filtered = master[
    master["Expertise"].isin(selected_expertise)
    & master["CourseCategory"].isin(selected_categories)
    & master["CourseLevel"].isin(selected_levels)
    & master["TeacherRating"].between(rating_min, rating_max)
]

filtered_teacher_summary = teachers_summary[
    teachers_summary["TeacherID"].isin(filtered["TeacherID"].unique())
]

st.sidebar.markdown("---")
st.sidebar.caption(
    f"Showing **{filtered_teacher_summary.shape[0]}** instructors, "
    f"**{filtered['CourseID'].nunique()}** courses, "
    f"**{filtered.shape[0]}** enrollments."
)

# ----------------------------------------------------------------------------
# Header + KPIs
# ----------------------------------------------------------------------------
st.title("🎓 EduPro — Instructor Performance & Course Quality Evaluation")
st.caption("A data-driven framework evaluating teaching effectiveness and course quality consistency.")

if filtered.empty:
    st.warning("No data matches the current filters. Adjust the filters in the sidebar.")
    st.stop()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Avg Teacher Rating", f"{filtered_teacher_summary['TeacherRating'].mean():.2f}")
k2.metric("Avg Course Rating", f"{filtered['CourseRating'].mean():.2f}")
k3.metric(
    "Rating Consistency (avg)",
    f"{consistency_df[consistency_df['TeacherID'].isin(filtered['TeacherID'].unique())]['RatingConsistencyIndex'].mean():.3f}",
)
k4.metric("Instructors", filtered_teacher_summary.shape[0])
k5.metric("Total Enrollments", filtered.shape[0])

st.markdown("---")

# ----------------------------------------------------------------------------
# Module 1: Instructor performance leaderboard
# ----------------------------------------------------------------------------
st.header("🏆 Instructor Performance Leaderboard")

leaderboard_cols = [
    "TeacherName", "Expertise", "YearsOfExperience", "TeacherRating",
    "AvgCourseRating", "Enrollments", "DistinctCoursesTaught",
]
leaderboard = filtered_teacher_summary[leaderboard_cols].sort_values(
    "TeacherRating", ascending=False
).reset_index(drop=True)
leaderboard.index += 1

st.dataframe(
    leaderboard.style.background_gradient(subset=["TeacherRating"], cmap="RdYlGn", vmin=1, vmax=5),
    use_container_width=True,
    height=380,
)

top_n = st.slider("Show top N instructors in chart", 5, min(30, len(leaderboard)), min(10, len(leaderboard)))
fig_leaderboard = px.bar(
    leaderboard.head(top_n).sort_values("TeacherRating"),
    x="TeacherRating", y="TeacherName", orientation="h",
    color="TeacherRating", color_continuous_scale="RdYlGn",
    hover_data=["Expertise", "Enrollments"],
    title=f"Top {top_n} Instructors by Rating",
)
st.plotly_chart(fig_leaderboard, use_container_width=True)

st.markdown("---")

# ----------------------------------------------------------------------------
# Module 2: Experience vs rating scatter plots
# ----------------------------------------------------------------------------
st.header("📈 Experience vs Rating")

col1, col2 = st.columns(2)
with col1:
    fig_exp_teacher = px.scatter(
        filtered_teacher_summary, x="YearsOfExperience", y="TeacherRating",
        color="Expertise", size="Enrollments", hover_name="TeacherName",
        trendline="ols", title="Experience vs Teacher Rating",
    )
    st.plotly_chart(fig_exp_teacher, use_container_width=True)

with col2:
    fig_exp_course = px.scatter(
        filtered, x="YearsOfExperience", y="CourseRating",
        color="CourseCategory", opacity=0.5,
        trendline="ols", title="Experience vs Course Rating",
    )
    st.plotly_chart(fig_exp_course, use_container_width=True)

corr_t = filtered_teacher_summary["YearsOfExperience"].corr(filtered_teacher_summary["TeacherRating"])
corr_c = filtered["YearsOfExperience"].corr(filtered["CourseRating"])
st.info(
    f"**Correlation (Experience ↔ Teacher Rating): {corr_t:.3f}**  |  "
    f"**Correlation (Experience ↔ Course Rating): {corr_c:.3f}**"
)

st.markdown("---")

# ----------------------------------------------------------------------------
# Module 3: Course quality heatmaps
# ----------------------------------------------------------------------------
st.header("🔥 Course Quality Heatmap")

pivot = filtered.pivot_table(
    index="CourseCategory", columns="CourseLevel", values="CourseRating", aggfunc="mean"
).round(2)
fig_heatmap = px.imshow(
    pivot, text_auto=True, color_continuous_scale="RdYlGn", zmin=1, zmax=5,
    aspect="auto", title="Average Course Rating: Category x Level",
)
st.plotly_chart(fig_heatmap, use_container_width=True)

gender_level = (
    filtered.groupby(["CourseLevel", "Gender"])["CourseRating"].mean().reset_index()
)
fig_gender = px.bar(
    gender_level, x="CourseLevel", y="CourseRating", color="Gender", barmode="group",
    title="Average Course Rating by Gender and Level",
    category_orders={"CourseLevel": ["Beginner", "Intermediate", "Advanced"]},
)
st.plotly_chart(fig_gender, use_container_width=True)

st.markdown("---")

# ----------------------------------------------------------------------------
# Module 4: Expertise-wise performance comparisons
# ----------------------------------------------------------------------------
st.header("🧠 Expertise-wise Performance")

fig_expertise = px.box(
    filtered, x="Expertise", y="CourseRating", color="Expertise",
    title="Course Rating Distribution by Instructor Expertise",
    points="outliers",
)
fig_expertise.update_layout(showlegend=False)
st.plotly_chart(fig_expertise, use_container_width=True)

col3, col4 = st.columns(2)
with col3:
    rating_tier_order = ["High", "Mid", "Low"]
    fig_tier = px.box(
        filtered_teacher_summary, x="RatingTier", y="Enrollments", color="RatingTier",
        category_orders={"RatingTier": rating_tier_order},
        title="Enrollments by Instructor Rating Tier",
    )
    st.plotly_chart(fig_tier, use_container_width=True)

with col4:
    top_consistency = consistency_df[
        consistency_df["TeacherID"].isin(filtered["TeacherID"].unique())
    ].head(15)
    fig_consistency = px.bar(
        top_consistency.sort_values("RatingConsistencyIndex"),
        x="RatingConsistencyIndex", y="TeacherName", orientation="h",
        title="Top 15 Most Consistent Instructors",
    )
    st.plotly_chart(fig_consistency, use_container_width=True)

st.markdown("---")
st.caption(
    "Built for the EduPro Instructor Performance and Course Quality Evaluation project. "
    "Data-driven, instructor-first analytics for platform quality assurance."
)
