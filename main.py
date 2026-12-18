
from data_processor import run_processing


def main():
    print("=" * 45)
    print("PYTHON DATA PROCESSING & AUDIT SYSTEM")
    print("=" * 45)

    try:
        run_processing()
    except Exception:
        print("Unexpected error occurred. Check logs/app.log")


if __name__ == "__main__":
    main()
