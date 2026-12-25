
from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)

DATABASE = "jobs.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            location TEXT NOT NULL,
            salary TEXT NOT NULL,
            description TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER,
            applicant_name TEXT NOT NULL,
            email TEXT NOT NULL,
            resume_link TEXT
        )
    """)

    count = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]

    if count == 0:
        sample_jobs = [
            ("Python Developer", "Tech Solutions", "Hyderabad",
             "₹4-6 LPA", "Develop Python applications and APIs."),
            ("Web Developer", "Creative Labs", "Bangalore",
             "₹3-5 LPA", "Build responsive websites using HTML, CSS and JavaScript."),
            ("Data Analyst", "DataWorks", "Remote",
             "₹5-7 LPA", "Analyze data and prepare useful reports."),
            ("Software Engineer", "CodeHub", "Chennai",
             "₹4-8 LPA", "Develop and maintain software applications.")
        ]

        conn.executemany("""
            INSERT INTO jobs (title, company, location, salary, description)
            VALUES (?, ?, ?, ?, ?)
        """, sample_jobs)

    conn.commit()
    conn.close()


@app.route("/")
def home():
    keyword = request.args.get("search", "")
    conn = get_db()

    jobs = conn.execute("""
        SELECT * FROM jobs
        WHERE title LIKE ? OR company LIKE ? OR location LIKE ?
        ORDER BY id DESC
    """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%")).fetchall()

    conn.close()
    return render_template("index.html", jobs=jobs, keyword=keyword)


@app.route("/job/<int:job_id>")
def job_details(job_id):
    conn = get_db()
    job = conn.execute(
        "SELECT * FROM jobs WHERE id = ?", (job_id,)
    ).fetchone()
    conn.close()

    if job is None:
        return "Job not found", 404

    return render_template("job_details.html", job=job)


@app.route("/apply/<int:job_id>", methods=["GET", "POST"])
def apply(job_id):
    conn = get_db()
    job = conn.execute(
        "SELECT * FROM jobs WHERE id = ?", (job_id,)
    ).fetchone()

    if job is None:
        conn.close()
        return "Job not found", 404

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        resume = request.form.get("resume", "").strip()

        if not name or not email:
            conn.close()
            return render_template(
                "apply.html", job=job, error="Name and email are required."
            )

        conn.execute("""
            INSERT INTO applications
            (job_id, applicant_name, email, resume_link)
            VALUES (?, ?, ?, ?)
        """, (job_id, name, email, resume))

        conn.commit()
        conn.close()

        return render_template("success.html", name=name, job=job)

    conn.close()
    return render_template("apply.html", job=job)


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully!")
    app.run(debug=True)
