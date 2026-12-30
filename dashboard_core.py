import json
import os
import random
import warnings
from datetime import datetime, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

warnings.filterwarnings("ignore")
plt.style.use("seaborn-v0_8-darkgrid")
sns.set_palette("husl")

BASE = r"C:\Users\acer\OneDrive\Desktop\AI_LT_008"
SRC = os.path.join(BASE, "Source_Code")
CHARTS = os.path.join(BASE, "Charts_for_Report")
os.makedirs(CHARTS, exist_ok=True)


class LearningAnalyticsDashboard:
    def __init__(self, csv_path=None):
        self.csv_path = csv_path or os.path.join(SRC, "learning_data.csv")
        if os.path.exists(self.csv_path):
            self.data = pd.read_csv(self.csv_path)
        else:
            self.data = self.generate_sample_data()
            self.data.to_csv(self.csv_path, index=False)
        self.insights = []

    def generate_sample_data(self):
        np.random.seed(42)
        random.seed(42)
        n_students = 50
        n_days = 30
        subjects = ["Python", "Machine Learning", "Deep Learning", "Data Science", "NLP", "SQL"]
        rows = []

        for i in range(n_students):
            student_id = f"S{i + 1:03d}"
            base_engagement = np.random.uniform(40, 95)
            base_performance = np.random.uniform(30, 90)
            for day in range(n_days):
                subject = random.choice(subjects)
                engagement = base_engagement + np.random.normal(0, 5)
                performance = base_performance + np.random.normal(0, 3)
                time_spent = int(np.random.randint(15, 90))
                rows.append({
                    "student_id": student_id,
                    "day": day + 1,
                    "date": (datetime.now() - timedelta(days=n_days - day - 1)).strftime("%Y-%m-%d"),
                    "subject": subject,
                    "engagement": round(float(min(100, max(0, engagement))), 2),
                    "performance": round(float(min(100, max(0, performance))), 2),
                    "time_spent": time_spent,
                })
        return pd.DataFrame(rows)

    def create_progress_chart(self, student_id="S001", save_path=None):
        student_data = self.data[self.data["student_id"] == student_id]
        if len(student_data) == 0:
            return None
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7.5))
        daily_avg = student_data.groupby("day")[["engagement", "performance"]].mean()
        ax1.plot(daily_avg.index, daily_avg["engagement"], color="#2563EB", marker="o", markersize=3, label="Engagement", linewidth=2)
        ax1.plot(daily_avg.index, daily_avg["performance"], color="#10B981", marker="s", markersize=3, label="Performance", linewidth=2)
        ax1.set_title(f"Daily Progress for Student {student_id}", fontsize=13, fontweight="bold")
        ax1.set_xlabel("Day")
        ax1.set_ylabel("Score (%)")
        ax1.legend()
        ax1.grid(True, alpha=0.3)

        subject_perf = student_data.groupby("subject")["performance"].mean().sort_values()
        colors = plt.cm.viridis(np.linspace(0.25, 0.85, len(subject_perf)))
        bars = ax2.barh(subject_perf.index, subject_perf.values, color=colors)
        ax2.set_title(f"Average Performance by Subject ({student_id})", fontsize=12, fontweight="bold")
        ax2.set_xlabel("Score (%)")
        for bar, val in zip(bars, subject_perf.values):
            ax2.text(val + 0.8, bar.get_y() + bar.get_height() / 2, f"{val:.1f}%", va="center", fontsize=9)

        plt.tight_layout()
        if save_path:
            fig.savefig(save_path, dpi=140, bbox_inches="tight")
            plt.close(fig)
        return fig

    def create_subject_analytics(self, save_path=None):
        subject_stats = self.data.groupby("subject").agg({
            "performance": ["mean", "std"],
            "engagement": ["mean", "std"],
            "time_spent": ["mean", "std"],
        })
        fig, axes = plt.subplots(2, 2, figsize=(12, 8.5))

        perf = subject_stats["performance"]["mean"].sort_values()
        axes[0, 0].bar(perf.index, perf.values, color="#8B5CF6")
        axes[0, 0].set_title("Average Performance by Subject", fontsize=11, fontweight="bold")
        axes[0, 0].set_ylabel("Score (%)")
        axes[0, 0].tick_params(axis="x", rotation=30)

        eng = subject_stats["engagement"]["mean"].sort_values()
        axes[0, 1].bar(eng.index, eng.values, color="#10B981")
        axes[0, 1].set_title("Average Engagement by Subject", fontsize=11, fontweight="bold")
        axes[0, 1].set_ylabel("Engagement (%)")
        axes[0, 1].tick_params(axis="x", rotation=30)

        t_spent = subject_stats["time_spent"]["mean"].sort_values()
        axes[1, 0].bar(t_spent.index, t_spent.values, color="#F59E0B")
        axes[1, 0].set_title("Average Time Spent by Subject", fontsize=11, fontweight="bold")
        axes[1, 0].set_ylabel("Time (minutes)")
        axes[1, 0].tick_params(axis="x", rotation=30)

        corr = self.data[["engagement", "performance", "time_spent"]].corr()
        sns.heatmap(corr, annot=True, cmap="coolwarm", center=0, ax=axes[1, 1], fmt=".2f")
        axes[1, 1].set_title("Correlation Matrix", fontsize=11, fontweight="bold")

        plt.tight_layout()
        if save_path:
            fig.savefig(save_path, dpi=140, bbox_inches="tight")
            plt.close(fig)
        return fig

    def create_engagement_trend(self, save_path=None):
        daily_eng = self.data.groupby("day")["engagement"].mean()
        daily_perf = self.data.groupby("day")["performance"].mean()
        daily_time = self.data.groupby("day")["time_spent"].mean()

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
        ax1.plot(daily_eng.index, daily_eng.values, color="#2563EB", label="Engagement", linewidth=2)
        ax1.plot(daily_perf.index, daily_perf.values, color="#10B981", label="Performance", linewidth=2)
        ax1.fill_between(daily_eng.index, daily_eng.values, alpha=0.15, color="#2563EB")
        ax1.set_title("Learning Trends Over Time", fontsize=12, fontweight="bold")
        ax1.set_xlabel("Day")
        ax1.set_ylabel("Score (%)")
        ax1.legend()
        ax1.grid(True, alpha=0.3)

        ax2.plot(daily_time.index, daily_time.values, color="#EF4444", linewidth=2)
        ax2.fill_between(daily_time.index, daily_time.values, alpha=0.15, color="#EF4444")
        ax2.set_title("Daily Study Time Trend", fontsize=12, fontweight="bold")
        ax2.set_xlabel("Day")
        ax2.set_ylabel("Time (minutes)")
        ax2.grid(True, alpha=0.3)

        plt.tight_layout()
        if save_path:
            fig.savefig(save_path, dpi=140, bbox_inches="tight")
            plt.close(fig)
        return fig

    def create_student_summary(self, student_id):
        sdata = self.data[self.data["student_id"] == student_id]
        if len(sdata) == 0:
            return None
        subj_mean = sdata.groupby("subject")["performance"].mean()
        return {
            "student_id": student_id,
            "avg_performance": round(float(sdata["performance"].mean()), 1),
            "avg_engagement": round(float(sdata["engagement"].mean()), 1),
            "total_time": int(sdata["time_spent"].sum()),
            "best_subject": str(subj_mean.idxmax()),
            "weakest_subject": str(subj_mean.idxmin()),
            "subjects_completed": int(sdata["subject"].nunique()),
            "days_active": int(sdata["day"].nunique()),
        }

    def generate_insights(self):
        insights = []
        avg_perf = float(self.data["performance"].mean())
        avg_eng = float(self.data["engagement"].mean())

        if avg_perf > 75:
            insights.append("Overall performance is excellent! Students are performing well above average.")
        elif avg_perf > 60:
            insights.append("Overall performance is solid, with room to lift scores in weaker subjects.")
        else:
            insights.append("Overall performance needs attention. Consider targeted revision sessions.")

        if avg_eng > 70:
            insights.append("Student engagement is high! Learning materials are effectively capturing interest.")
        elif avg_eng > 50:
            insights.append("Engagement levels are moderate. Consider adding interactive elements to boost participation.")
        else:
            insights.append("Engagement levels are low. Review course content and teaching methods.")

        subject_perf = self.data.groupby("subject")["performance"].mean()
        best_subj = subject_perf.idxmax()
        worst_subj = subject_perf.idxmin()
        insights.append(f"Best performing subject: {best_subj} ({subject_perf[best_subj]:.1f}%)")
        insights.append(f"Subject needing improvement: {worst_subj} ({subject_perf[worst_subj]:.1f}%)")

        corr = float(self.data[["engagement", "performance"]].corr().iloc[0, 1])
        if corr > 0.5:
            insights.append(f"Strong positive correlation ({corr:.2f}) between engagement and performance.")
        elif corr > 0.3:
            insights.append(f"Moderate positive correlation ({corr:.2f}) between engagement and performance.")
        else:
            insights.append(f"Weak correlation ({corr:.2f}) between engagement and performance. Other factors may be involved.")

        self.insights = insights
        return insights

    def generate_report(self):
        insights = self.generate_insights()
        lines = [
            "AI Learning Analytics Report",
            "=" * 50,
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "",
            "Overview:",
            f"- Total Students: {self.data['student_id'].nunique()}",
            f"- Total Days: {self.data['day'].nunique()}",
            f"- Total Subjects: {self.data['subject'].nunique()}",
            f"- Avg Performance: {self.data['performance'].mean():.1f}%",
            f"- Avg Engagement: {self.data['engagement'].mean():.1f}%",
            f"- Avg Daily Study Time: {self.data['time_spent'].mean():.1f} mins",
            "",
            "Key Insights:",
        ]
        for ins in insights:
            lines.append(f"* {ins}")

        lines.append("")
        lines.append("Sample Student Summaries:")
        for sid in ["S001", "S002", "S003", "S004"]:
            s = self.create_student_summary(sid)
            if s:
                lines.append(
                    f"- {sid}: Avg Perf {s['avg_performance']}% | Best: {s['best_subject']} | Weakest: {s['weakest_subject']}"
                )
        return "\n".join(lines)


if __name__ == "__main__":
    dash = LearningAnalyticsDashboard()
    dash.create_progress_chart("S001", os.path.join(CHARTS, "student_progress.png"))
    dash.create_subject_analytics(os.path.join(CHARTS, "subject_analytics.png"))
    dash.create_engagement_trend(os.path.join(CHARTS, "engagement_trend.png"))
    report_txt = dash.generate_report()
    with open(os.path.join(BASE, "learning_analytics_report.txt"), "w", encoding="utf-8") as f:
        f.write(report_txt)
    print(report_txt)
    print("\nSAVED CHARTS IN:", CHARTS)