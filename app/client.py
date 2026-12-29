import requests
import json

BASE_URL = "http://localhost:5000"

SIX = [
    {"name": "Aisha Khan", "email": "aisha@example.com", "course": "Data Science"},
    {"name": "Rohan Mehta", "email": "rohan@example.com", "course": "Python"},
    {"name": "Meera Iyer", "email": "meera@example.com", "course": "Data Science"},
    {"name": "Kabir Singh", "email": "kabir@example.com", "course": "Data Analytics"},
    {"name": "Sana Verma", "email": "sana@example.com", "course": "Python"},
    {"name": "Dev Nair", "email": "dev@example.com", "course": "Data Science"}
]


# Reusable function to send HTTP requests
def send(method, path, data=None):

    response = requests.request(
        method,
        BASE_URL + path,
        json=data,
        timeout=5
    )

    print(f"{method} {path} -> {response.status_code}")

    try:
        body = response.json()
    except ValueError:
        print(response.text.strip() or response.reason)
        return None
    
    if response.status_code>=400:
        if isinstance(body, dict):
            print(body.get("error") or body.get("message") or response.text)
        else:
            print(body)
        return None
    return body


def main():

    # Step 1: Add six students
    for student in SIX:
        send("POST", "/students", student)

    # Step 2: Update student statuses
    send("PATCH", "/students/1", {"status": "enrolled"})
    send("PATCH", "/students/2", {"status": "contacted"})

    # Step 3: Fetch and print all students
    students = send("GET", "/students") or []

    for s in sorted(students, key=lambda row: row["id"]):
        print(f"{s['id']} | {s['name']} | {s['course']} | {s['status']}")

    # Step 4: Fetch and print statistics
    stats = send("GET", "/stats")

    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (requests.ConnectionError, requests.Timeout):
        print("API is not reachable. Is the server running?")
        raise SystemExit(1)