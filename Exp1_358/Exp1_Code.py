
import csv
import json
import os
import requests

API_URL = "https://jsonplaceholder.typicode.com/users"


def create_sample_csv(filename):
    rows = [
        ["id", "name", "maths", "python", "dbms"],
        [1, "Aarav", 85, 92, 78],
        [2, "Diya", 67, 74, 70],
        [3, "Kabir", 45, 55, 50],
        [4, "Meera", 95, 98, 91],
        [5, "Rohan", 30, 40, 35],
    ]
    with open(filename, "w", newline="") as f:
        csv.writer(f).writerows(rows)


def read_students(filename):
    with open(filename, newline="") as f:
        return list(csv.DictReader(f))


def get_grade(percentage):
    if percentage >= 90:
        return "A+"
    elif percentage >= 80:
        return "A"
    elif percentage >= 70:
        return "B"
    elif percentage >= 60:
        return "C"
    elif percentage >= 40:
        return "D"
    return "F"


def process_students(students):
    subjects = ["maths", "python", "dbms"]
    results = []
    for s in students:
        marks = {sub: int(s[sub]) for sub in subjects}
        total = sum(marks.values())
        percentage = round(total / len(subjects), 2)
        results.append({
            "id": int(s["id"]),
            "name": s["name"],
            "marks": marks,
            "total": total,
            "percentage": percentage,
            "grade": get_grade(percentage),
        })
    return results


def fetch_extra_data(url):
    """Return {id: details}. Uses sample.json if the API can't be reached."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        users = response.json()
    except (requests.RequestException, ValueError) as e:
        print("API error, using sample.json:", e)
        with open("sample.json") as f:
            users = json.load(f)
    return {
        u["id"]: {"email": u["email"], "city": u["address"]["city"]}
        for u in users
    }


def main():
    if not os.path.exists("students.csv"):
        create_sample_csv("students.csv")

    results = process_students(read_students("students.csv"))
    extra = fetch_extra_data(API_URL)

    for student in results:
        student.update(extra.get(student["id"], {}))
        print(f'{student["name"]:8} Total: {student["total"]}  '
              f'%: {student["percentage"]}  Grade: {student["grade"]}')

    with open("result.json", "w") as f:
        json.dump(results, f, indent=4)
    print("Saved to result.json")


if __name__ == "__main__":
    main()
