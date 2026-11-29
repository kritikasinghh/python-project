# Hostel Complaint Tracker
# Course: Computational Thinking and Programming
# Bennett University - First Year Project
#
# A simple menu-based program to record, track and analyse hostel complaints.
# Data is stored in a CSV file (complaints.csv) so it can also be opened in Excel.

import csv
import os
from datetime import datetime, date

FILE_NAME = "complaints.csv"
FIELDS = ["id", "report_date", "block", "floor", "room",
          "category", "description", "status", "resolution_date"]

CATEGORIES = ["Plumbing", "Electrical", "Cleaning", "Wi-Fi", "Other"]
STATUSES = ["Pending", "In Progress", "Resolved"]
OVERDUE_DAYS = 3   # complaint is overdue if still open after this many days


# ---------------------------------------------------------------
# File handling
# ---------------------------------------------------------------

def load_complaints():
    """Reads all complaints from the CSV file and returns a list of dictionaries."""
    complaints = []
    if not os.path.exists(FILE_NAME):
        return complaints          # first run, no file yet
    with open(FILE_NAME, "r", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            complaints.append(row)
    return complaints


def save_complaints(complaints):
    """Writes the whole list of complaints back to the CSV file."""
    with open(FILE_NAME, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for c in complaints:
            writer.writerow(c)


# ---------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------

def generate_id(complaints):
    """Makes the next ID like C001, C002 ..."""
    highest = 0
    for c in complaints:
        number = int(c["id"][1:])
        if number > highest:
            highest = number
    return "C" + str(highest + 1).zfill(3)


def read_date(message, allow_blank=False):
    """Keeps asking until the user enters a valid date (YYYY-MM-DD)."""
    while True:
        text = input(message).strip()
        if text == "" and allow_blank:
            return ""
        try:
            datetime.strptime(text, "%Y-%m-%d")
            return text
        except ValueError:
            print("  Invalid date! Please use the format YYYY-MM-DD (example 2026-11-05).")


def read_choice(message, options):
    """Shows numbered options and returns the one the user picks."""
    print(message)
    for i in range(len(options)):
        print("  " + str(i + 1) + ". " + options[i])
    while True:
        choice = input("  Enter number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(options):
            return options[int(choice) - 1]
        print("  Invalid choice, try again.")


def read_text(message):
    """Keeps asking until the user types something (not empty)."""
    while True:
        text = input(message).strip()
        if text != "":
            return text
        print("  This field cannot be empty.")


def days_between(start, end):
    """Number of days between two date strings."""
    d1 = datetime.strptime(start, "%Y-%m-%d").date()
    d2 = datetime.strptime(end, "%Y-%m-%d").date()
    return (d2 - d1).days


def print_complaint(c):
    """Prints one complaint in a readable way."""
    print("-" * 55)
    print("ID          :", c["id"])
    print("Date        :", c["report_date"])
    print("Location    : Block", c["block"], "| Floor", c["floor"], "| Room", c["room"])
    print("Category    :", c["category"])
    print("Description :", c["description"])
    print("Status      :", c["status"])
    if c["status"] == "Resolved":
        days = days_between(c["report_date"], c["resolution_date"])
        print("Resolved on :", c["resolution_date"], "(took", days, "days)")


# ---------------------------------------------------------------
# Main features
# ---------------------------------------------------------------

def add_complaint(complaints):
    print("\n--- ADD NEW COMPLAINT ---")
    new = {}
    new["id"] = generate_id(complaints)
    new["report_date"] = read_date("Report date (YYYY-MM-DD, press Enter for today): ", True)
    if new["report_date"] == "":
        new["report_date"] = str(date.today())
    new["block"] = read_choice("Select block:", ["A", "B", "C", "D"])
    new["floor"] = read_choice("Select floor:", ["0", "1", "2", "3", "4"])
    new["room"] = read_text("Room number: ")
    new["category"] = read_choice("Select category:", CATEGORIES)
    new["description"] = read_text("Short description of the issue: ")
    new["status"] = "Pending"
    new["resolution_date"] = ""

    complaints.append(new)
    save_complaints(complaints)
    print("\nComplaint saved successfully! Your complaint ID is", new["id"])


def view_all(complaints):
    print("\n--- ALL COMPLAINTS ---")
    if len(complaints) == 0:
        print("No complaints registered yet.")
        return
    print("ID    Date        Blk Flr Room  Category    Status")
    print("-" * 55)
    for c in complaints:
        print(c["id"].ljust(6) + c["report_date"].ljust(12) + c["block"].ljust(4)
              + c["floor"].ljust(4) + c["room"].ljust(6) + c["category"].ljust(12)
              + c["status"])
    print("\nTotal:", len(complaints), "complaints")


def search_complaints(complaints):
    print("\n--- SEARCH ---")
    choice = read_choice("Search by:", ["Complaint ID", "Room number", "Category", "Status"])
    found = []

    if choice == "Complaint ID":
        key = input("Enter ID (example C005): ").strip().upper()
        for c in complaints:
            if c["id"] == key:
                found.append(c)
    elif choice == "Room number":
        key = input("Enter room number: ").strip()
        for c in complaints:
            if c["room"] == key:
                found.append(c)
    elif choice == "Category":
        key = read_choice("Select category:", CATEGORIES)
        for c in complaints:
            if c["category"] == key:
                found.append(c)
    else:
        key = read_choice("Select status:", STATUSES)
        for c in complaints:
            if c["status"] == key:
                found.append(c)

    if len(found) == 0:
        print("No matching complaints found.")
    else:
        print("\nFound", len(found), "complaint(s):")
        for c in found:
            print_complaint(c)


def update_status(complaints):
    print("\n--- UPDATE COMPLAINT STATUS ---")
    key = input("Enter complaint ID to update: ").strip().upper()
    for c in complaints:
        if c["id"] == key:
            print("Current status:", c["status"])
            new_status = read_choice("Select new status:", STATUSES)
            c["status"] = new_status
            if new_status == "Resolved":
                # resolution date cannot be before the report date
                while True:
                    res = read_date("Resolution date (YYYY-MM-DD, Enter for today): ", True)
                    if res == "":
                        res = str(date.today())
                    if days_between(c["report_date"], res) >= 0:
                        break
                    print("  Resolution date cannot be before the report date!")
                c["resolution_date"] = res
                print("Marked as resolved. Time taken:",
                      days_between(c["report_date"], res), "days")
            else:
                c["resolution_date"] = ""
            save_complaints(complaints)
            print("Status updated.")
            return
    print("Complaint ID not found.")


# ---------------------------------------------------------------
# Analysis / reports
# ---------------------------------------------------------------

def count_by(complaints, field):
    """Counts complaints for each value of a field. Returns a dictionary."""
    counts = {}
    for c in complaints:
        value = c[field]
        if value in counts:
            counts[value] += 1
        else:
            counts[value] = 1
    return counts


def sort_counts(counts):
    """Returns (name, count) pairs sorted from highest to lowest."""
    items = list(counts.items())
    items.sort(key=lambda x: x[1], reverse=True)
    return items


def report_summary(complaints):
    print("\n--- COMPLAINT SUMMARY ---")
    print("Total complaints registered:", len(complaints))
    status_counts = count_by(complaints, "status")
    for s in STATUSES:
        print(" ", s.ljust(12), ":", status_counts.get(s, 0))


def report_resolution_time(complaints):
    print("\n--- RESOLUTION TIME ---")
    times = []
    for c in complaints:
        if c["status"] == "Resolved":
            times.append(days_between(c["report_date"], c["resolution_date"]))
    if len(times) == 0:
        print("No resolved complaints yet.")
        return
    print("Resolved complaints :", len(times))
    print("Average time        :", round(sum(times) / len(times), 1), "days")
    print("Fastest             :", min(times), "days")
    print("Slowest             :", max(times), "days")

    # average time for each category
    print("\nAverage days by category:")
    for cat in CATEGORIES:
        cat_times = []
        for c in complaints:
            if c["status"] == "Resolved" and c["category"] == cat:
                cat_times.append(days_between(c["report_date"], c["resolution_date"]))
        if len(cat_times) > 0:
            print(" ", cat.ljust(12), round(sum(cat_times) / len(cat_times), 1), "days")


def report_categories(complaints):
    print("\n--- CATEGORY RANKING (most complaints first) ---")
    ranking = sort_counts(count_by(complaints, "category"))
    rank = 1
    for name, count in ranking:
        print(str(rank) + ".", name.ljust(12), str(count).rjust(3), "#" * count)
        rank += 1
    if len(ranking) > 0:
        print("\nBiggest problem area:", ranking[0][0])


def report_location(complaints):
    print("\n--- BLOCK-WISE COMPLAINTS ---")
    for name, count in sort_counts(count_by(complaints, "block")):
        print(" Block", name, ":", str(count).rjust(3), "#" * count)

    print("\n--- FLOOR-WISE COMPLAINTS ---")
    for name, count in sort_counts(count_by(complaints, "floor")):
        print(" Floor", name, ":", str(count).rjust(3), "#" * count)

    # block + floor together
    combined = {}
    for c in complaints:
        key = "Block " + c["block"] + ", Floor " + c["floor"]
        if key in combined:
            combined[key] += 1
        else:
            combined[key] = 1
    ranking = sort_counts(combined)
    if len(ranking) > 0:
        print("\nMost problematic area:", ranking[0][0], "with", ranking[0][1], "complaints")


def report_monthly(complaints):
    print("\n--- MONTHLY TREND ---")
    months = {}
    for c in complaints:
        month = c["report_date"][:7]      # takes "2026-10" from "2026-10-05"
        if month in months:
            months[month] += 1
        else:
            months[month] = 1

    if len(months) == 0:
        print("No data.")
        return

    previous = None
    for month in sorted(months):
        count = months[month]
        if previous is None:
            arrow = ""
        elif count > previous:
            arrow = "  (rising)"
        elif count < previous:
            arrow = "  (falling)"
        else:
            arrow = "  (same)"
        print(month, ":", str(count).rjust(3), "#" * count + arrow)
        previous = count


def report_overdue(complaints):
    print("\n--- OVERDUE COMPLAINTS (open for more than", OVERDUE_DAYS, "days) ---")
    today = str(date.today())
    overdue_count = 0
    for c in complaints:
        if c["status"] != "Resolved":
            age = days_between(c["report_date"], today)
            if age > OVERDUE_DAYS:
                print(c["id"], "| Block", c["block"], "Room", c["room"], "|",
                      c["category"], "|", c["status"], "|", age, "days old")
                overdue_count += 1
    if overdue_count == 0:
        print("No overdue complaints. Great!")
    else:
        print("\nTotal overdue:", overdue_count)


def report_repeat_rooms(complaints):
    print("\n--- REPEAT COMPLAINTS FROM THE SAME ROOM ---")
    rooms = {}
    for c in complaints:
        key = "Block " + c["block"] + ", Room " + c["room"]
        if key in rooms:
            rooms[key].append(c["category"])
        else:
            rooms[key] = [c["category"]]

    found = False
    ranking = sorted(rooms.items(), key=lambda x: len(x[1]), reverse=True)
    for room, issues in ranking:
        if len(issues) > 1:
            print(room.ljust(20), len(issues), "complaints ->", ", ".join(issues))
            found = True
    if not found:
        print("No room has more than one complaint.")


def reports_menu(complaints):
    while True:
        print("\n===== ANALYSIS REPORTS =====")
        print("1. Summary (total and status)")
        print("2. Resolution time")
        print("3. Category ranking")
        print("4. Floor / block analysis")
        print("5. Monthly trend")
        print("6. Overdue complaints")
        print("7. Repeat complaints (same room)")
        print("0. Back to main menu")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            report_summary(complaints)
        elif choice == "2":
            report_resolution_time(complaints)
        elif choice == "3":
            report_categories(complaints)
        elif choice == "4":
            report_location(complaints)
        elif choice == "5":
            report_monthly(complaints)
        elif choice == "6":
            report_overdue(complaints)
        elif choice == "7":
            report_repeat_rooms(complaints)
        elif choice == "0":
            break
        else:
            print("Invalid choice, please try again.")


# ---------------------------------------------------------------
# Main program
# ---------------------------------------------------------------

def main():
    complaints = load_complaints()
    print("=" * 45)
    print("      HOSTEL COMPLAINT TRACKER")
    print("=" * 45)

    while True:
        print("\n========== MAIN MENU ==========")
        print("1. Add a new complaint")
        print("2. View all complaints")
        print("3. Search complaints")
        print("4. Update complaint status")
        print("5. Analysis reports")
        print("0. Exit")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_complaint(complaints)
        elif choice == "2":
            view_all(complaints)
        elif choice == "3":
            search_complaints(complaints)
        elif choice == "4":
            update_status(complaints)
        elif choice == "5":
            reports_menu(complaints)
        elif choice == "0":
            print("Thank you for using Hostel Complaint Tracker. Bye!")
            break
        else:
            print("Invalid choice, please try again.")


main()



