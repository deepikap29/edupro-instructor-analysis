# 🎓 EduPro — Instructor Performance and Course Quality Evaluation

A data-driven framework to evaluate instructor effectiveness, course quality
consistency, and the relationship between teaching expertise and learner
satisfaction on the EduPro online learning platform.

## 📁 Project Structure

```
EduPro_Instructor_Analysis/
├── app.py                       # Streamlit dashboard (main entry point)
├── requirements.txt
├── README.md
├── .gitignore
├── data/
│   ├── generate_sample_data.py  # Creates synthetic sample data (schema-matched)
│   ├── Teachers.csv             # (generated)
│   ├── Courses.csv              # (generated)
│   └── Transactions.csv         # (generated)
├── src/
│   ├── data_loader.py           # Joins Teachers <-> Transactions <-> Courses
│   ├── eda_analysis.py          # Full EDA script -> saves plots to outputs/
│   └── convert_excel_to_csv.py  # Converts the real .xlsx workbook to CSVs
└── outputs/                     # Generated plots + summary CSVs (created on run)
```

## 🚀 Quick Start (VS Code)

### 1. Open the project
Unzip the project folder and open it in VS Code: `File > Open Folder...`

### 2. Create a virtual environment (recommended)
Open the VS Code integrated terminal (`` Ctrl+` ``) and run:

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Generate the sample dataset
The repo ships without data so it stays lightweight. Generate a realistic,
schema-matched synthetic dataset with:

```bash
python data/generate_sample_data.py
```

This creates `data/Teachers.csv`, `data/Courses.csv`, and
`data/Transactions.csv` (60 instructors, 150 courses, 4,000 enrollments).

### 5a. Run the EDA script (plots + console insights)

```bash
python src/eda_analysis.py
```

Saves 8 charts and 2 summary CSVs to `outputs/`, and prints KPIs +
leaderboard to the console.

### 5b. Run the Streamlit dashboard

```bash
streamlit run app.py
```

Opens at `http://localhost:8501` with:
- 🏆 Instructor performance leaderboard
- 📈 Experience vs rating scatter plots
- 🔥 Course quality heatmaps (category × level)
- 🧠 Expertise-wise performance comparisons
- Sidebar filters: expertise, course category, course level, rating range slider

## 🔄 Using Your Real EduPro Data

Once you have the real `EduPro_Online_Platform.xlsx` file (with **Teachers**,
**Courses**, and **Transactions** sheets), convert it into the project's CSVs:

```bash
python src/convert_excel_to_csv.py path/to/EduPro_Online_Platform.xlsx
```

This overwrites the synthetic CSVs in `data/` with your real data. No other
code changes are needed — `src/data_loader.py`, `src/eda_analysis.py`, and
`app.py` all read from the same CSV files regardless of source.

> **Expected columns**
> - **Teachers**: `TeacherID, TeacherName, Age, Gender, Expertise, YearsOfExperience, TeacherRating`
> - **Courses**: `CourseID, CourseName, CourseCategory, CourseLevel, CourseRating`
> - **Transactions**: `TransactionID, CourseID, TeacherID`

## 📊 Key Analytical Questions Answered

1. What is the overall distribution of instructor ratings?
2. Do instructors with more experience receive higher ratings?
3. Is there a relationship between `TeacherRating` and `CourseRating`?
4. Which expertise areas consistently deliver high-quality courses?
5. Are highly rated instructors associated with higher enrollments?
6. How does course quality vary by category and level?
7. How consistent is each instructor's teaching quality across courses?

## 📈 KPIs Tracked

| KPI | Description |
|---|---|
| Average Teacher Rating | Teaching quality benchmark |
| Average Course Rating | Content effectiveness |
| Rating Consistency Index | Instructor reliability (1 / (1 + std of course ratings)) |
| Experience Impact Score | Correlation of tenure with rating |
| Enrollment Influence Ratio | Instructor-driven demand (enrollments by rating tier) |

## 🐙 Push This Project to GitHub

From inside the project folder (with venv activated), run:

```bash
git init
git add .
git commit -m "Initial commit: EduPro Instructor Performance & Course Quality Evaluation"
git branch -M main
```

Then create a new **empty** repository on GitHub (no README/license, so it
doesn't conflict) at https://github.com/new, name it e.g.
`edupro-instructor-analysis`, and run:

```bash
git remote add origin https://github.com/<your-username>/edupro-instructor-analysis.git
git push -u origin main
```

You'll be prompted for GitHub credentials — use a
[Personal Access Token](https://github.com/settings/tokens) as the password
if prompted (GitHub no longer accepts account passwords over HTTPS).

### Optional: Deploy the dashboard for free
Push to GitHub, then go to [share.streamlit.io](https://share.streamlit.io),
connect your GitHub account, pick this repo, set the main file to `app.py`,
and deploy — you'll get a public URL for the live dashboard.

## 🧰 Tech Stack

- **Python** (pandas, numpy) — data processing
- **Matplotlib / Seaborn** — static EDA visualizations
- **Streamlit + Plotly** — interactive web dashboard
- **openpyxl** — reading the source Excel workbook

## 📝 License

This project is provided as-is for educational/analytical purposes.
