
import csv
import json
import logging
from pathlib import Path
from datetime import datetime


# Project directories
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"
LOG_DIR = BASE_DIR / "logs"

REPORT_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)


# Configure logging
logging.basicConfig(
    filename=LOG_DIR / "app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)


# Load student records from JSON
def load_students():
    file_path = DATA_DIR / "students.json"

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict) or not isinstance(data.get("students"), list):
            raise ValueError("Invalid student JSON structure")

        valid_students = []

        for student in data["students"]:
            try:
                if not isinstance(student, dict):
                    raise ValueError("Student record must be an object")

                student_id = int(student["id"])
                name = str(student["name"]).strip()
                course = str(student["course"]).strip()
                marks = float(student["marks"])
                attendance = float(student["attendance"])
                status = str(student["status"]).strip().lower()

                if not name or not course:
                    raise ValueError("Name and course cannot be empty")

                if not 0 <= marks <= 100:
                    raise ValueError("Marks must be between 0 and 100")

                if not 0 <= attendance <= 100:
                    raise ValueError("Attendance must be between 0 and 100")

                if status not in ["active", "inactive"]:
                    raise ValueError("Invalid student status")

                valid_students.append({
                    "id": student_id,
                    "name": name,
                    "course": course,
                    "marks": marks,
                    "attendance": attendance,
                    "status": status
                })

            except (KeyError, TypeError, ValueError) as error:
                logging.error("Invalid student record %s: %s", student, error)

        logging.info("Loaded %d student records", len(valid_students))
        return valid_students

    except FileNotFoundError:
        logging.exception("Student JSON file not found")

    except json.JSONDecodeError:
        logging.exception("Invalid JSON format")

    except (OSError, ValueError):
        logging.exception("Unable to process student data")

    return []


# Load book records from CSV
def load_books():
    file_path = DATA_DIR / "books.csv"

    try:
        with open(
            file_path,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            reader = csv.DictReader(file)

            required_columns = {
                "book_id",
                "title",
                "author",
                "category",
                "available_copies",
                "price"
            }

            if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
                raise ValueError("CSV file is missing required columns")

            valid_books = []

            for row in reader:
                try:
                    book_id = int(row["book_id"])
                    title = row["title"].strip()
                    author = row["author"].strip()
                    category = row["category"].strip()
                    copies = int(row["available_copies"])
                    price = float(row["price"])

                    if not title or not author or not category:
                        raise ValueError("Book details cannot be empty")

                    if copies < 0 or price < 0:
                        raise ValueError("Copies and price cannot be negative")

                    valid_books.append({
                        "book_id": book_id,
                        "title": title,
                        "author": author,
                        "category": category,
                        "available_copies": copies,
                        "price": price
                    })

                except (KeyError, TypeError, ValueError) as error:
                    logging.error("Invalid book record %s: %s", row, error)

        logging.info("Loaded %d book records", len(valid_books))
        return valid_books

    except FileNotFoundError:
        logging.exception("Books CSV file not found")

    except (OSError, ValueError):
        logging.exception("Unable to process book data")

    return []


# Filter eligible students
def filter_students(students):
    return [
        student for student in students
        if student["status"] == "active"
        and student["marks"] >= 60
        and student["attendance"] >= 60
    ]


# Filter available books
def filter_available_books(books):
    return [
        book for book in books
        if book["available_copies"] > 0
    ]


# Transform student records
def transform_students(students):
    transformed_students = []

    for student in students:
        record = student.copy()

        if record["marks"] >= 85:
            record["grade"] = "A"
        elif record["marks"] >= 70:
            record["grade"] = "B"
        else:
            record["grade"] = "C"

        transformed_students.append(record)

    return transformed_students


# Generate audit reports
def generate_audit_report(students, books):
    try:
        eligible_students = filter_students(students)
        available_books = filter_available_books(books)

        transformed_students = transform_students(
            eligible_students
        )

        report = {
            "generated_at": datetime.now().astimezone().isoformat(),

            "summary": {
                "total_students": len(students),
                "eligible_students": len(eligible_students),
                "total_books": len(books),
                "available_books": len(available_books),
                "unavailable_books": (
                    len(books) - len(available_books)
                )
            },

            "students": transformed_students,
            "books": available_books
        }

        json_path = REPORT_DIR / "audit_report.json"
        text_path = REPORT_DIR / "audit_summary.txt"

        # Save JSON report
        with open(json_path, "w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        # Save text report
        summary = report["summary"]

        with open(text_path, "w", encoding="utf-8") as file:
            file.write("PYTHON DATA PROCESSING AUDIT REPORT\n")
            file.write("=" * 40 + "\n\n")

            file.write(f"Generated: {report['generated_at']}\n\n")

            file.write(f"Total students: {summary['total_students']}\n")
            file.write(f"Eligible students: {summary['eligible_students']}\n")
            file.write(f"Total books: {summary['total_books']}\n")
            file.write(f"Available books: {summary['available_books']}\n")
            file.write(f"Unavailable books: {summary['unavailable_books']}\n")

        logging.info("Audit reports generated successfully")

        return report

    except (OSError, TypeError, ValueError):
        logging.exception("Audit report generation failed")
        return None


# Run complete data processing
def run_processing():
    print("\nStarting data processing...\n")

    students = load_students()
    books = load_books()

    report = generate_audit_report(students, books)

    if report is None:
        print("Report generation failed. Check logs/app.log")
        return

    summary = report["summary"]

    print("DATA PROCESSING COMPLETED")
    print("-" * 35)

    print("Total students:", summary["total_students"])
    print("Eligible students:", summary["eligible_students"])
    print("Total books:", summary["total_books"])
    print("Available books:", summary["available_books"])
    print("Unavailable books:", summary["unavailable_books"])

    print("\nReports saved in the reports folder.")

    logging.info("Data processing completed successfully")


if __name__ == "__main__":
    run_processing()
