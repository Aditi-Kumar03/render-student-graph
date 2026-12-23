# Student Marks Graph (Render Deployment)

This project implements the **Render deployment task**: generating a student marks graph (bar chart + line graph) using **Flask**, **NumPy**, **Pandas**, **Matplotlib**, and **Gunicorn**.

## Review Points Covered
- **#22 Data Visualization** (`matplotlib` bar chart & line graph, condition: all marks > 40)
- **#20 NumPy Library** (total, average, highest, lowest marks)
- **#21 Pandas Library** (student `DataFrame`)

## Files
- `app.py` — Flask web application
- `requirements.txt` — Python dependencies

## Deploy to Render via GitHub
1. Go to GitHub and create a new repository (e.g. `render-student-graph`).
2. Upload `app.py` and `requirements.txt` directly to the repository root and click **Commit changes**.
3. Open [Render](https://render.com) and sign in.
4. Click **New +** → **Web Service** → connect/select your GitHub repository.
5. Configure the service:
   - **Runtime**: `Python`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: `Free`
6. Click **Deploy Web Service**.
7. Once deployed, Render gives you a live URL like `https://your-app-name.onrender.com`.
