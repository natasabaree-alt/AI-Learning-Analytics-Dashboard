import os
from flask import Flask, Response, render_template, request, send_from_directory
from dashboard_core import LearningAnalyticsDashboard, CHARTS

app = Flask(__name__)
dash = LearningAnalyticsDashboard()

# Ensure charts exist on startup
dash.create_subject_analytics(os.path.join(CHARTS, "subject_analytics.png"))
dash.create_engagement_trend(os.path.join(CHARTS, "engagement_trend.png"))
dash.create_progress_chart("S001", os.path.join(CHARTS, "student_progress.png"))

@app.route("/charts/<path:filename>")
def serve_chart(filename):
    return send_from_directory(CHARTS, filename)

@app.route("/", methods=["GET", "POST"])
def index():
    students = sorted(dash.data["student_id"].unique().tolist())
    selected_student = request.form.get("student_id") or request.args.get("student_id") or "S001"
    if selected_student not in students:
        selected_student = "S001"

    student_chart_file = f"student_progress_{selected_student}.png"
    dash.create_progress_chart(selected_student, os.path.join(CHARTS, student_chart_file))

    summary = dash.create_student_summary(selected_student)
    insights = dash.generate_insights()

    overall = {
        "students": int(dash.data["student_id"].nunique()),
        "days": int(dash.data["day"].nunique()),
        "subjects": int(dash.data["subject"].nunique()),
        "avg_perf": round(float(dash.data["performance"].mean()), 1),
        "avg_eng": round(float(dash.data["engagement"].mean()), 1),
        "avg_time": round(float(dash.data["time_spent"].mean()), 1),
    }

    subject_table = (
        dash.data.groupby("subject")[["performance", "engagement", "time_spent"]]
        .mean()
        .round(1)
        .reset_index()
        .to_dict(orient="records")
    )

    return render_template(
        "index.html",
        students=students,
        selected_student=selected_student,
        student_chart_file=student_chart_file,
        summary=summary,
        insights=insights,
        overall=overall,
        subject_table=subject_table,
    )

@app.route("/download-report")
def download_report():
    txt = dash.generate_report()
    return Response(
        txt,
        mimetype="text/plain",
        headers={"Content-Disposition": "attachment; filename=learning_analytics_report.txt"},
    )

if __name__ == "__main__":
    app.run(debug=True, port=5000)