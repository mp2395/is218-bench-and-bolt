"""Bench & Bolt staff intake. Run with Python 3.10 or later."""
import argparse
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

BIKE_TYPES = {"city", "road", "other"}
TRANSITIONS = {
    "Pending review": ("Accepted", "Declined"),
    "Accepted": ("Completed",),
    "Declined": (),
    "Completed": (),
}
NEXT_STEP = {
    "Pending review": "Coordinator reviews the inquiry.",
    "Accepted": "Hand this summary to the repair team.",
    "Declined": "Close the inquiry.",
    "Completed": "Close the completed repair.",
}
DEFAULT_PATH = Path(__file__).resolve().parent / "data" / "inquiries.json"


def inquiry_fields(rider, bike, problem, day):
    rider, bike, problem, day = (value.strip() for value in (rider, bike, problem, day))
    bike = bike.lower()
    if not 1 <= len(rider) <= 60:
        raise ValueError("Enter a synthetic rider label of 1–60 characters.")
    if bike not in BIKE_TYPES:
        raise ValueError("Bike type must be city, road, or other.")
    if not 1 <= len(problem) <= 240:
        raise ValueError("Problem must contain 1–240 characters.")
    if len(day) > 40:
        raise ValueError("Preferred day must be at most 40 characters.")
    return {"rider_label": rider, "bike_type": bike, "problem": problem, "preferred_day": day}


def load(path):
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"next_id": 1, "inquiries": []}

    ids = set()
    orders = set()
    for row in state["inquiries"]:
        values = inquiry_fields(*(row[key] for key in
            ("rider_label", "bike_type", "problem", "preferred_day")))
        if any(row[key] != value for key, value in values.items()):
            raise ValueError("Invalid saved inquiry fields.")
        ident, order = row["id"], row["creation_order"]
        if (type(ident) is not int or ident < 1 or ident in ids
                or type(order) is not int or order < 1 or order in orders
                or row["status"] not in TRANSITIONS):
            raise ValueError("Invalid saved inquiry.")
        ids.add(ident)
        orders.add(order)
    if (not isinstance(state["inquiries"], list) or type(state["next_id"]) is not int
            or state["next_id"] <= max(ids | orders, default=0)):
        raise ValueError("Invalid queue state.")
    return state


def save(path, state):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(state, handle, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def find(state, raw_id):
    try:
        ident = int(raw_id)
    except ValueError:
        raise ValueError("Enter a numeric inquiry ID.") from None
    for row in state["inquiries"]:
        if row["id"] == ident:
            return row
    raise ValueError("No inquiry found with that ID.")


def show(row):
    if row["status"] == "Accepted":
        print("Repair team handoff")
    day = row["preferred_day"] or "None"
    print(f'#{row["id"]} | {row["rider_label"]} | {row["bike_type"]} | {row["status"]}')
    print(f'Problem: {row["problem"]}')
    print(f'Preferred day (preference only): {day}')
    print(f'Next step: {NEXT_STEP[row["status"]]}')


def run(path):
    try:
        state = load(path)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        print("Saved inquiries could not be read. No data was changed. Restore a valid file before continuing.")
        return 1

    while True:
        print("\nBench & Bolt\n1. Add inquiry\n2. View queue\n3. View details by ID\n4. Update status\n5. Exit")
        try:
            choice = input("Choose an option: ").strip()
            if choice == "5":
                return 0
            if choice == "1":
                fields = inquiry_fields(input("Synthetic rider label: "), input("Bike type: "),
                                        input("Problem: "), input("Preferred day (optional): "))
                ident = state["next_id"]
                row = {**fields, "id": ident, "creation_order": ident, "status": "Pending review"}
                updated = {"next_id": ident + 1, "inquiries": [*state["inquiries"], row]}
                save(path, updated)
                state = updated
                print(f"Inquiry #{ident} saved with status Pending review.")
            elif choice == "2":
                if not state["inquiries"]:
                    print("No inquiries yet.")
                for row in sorted(state["inquiries"], key=lambda entry: entry["creation_order"]):
                    show(row)
            elif choice == "3":
                show(find(state, input("Inquiry ID: ")))
            elif choice == "4":
                row = find(state, input("Inquiry ID: "))
                allowed = TRANSITIONS[row["status"]]
                print("Allowed statuses: " + (", ".join(allowed) or "none"))
                status = input("New status: ").strip().title()
                if status == "Pending Review":
                    status = "Pending review"
                if status not in allowed:
                    raise ValueError(f'Cannot change {row["status"]} to {status}.')
                changed = {**row, "status": status}
                updated = {**state, "inquiries": [
                    changed if item["id"] == row["id"] else item for item in state["inquiries"]
                ]}
                save(path, updated)
                state = updated
                show(changed)
            else:
                print("Choose a number from 1 to 5.")
        except ValueError as error:
            print(error)
        except OSError:
            print("The inquiry could not be saved. Existing records were preserved. Check file access and try again.")
        except (EOFError, KeyboardInterrupt):
            print("\nLeaving Bench & Bolt.")
            return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_PATH)
    raise SystemExit(run(parser.parse_args().data))
