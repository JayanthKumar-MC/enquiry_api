# Student Enquiry API (Flask + SQLite + Docker)

The case study we built together in class on Saturday 21 November 2026.

A small program that works like the enquiry desk of an institute. It can write down a new enquiry, show all
enquiries, change the status of one enquiry, and count enquiries per course. Other programs talk to it over HTTP.

Read it with **Student_Enquiry_API_Notes.pdf**, which explains every line in plain language.

## What is in this folder

| File | What it is |
|---|---|
| `app/main.py` | The API: Flask routes plus the SQLite database code |
| `app/client.py` | A tiny program that calls the API using `requests` |
| `app/requirements.txt` | The two libraries the project needs |
| `app/Dockerfile` | The recipe Docker uses to pack the API into an image |

## Run it on your laptop (without Docker)

Open a terminal in the `app` folder.

```text
pip install -r requirements.txt
python main.py
```

Leave that terminal open. Open http://localhost:5000/students in your browser. You will see `[]`, an empty
list, because nobody has enquired yet.

In a **second** terminal, also in the `app` folder:

```text
python client.py
```

## Run it with Docker

Start Docker Desktop first. Stop the `python main.py` from the step above (Ctrl + C), because both want port 5000.
Then, in the `app` folder:

```text
docker build -t my_app .
docker run -d --name student_app -p 5000:5000 my_app
```

Open http://localhost:5000/students again. To stop and remove the container:

```text
docker stop student_app
docker rm student_app
```

## The four endpoints

| Method | URL | What it does | Body you send |
|---|---|---|---|
| GET | `/students` | Lists every student | nothing |
| POST | `/students` | Adds a student | `{"name": "Aisha", "email": "aisha@example.com", "course": "Data Science"}` |
| PATCH | `/students/1` | Changes the status of student 1 | `{"status": "enrolled"}` |
| GET | `/stats` | Counts students per course | nothing |

The status can be `new`, `contacted` or `enrolled`.

## Small changes from the file typed in class

Everything is exactly as typed in class, except two small fixes so that every part runs:

1. The last two routes (`PATCH /students/<id>` and `GET /stats`) called a function named `query`, but the
   function we wrote is named `run_sql_query`. Calling a name that does not exist gives `NameError`, and the API
   answers with error 500. The three calls now use `run_sql_query`.
2. The database path was `/data/students.db`. The folder `/data` exists only inside the Docker image (the
   Dockerfile makes it), so the program could not start on a laptop without Docker. It now uses `/data` when that
   folder exists and makes `students.db` in the current folder otherwise.

This is a learning example. It has no login and uses Flask's built-in development server, so do not use it as it
is for real student data.
