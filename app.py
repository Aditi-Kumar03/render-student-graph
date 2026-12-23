import base64
import io

import matplotlib
matplotlib.use("Agg")
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
import numpy as np
import pandas as pd
from flask import Flask, render_template_string, request

app = Flask(__name__)

DEFAULT_STUDENTS = [
    {"name": "Aditi", "mark": 78},
    {"name": "Arjun", "mark": 64},
    {"name": "Raj", "mark": 91},
    {"name": "Akshita", "mark": 85},
    {"name": "Rohan", "mark": 56},
]

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Student Marks Graph - Render Deployment</title>
  <style>
    * { box-sizing: border-box; }
    body {
      font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
      margin: 0;
      padding: 24px;
      background: #f4f6fb;
      color: #1e293b;
    }
    .container {
      max-width: 960px;
      margin: 0 auto;
    }
    header {
      margin-bottom: 24px;
    }
    h1 {
      margin: 0 0 6px;
      font-size: 1.8rem;
      color: #0f172a;
    }
    .subtitle {
      margin: 0;
      color: #64748b;
      font-size: 0.95rem;
    }
    .card {
      background: #ffffff;
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 20px;
      box-shadow: 0 2px 10px rgba(15, 23, 42, 0.06);
    }
    .card h2 {
      margin: 0 0 14px;
      font-size: 1.15rem;
      color: #0f172a;
    }
    .form-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
      gap: 12px;
      margin-bottom: 16px;
    }
    .student-box {
      border: 1px solid #e2e8f0;
      border-radius: 8px;
      padding: 10px;
      background: #f8fafc;
    }
    .student-box label {
      display: block;
      font-size: 0.78rem;
      font-weight: 600;
      color: #475569;
      margin-bottom: 4px;
    }
    .student-box input {
      width: 100%;
      padding: 7px 9px;
      border: 1px solid #cbd5e1;
      border-radius: 6px;
      font-size: 0.92rem;
      margin-bottom: 8px;
    }
    .student-box input:last-child {
      margin-bottom: 0;
    }
    button {
      background: #2563eb;
      color: #ffffff;
      border: none;
      padding: 10px 20px;
      border-radius: 8px;
      font-size: 0.95rem;
      font-weight: 600;
      cursor: pointer;
    }
    button:hover { background: #1d4ed8; }
    .alert {
      background: #fef2f2;
      color: #991b1b;
      border: 1px solid #fecaca;
      padding: 12px 14px;
      border-radius: 8px;
      margin-bottom: 16px;
      font-size: 0.95rem;
    }
    .stats-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
      gap: 12px;
    }
    .stat {
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 8px;
      padding: 12px;
      text-align: center;
    }
    .stat .label {
      font-size: 0.8rem;
      color: #64748b;
      margin-bottom: 4px;
    }
    .stat .value {
      font-size: 1.4rem;
      font-weight: 700;
      color: #1d4ed8;
    }
    .chart-img {
      width: 100%;
      height: auto;
      display: block;
      border-radius: 8px;
    }
    table {
      width: 100%;
      border-collapse: collapse;
    }
    th, td {
      text-align: left;
      padding: 10px 12px;
      border-bottom: 1px solid #e2e8f0;
    }
    th {
      background: #f8fafc;
      color: #334155;
      font-size: 0.88rem;
      text-transform: uppercase;
      letter-spacing: 0.03em;
    }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <h1>Student Marks Graph</h1>
      <p class="subtitle">Python Flask + NumPy + Pandas + Matplotlib deployed on Render</p>
    </header>

    <div class="card">
      <h2>Enter 5 Students &amp; Marks (All marks must be &gt; 40 to generate chart)</h2>
      <form method="POST" action="/">
        <div class="form-grid">
          {% for i in range(5) %}
          <div class="student-box">
            <label for="name{{ i }}">Student {{ i + 1 }} Name</label>
            <input id="name{{ i }}" name="name{{ i }}" type="text" value="{{ students[i].name }}" required>
            <label for="mark{{ i }}">Marks (0-100)</label>
            <input id="mark{{ i }}" name="mark{{ i }}" type="number" step="1" min="0" max="100" value="{{ students[i].mark }}" required>
          </div>
          {% endfor %}
        </div>
        <button type="submit">Generate Graph</button>
      </form>
    </div>

    {% if error %}
    <div class="alert">{{ error }}</div>
    {% endif %}

    {% if stats %}
    <div class="card">
      <h2>NumPy Marks Analysis</h2>
      <div class="stats-grid">
        <div class="stat">
          <div class="label">Total Marks</div>
          <div class="value">{{ stats.total }}</div>
        </div>
        <div class="stat">
          <div class="label">Average Mark</div>
          <div class="value">{{ stats.average }}</div>
        </div>
        <div class="stat">
          <div class="label">Highest Mark</div>
          <div class="value">{{ stats.highest }}</div>
        </div>
        <div class="stat">
          <div class="label">Lowest Mark</div>
          <div class="value">{{ stats.lowest }}</div>
        </div>
      </div>
    </div>
    {% endif %}

    {% if chart_url %}
    <div class="card">
      <h2>Student Marks Visualization (Bar Chart &amp; Line Graph)</h2>
      <img class="chart-img" src="data:image/png;base64,{{ chart_url }}" alt="Student marks bar chart and line graph">
    </div>
    {% endif %}

    {% if records %}
    <div class="card">
      <h2>Student DataFrame (Pandas)</h2>
      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>Student Name</th>
            <th>Marks</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {% for row in records %}
          <tr>
            <td>{{ loop.index }}</td>
            <td>{{ row.Name }}</td>
            <td>{{ row.Marks }}</td>
            <td>{{ row.Status }}</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
    {% endif %}
  </div>
</body>
</html>
"""


def build_chart_base64(names, marks):
    """Create side-by-side bar chart and line graph as a base64 PNG."""
    fig = Figure(figsize=(10, 4.2), dpi=120)
    canvas = FigureCanvasAgg(fig)

    ax1 = fig.add_subplot(1, 2, 1)
    bars = ax1.bar(names, marks, color="#2563eb", width=0.55)
    ax1.set_title("Student Marks (Bar Chart)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Student Name")
    ax1.set_ylabel("Marks")
    ax1.set_ylim(0, 110)
    ax1.grid(axis="y", linestyle="--", alpha=0.5)
    for bar in bars:
        height = bar.get_height()
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            height + 2,
            f"{int(height)}",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    ax2 = fig.add_subplot(1, 2, 2)
    ax2.plot(names, marks, marker="o", color="#059669", linewidth=2, markersize=7)
    ax2.set_title("Student Marks (Line Graph)", fontsize=11, fontweight="bold")
    ax2.set_xlabel("Student Name")
    ax2.set_ylabel("Marks")
    ax2.set_ylim(0, 110)
    ax2.grid(True, linestyle="--", alpha=0.5)
    for i, mark in enumerate(marks):
        ax2.text(i, mark + 3, f"{int(mark)}", ha="center", va="bottom", fontsize=9)

    fig.tight_layout(pad=2.0)

    buffer = io.BytesIO()
    canvas.print_png(buffer)
    buffer.seek(0)
    return base64.b64encode(buffer.read()).decode("utf-8")


@app.route("/", methods=["GET", "POST"])
def index():
    students = [dict(s) for s in DEFAULT_STUDENTS]
    error = None

    if request.method == "POST":
        parsed = []
        try:
            for i in range(5):
                name = request.form.get(f"name{i}", "").strip() or f"Student {i + 1}"
                mark_raw = request.form.get(f"mark{i}", "").strip()
                mark = int(mark_raw)
                if mark < 0 or mark > 100:
                    raise ValueError("Marks must be between 0 and 100.")
                parsed.append({"name": name, "mark": mark})
            students = parsed
        except ValueError as exc:
            error = f"Invalid input: {exc}"

    df = pd.DataFrame(
        {
            "Name": [s["name"] for s in students],
            "Marks": [s["mark"] for s in students],
        }
    )
    df["Status"] = df["Marks"].apply(lambda m: "Pass" if m > 40 else "Fail (<= 40)")

    marks_array = np.array(df["Marks"].tolist(), dtype=float)
    stats = {
        "total": int(np.sum(marks_array)),
        "average": f"{np.mean(marks_array):.2f}",
        "highest": int(np.max(marks_array)),
        "lowest": int(np.min(marks_array)),
    }

    chart_url = None
    if error is None:
        if all(m > 40 for m in marks_array):
            chart_url = build_chart_base64(df["Name"].tolist(), marks_array)
        else:
            error = (
                "Chart not generated: according to the task condition, "
                "all student marks must be greater than 40."
            )

    return render_template_string(
        HTML_TEMPLATE,
        students=students,
        stats=stats,
        chart_url=chart_url,
        records=df.to_dict(orient="records"),
        error=error,
    )


if __name__ == "__main__":
    app.run(debug=True)
