import json
from pydantic import ValidationError

from classifier import classify_complaint
from database import get_all_complaints, init_database, save_complaint
from models import MaintenanceComplaintRecord

def process_complaint(complaint_text: str) -> dict:
    """Run the full maintenance complaint pipeline and return the validated dict."""

    classification = classify_complaint(complaint_text)

    record = MaintenanceComplaintRecord(
        complaint=complaint_text,
        category=classification.category,
        priority=classification.priority,
    )

    result = record.model_dump()

    record_id = save_complaint(record)

    print("\nStructured Output (JSON):")
    print(json.dumps(result, indent=4))
    print(f"\nSaved to SQLite successfully (Record ID: {record_id}).")

    return result

def main() -> None:
    """CLI entry point for the Intelligent Maintenance Agent."""
    init_database()

    print("=== OpsFlo Intelligent Maintenance Agent ===")
    complaint = input("Enter maintenance complaint: ")

    try:
        process_complaint(complaint)
        total_records = len(get_all_complaints())
        print(f"Total complaints stored in database: {total_records}")
    except ValidationError as exc:
        print(f"\nValidation Error: Output did not match schema.\n{exc}")
    except ValueError as exc:
        print(f"\nInput/Config Error: {exc}")
    except Exception as exc:
        print(f"\nUnexpected Error: {exc}")

if __name__ == "__main__":
    main()