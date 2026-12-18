
import data_processor as dp


def test_load_students():
    students = dp.load_students()
    assert len(students) == 5


def test_load_books():
    books = dp.load_books()
    assert len(books) == 6


def test_filter_students():
    students = [
        {
            "name": "Rahul",
            "status": "active",
            "marks": 85,
            "attendance": 90
        },
        {
            "name": "Amit",
            "status": "inactive",
            "marks": 90,
            "attendance": 95
        },
        {
            "name": "Karan",
            "status": "active",
            "marks": 45,
            "attendance": 80
        }
    ]

    result = dp.filter_students(students)

    assert len(result) == 1
    assert result[0]["name"] == "Rahul"


def test_filter_available_books():
    books = [
        {"title": "Python", "available_copies": 5},
        {"title": "Java", "available_copies": 0},
        {"title": "HTML", "available_copies": 3}
    ]

    result = dp.filter_available_books(books)

    assert len(result) == 2
    assert all(book["available_copies"] > 0 for book in result)


def test_transform_students():
    students = [
        {"name": "Rahul", "marks": 90},
        {"name": "Priya", "marks": 75},
        {"name": "Amit", "marks": 50}
    ]

    result = dp.transform_students(students)

    assert result[0]["grade"] == "A"
    assert result[1]["grade"] == "B"
    assert result[2]["grade"] == "C"


def test_generate_audit_report(tmp_path, monkeypatch):
    monkeypatch.setattr(dp, "REPORT_DIR", tmp_path)

    students = [
        {
            "name": "Rahul",
            "status": "active",
            "marks": 90,
            "attendance": 90
        }
    ]

    books = [
        {
            "book_id": 201,
            "title": "Python",
            "author": "John",
            "category": "Programming",
            "available_copies": 5,
            "price": 450
        }
    ]

    report = dp.generate_audit_report(students, books)

    assert report is not None
    assert report["summary"]["total_students"] == 1
    assert report["summary"]["total_books"] == 1
    assert (tmp_path / "audit_report.json").exists()
    assert (tmp_path / "audit_summary.txt").exists()
