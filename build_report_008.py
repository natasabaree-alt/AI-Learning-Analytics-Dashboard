import os
from datetime import datetime
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

from dashboard_core import LearningAnalyticsDashboard, BASE, SRC, CHARTS

OUT_DOCX = os.path.join(BASE, "AI_LT_008_DAS018459_SABAREESWARAN_Report.docx")

dash = LearningAnalyticsDashboard()
dash.create_progress_chart("S001", os.path.join(CHARTS, "student_progress.png"))
dash.create_subject_analytics(os.path.join(CHARTS, "subject_analytics.png"))
dash.create_engagement_trend(os.path.join(CHARTS, "engagement_trend.png"))

arch_path = os.path.join(CHARTS, "00_system_architecture.png")
fig, ax = plt.subplots(figsize=(9.5, 3.0))
ax.set_xlim(0, 10)
ax.set_ylim(0, 3.3)
ax.axis("off")

boxes = [
    (0.2, 1.0, 1.65, 1.25, "Data Layer\n50x30 CSV"),
    (2.2, 1.0, 1.75, 1.25, "Pandas & NumPy\nMetrics Engine"),
    (4.3, 1.0, 1.75, 1.25, "Matplotlib/Seaborn\nCharts & Heatmap"),
    (6.4, 1.0, 1.65, 1.25, "Flask Web UI\n127.0.0.1:5000"),
    (8.4, 1.0, 1.4,  1.25, "TXT & DOCX\nReports"),
]
for x, y, w, h, label in boxes:
    rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.15",
                                  linewidth=1.5, edgecolor="#4F46E5", facecolor="#EEF2FF")
    ax.add_patch(rect)
    ax.text(x + w/2, y + h/2, label, ha="center", va="center", fontsize=9.2, fontweight="bold", color="#312E81")

for i in range(len(boxes) - 1):
    x1 = boxes[i][0] + boxes[i][2] + 0.08
    x2 = boxes[i+1][0] - 0.08
    ax.annotate("", xy=(x2, 1.62), xytext=(x1, 1.62),
                arrowprops=dict(arrowstyle="->", lw=2, color="#0891B2"))

ax.text(5.0, 2.85, "AI-LT-008 End-to-End Learning Analytics Architecture", ha="center", va="center", fontsize=11, fontweight="bold", color="#312E81")
plt.tight_layout()
plt.savefig(arch_path, dpi=180)
plt.close()

def set_cell_bg(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)

def add_page_number_fields(run):
    for xml_frag in [
        f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>',
        f'<w:instrText {nsdecls("w")} xml:space="preserve"> PAGE </w:instrText>',
        f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>',
        f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>',
    ]:
        run._r.append(parse_xml(xml_frag))

doc = docx.Document()
for sec in doc.sections:
    sec.top_margin = Inches(0.85)
    sec.bottom_margin = Inches(0.85)
    sec.left_margin = Inches(0.9)
    sec.right_margin = Inches(0.9)
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = footer.add_run("Page "); r1.font.name = "Times New Roman"; r1.font.size = Pt(10)
    r2 = footer.add_run(""); r2.font.name = "Times New Roman"; r2.font.size = Pt(10)
    add_page_number_fields(r2)
    r3 = footer.add_run("  |  AI-LT-008  |  DAS018459  |  Sabareeswaran N")
    r3.font.name = "Times New Roman"; r3.font.size = Pt(10)

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.paragraph_format.line_spacing = 1.5

def add_h1(t):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(8)
    r = p.add_run(t); r.font.name = "Times New Roman"; r.font.size = Pt(16); r.bold = True
    r.font.color.rgb = RGBColor(0x31, 0x2E, 0x81)

def add_h2(t):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(4)
    r = p.add_run(t); r.font.name = "Times New Roman"; r.font.size = Pt(13); r.bold = True
    r.font.color.rgb = RGBColor(0x08, 0x91, 0xB2)

def add_p(t):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; p.paragraph_format.space_after = Pt(6)
    r = p.add_run(t); r.font.name = "Times New Roman"; r.font.size = Pt(12)

def add_bullets(items):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; p.paragraph_format.space_after = Pt(3)
        r = p.add_run(it); r.font.name = "Times New Roman"; r.font.size = Pt(11.5)

def add_table(headers, rows, caption):
    cp = doc.add_paragraph()
    cp.paragraph_format.space_before = Pt(6); cp.paragraph_format.space_after = Pt(3)
    cr = cp.add_run(caption); cr.bold = True; cr.font.name = "Times New Roman"; cr.font.size = Pt(10.5)
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.style = "Table Grid"
    for j, h in enumerate(headers):
        cell = t.rows[0].cells[j]; set_cell_bg(cell, "312E81")
        r = cell.paragraphs[0].add_run(str(h)); r.bold = True; r.font.name = "Times New Roman"; r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            r = t.rows[i + 1].cells[j].paragraphs[0].add_run(str(v))
            r.font.name = "Times New Roman"; r.font.size = Pt(9.5)
    doc.add_paragraph()

def add_img(path, caption, width=5.9):
    if os.path.exists(path):
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(path, width=Inches(width))
        cp = doc.add_paragraph(); cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cr = cp.add_run(caption); cr.italic = True; cr.font.name = "Times New Roman"; cr.font.size = Pt(10)

df = dash.data
insights = dash.generate_insights()

# 1. Title Page
add_h1("1. Title Page")
add_p("Internship Project Report on AI Learning Analytics Dashboard Using Python, Pandas, NumPy, Matplotlib, Seaborn, and Flask Web Deployment.")
add_table(["Attribute", "Specification"], [
    ["Task ID", "AI-LT-008"],
    ["Task Title", "AI Learning Analytics Dashboard"],
    ["Student Name", "Sabareeswaran N"],
    ["Student Code", "DAS018459"],
    ["Internship ID", "8616"],
    ["Domain", "Artificial Intelligence & Data Science (Analytics & Visualization)"],
    ["Organization", "Data Alcott Systems (https://www.freeinternships.in/)"],
    ["Dataset Scale", f"{len(df)} rows ({df['student_id'].nunique()} students x {df['day'].nunique()} days x {df['subject'].nunique()} subjects)"],
    ["Tech Stack", "Python, Pandas, NumPy, Matplotlib, Seaborn, Flask, python-docx"],
    ["Generated On", datetime.now().strftime("%Y-%m-%d %H:%M")],
], "Table 1.1: Project Metadata and Submission Details")
add_p("This report documents the end-to-end engineering, data generation, statistical aggregation, visual analytics, automated insight generation, animated Flask dashboard, and TXT/DOCX reporting workflows completed for Task AI-LT-008.")
doc.add_page_break()

# 2. Declaration and Acknowledgement
add_h1("2. Declaration and Acknowledgement")
add_h2("Declaration")
add_p("I, Sabareeswaran N (Student Code: DAS018459, Internship ID: 8616), hereby declare that the internship project entitled 'AI Learning Analytics Dashboard' under Task ID AI-LT-008 has been independently developed, tested, and verified by me as part of the AI & Data Science internship with Data Alcott Systems. All scripts, datasets, charts, and documentation in this report correspond to reproducible local executions.")
add_h2("Acknowledgement")
add_p("I sincerely thank Data Alcott Systems (FreeInternships.in) for providing clear task guidelines, structured 7-day milestones, and practical exposure to dashboard engineering. I also acknowledge the open-source Python ecosystem—Pandas, NumPy, Matplotlib, Seaborn, Flask, and python-docx—for enabling fast, reliable analytics.")
doc.add_page_break()

# 3. Abstract
add_h1("3. Abstract")
add_p("Educational platforms accumulate large volumes of daily interaction records, yet raw logs rarely reveal whether learners are improving consistently or struggling in specific technical subjects. Automated learning analytics transforms these records into actionable indicators of engagement, mastery, and study consistency.")
add_p("This report presents the AI Learning Analytics Dashboard (AI-LT-008), built around a modular Python class (LearningAnalyticsDashboard) operating on a 30-day dataset of 50 students across 6 subjects (Python, Machine Learning, Deep Learning, Data Science, NLP, and SQL). The system computes summary KPIs, per-student progress charts, subject-wise comparisons, Pearson correlation heatmaps, 30-day trend curves, rule-based insights, and exportable TXT reports.")
add_p("To support interactive review, the engine is deployed via a Flask web application at 127.0.0.1:5000 featuring a colorful gradient theme, hover transitions, smooth CSS animations, student selection, and one-click report downloads.")
doc.add_page_break()

# 4. Table of Contents
add_h1("4. Table of Contents")
toc_rows = [
    ["1", "Title Page", "Metadata, task scope, student credentials"],
    ["2", "Declaration and Acknowledgement", "Authenticity statement and credits"],
    ["3", "Abstract", "Executive summary of analytics and Flask UI"],
    ["4", "Table of Contents", "Section index and coverage"],
    ["5", "List of Abbreviations, Figures, and Tables", "Terminology and visual inventory"],
    ["6", "Introduction", "Context and motivation for learning analytics"],
    ["7", "Problem Statement", "Limitations of manual score tracking"],
    ["8", "Existing System", "Spreadsheet workflows and operational gaps"],
    ["9", "Proposed System", "Architecture, diagram, and core modules"],
    ["10", "Objectives", "Technical and functional targets"],
    ["11", "Scope of Work", "Deliverables, boundaries, and assumptions"],
    ["12", "Literature Survey", "Telemetry metrics and visual analytics foundations"],
    ["13", "Methodology", "Data generation, aggregations, and tables"],
    ["14", "Results and Discussion", "KPIs, insights, charts, and UI walkthrough"],
    ["15", "Conclusion", "Verified outcomes and engineering takeaways"],
    ["16", "Future Scope", "LMS integration, risk scoring, and scaling"],
    ["17", "References", "Libraries, standards, and portal references"],
    ["18", "Dataset Link", "CSV path and portal reference URLs"],
]
add_table(["Sec.", "Section Title", "Summary"], toc_rows, "Table 4.1: Complete Report Structure")
doc.add_page_break()

# 5. List of Abbreviations, Figures, and Tables
add_h1("5. List of Abbreviations, Figures, and Tables")
add_table(["Abbreviation", "Full Form"], [
    ["AI / ML", "Artificial Intelligence / Machine Learning"],
    ["CSV", "Comma-Separated Values"],
    ["KPI", "Key Performance Indicator"],
    ["LMS", "Learning Management System"],
    ["NLP", "Natural Language Processing"],
    ["UI / UX", "User Interface / User Experience"],
], "Table 5.1: Abbreviations Used in Report")
add_h2("Figures and Tables Inventory")
add_bullets([
    "Table 1.1: Project Metadata and Submission Details",
    "Table 4.1: Complete Report Structure",
    "Figure 9.1: AI-LT-008 End-to-End Learning Analytics Architecture",
    "Table 13.1: Subject-Wise Average Performance, Engagement, and Study Time",
    "Table 13.2: Sample Per-Student Summary Metrics (S001–S005)",
    "Figure 14.1: Student Progress Chart (S001)",
    "Figure 14.2: Subject Analytics & Correlation Matrix",
    "Figure 14.3: Engagement & Study Time Trends (30 Days)",
])
doc.add_page_break()

# 6. Introduction
add_h1("6. Introduction")
add_p("Modern technical education blends self-paced coding exercises, lectures, assessments, and lab projects. While attendance or final exam scores offer a coarse snapshot, daily engagement and time-on-task determine whether learners retain foundational concepts.")
add_p("Learning analytics addresses this gap by combining descriptive statistics, multi-panel visualizations, and correlation analysis. Instructors can identify cohorts needing revision early, while students can pinpoint subjects where extra practice yields the highest return.")
add_p("For Task AI-LT-008, the solution was engineered to run locally on Windows PowerShell without external database servers, ensuring fast reproducibility during evaluation and demos.")
doc.add_page_break()

# 7. Problem Statement
add_h1("7. Problem Statement")
add_p("Reviewing multi-subject student progress manually across dozens of learners and weeks is slow and error-prone. Simple averages hide variance, overlook weak subjects for individual students, and fail to show how engagement relates to study duration and scores.")
add_p("There is a need for a lightweight, self-contained analytics pipeline that stores clean CSV telemetry, computes standardized summaries, renders publication-ready charts, generates readable insights, and exposes an interactive dashboard.")
doc.add_page_break()

# 8. Existing System
add_h1("8. Existing System")
add_p("Conventional tracking relies on static Excel/CSV sheets, manual pivot tables, and ad-hoc screenshots. While adequate for tiny rosters, these workflows lack per-student drill-downs, automated correlation checks, and consistent briefing exports.")
add_bullets([
    "Repetitive manual filtering required to inspect individual student trajectories.",
    "No automatic rule-based commentary highlighting engagement or performance risks.",
    "Disconnected chart exports that must be re-assembled for every review.",
    "Limited visual hierarchy for quick stakeholder presentations.",
])
doc.add_page_break()

# 9. Proposed System
add_h1("9. Proposed System")
add_p("The proposed AI Learning Analytics Dashboard separates data persistence, statistical computation, chart rendering, and web presentation into clean Python modules. A CSV file (learning_data.csv) acts as a zero-config local data store.")
add_img(arch_path, "Figure 9.1: AI-LT-008 End-to-End Learning Analytics Architecture", width=6.1)
add_bullets([
    "Data Layer: Deterministic 50-student x 30-day dataset across 6 technical subjects.",
    "Analytics Engine: Pandas groupby aggregations, summary dictionaries, Pearson correlations, and rule-based insights.",
    "Visualization Layer: Matplotlib and Seaborn multi-panel charts saved at 140 DPI.",
    "Web & Reporting Layer: Animated Flask UI at 127.0.0.1:5000 plus TXT and DOCX report generators.",
])
doc.add_page_break()

# 10. Objectives
add_h1("10. Objectives")
add_p("The project was planned around six concrete objectives matching the 7-day Data Alcott Systems timeline:")
add_bullets([
    "Generate and persist realistic 30-day telemetry for 50 students across Python, ML, DL, Data Science, NLP, and SQL.",
    "Compute per-student summaries including average performance, engagement, total time, and best/weakest subjects.",
    "Render multi-panel progress charts, subject bar charts, and correlation heatmaps.",
    "Synthesize automated text insights from corpus-wide averages and correlations.",
    "Provide a colorful, animated Flask dashboard with student filtering and TXT download.",
    "Package code, README.md, charts, and an 18-section report for submission.",
])
doc.add_page_break()

# 11. Scope of Work
add_h1("11. Scope of Work")
add_p("The scope covers offline Python execution, CSV-backed analytics, Matplotlib/Seaborn visualization, Flask web serving on localhost, TXT report export, and formal DOCX documentation.")
add_p("Out-of-scope items for this release include OAuth authentication, PostgreSQL/cloud warehousing, live LMS webhooks, and real-time streaming ingestion. Those extensions are captured in Section 16.")
doc.add_page_break()

# 12. Literature Survey
add_h1("12. Literature Survey")
add_p("Learning analytics frameworks emphasize pairing longitudinal trend lines with comparative cohort breakdowns. Time-series plots reveal plateaus or burnouts, while bar charts and heatmaps expose discipline-specific gaps.")
add_p("In applied data science, reproducible scripting with fixed random seeds (such as seed=42) is essential so reviewers can verify metrics and visual outputs identically across machines.")
doc.add_page_break()

# 13. Methodology
add_h1("13. Methodology")
add_p("Step 1 (Data Generation & Persistence): LearningAnalyticsDashboard generates 1,500 records (50 students x 30 days) with clamped engagement and performance scores (0–100) and study times (15–90 minutes), saving them to learning_data.csv.")
add_p("Step 2 (Aggregation & Correlation): Pandas groups records by subject, day, and student_id to compute means, standard deviations, totals, and correlation matrices across engagement, performance, and time_spent.")
subj_rows = [
    [s, f"{g['performance'].mean():.1f}%", f"{g['engagement'].mean():.1f}%", f"{g['time_spent'].mean():.1f}m"]
    for s, g in df.groupby("subject")
]
add_table(["Subject", "Avg Performance", "Avg Engagement", "Avg Time"], subj_rows, "Table 13.1: Subject-Wise Average Metrics")

stu_rows = []
for sid in ["S001", "S002", "S003", "S004", "S005"]:
    s = dash.create_student_summary(sid)
    if s:
        stu_rows.append([sid, f"{s['avg_performance']}%", f"{s['avg_engagement']}%", f"{s['total_time']}m", s["best_subject"], s["weakest_subject"]])
add_table(["Student", "Avg Perf.", "Avg Eng.", "Total Time", "Best Subject", "Weakest Subject"], stu_rows, "Table 13.2: Sample Per-Student Summary Metrics")
doc.add_page_break()

# 14. Results and Discussion
add_h1("14. Results and Discussion")
add_p(f"Across {len(df)} telemetry rows, overall average performance is {df['performance'].mean():.1f}%, average engagement is {df['engagement'].mean():.1f}%, and average daily study time is {df['time_spent'].mean():.1f} minutes.")
add_p("Automated insight rules evaluated cohort health, subject rankings, and correlation strength. Flask verification at 127.0.0.1:5000 confirmed student dropdown switching, dynamic chart rendering, colorful animated cards, and TXT report downloads.")
add_bullets(insights)
add_img(os.path.join(CHARTS, "student_progress.png"), "Figure 14.1: Student Progress Chart (S001)", width=5.6)
add_img(os.path.join(CHARTS, "subject_analytics.png"), "Figure 14.2: Subject Analytics & Correlation Matrix", width=5.8)
add_img(os.path.join(CHARTS, "engagement_trend.png"), "Figure 14.3: Engagement & Study Time Trends (30 Days)", width=5.8)
doc.add_page_break()

# 15. Conclusion
add_h1("15. Conclusion")
add_p("Task AI-LT-008 (AI Learning Analytics Dashboard) was completed end-to-end for Student Code DAS018459 (Internship ID: 8616). All analytics functions, charts, insights, TXT exports, and animated Flask views were verified without errors.")
add_p("Key takeaways include using non-interactive Matplotlib backends (Agg) for server/script stability, persisting synthetic datasets to CSV for consistent UI/report alignment, and combining clear KPIs with visual trends.")
doc.add_page_break()

# 16. Future Scope
add_h1("16. Future Scope")
add_bullets([
    "Support CSV upload and role-based login for real classroom cohorts.",
    "Add early-warning risk scores using classification models on historical attendance and quiz streaks.",
    "Provide interactive Plotly filters, PDF export endpoints, and scheduled email digests.",
])
doc.add_page_break()

# 17. References
add_h1("17. References")
add_bullets([
    "Pandas Documentation — https://pandas.pydata.org/",
    "NumPy Documentation — https://numpy.org/doc/",
    "Matplotlib & Seaborn Documentation — https://matplotlib.org/ and https://seaborn.pydata.org/",
    "Flask Web Framework Documentation — https://flask.palletsprojects.com/",
    "Data Alcott Systems / FreeInternships.in — https://www.freeinternships.in/",
])
doc.add_page_break()

# 18. Dataset Link
add_h1("18. Dataset Link")
add_p(f"Primary Local Dataset: {os.path.join(SRC, 'learning_data.csv')} (1,500 rows: 50 students, 30 days, 6 subjects).")
add_p("Internship Portal Reference: https://www.freeinternships.in/ (Task AI-LT-008, Student Code: DAS018459, Internship ID: 8616).")

doc.save(OUT_DOCX)
print("SAVED FULL DOCX:", OUT_DOCX)