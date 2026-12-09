import json
import os

DATA_FILE = "flights_log.json"
STATUS_OPTIONS = ["Scheduled", "On Time", "Delayed", "Landed"]


def load_flights():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_flights(flights):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(flights, f, indent=2)


def calc_fuel_per_km(fuel_liters, distance_km):
    if distance_km <= 0:
        return 0.0
    return round(fuel_liters / distance_km, 2)


def calc_safe_range_km(fuel_liters, burn_per_km):
    if burn_per_km <= 0:
        return 0.0
    usable_fuel = fuel_liters * 0.85
    return round(usable_fuel / burn_per_km, 1)


def add_flight(flights):
    flight_no = input("Flight code (e.g. AMD-DEL-101): ").strip().upper()
    if not flight_no:
        print("Flight code cannot be empty.")
        return

    origin = input("Origin airport code (3 letters): ").strip().upper()
    dest = input("Destination airport code (3 letters): ").strip().upper()
    if len(origin) != 3 or len(dest) != 3:
        print("Enter 3-letter airport codes.")
        return

    try:
        distance_km = float(input("Route distance (km): ").strip())
        passengers = int(input("Passenger count: ").strip())
        fuel_liters = float(input("Planned fuel (liters): ").strip())
        if distance_km <= 0 or passengers < 0 or fuel_liters <= 0:
            print("Enter positive values for distance and fuel.")
            return
    except ValueError:
        print("Invalid number entered.")
        return

    print("Status options:", ", ".join(STATUS_OPTIONS))
    status = input("Status: ").strip().title()
    if status not in STATUS_OPTIONS:
        status = "Scheduled"

    burn_rate = calc_fuel_per_km(fuel_liters, distance_km)
    safe_range = calc_safe_range_km(fuel_liters, burn_rate)

    flights.append({
        "flight_no": flight_no,
        "origin": origin,
        "dest": dest,
        "distance_km": round(distance_km, 1),
        "passengers": passengers,
        "fuel_liters": round(fuel_liters, 1),
        "burn_per_km": burn_rate,
        "safe_range_km": safe_range,
        "status": status
    })
    save_flights(flights)
    print(f"Saved {flight_no} ({origin} -> {dest}). Safe reserve range: {safe_range} km.")


def view_flights(flights):
    if not flights:
        print("No flight records found.")
        return

    total_pax = 0
    total_fuel = 0.0
    print("\n--- Flight Log ---")
    for i, f in enumerate(flights, start=1):
        print(
            f"{i}. {f['flight_no']} | {f['origin']} -> {f['dest']} | "
            f"{f['distance_km']} km | Fuel: {f['fuel_liters']} L | "
            f"Safe Range: {f['safe_range_km']} km | Pax: {f['passengers']} | {f['status']}"
        )
        total_pax += f["passengers"]
        total_fuel += f["fuel_liters"]

    print(f"\nTotal Flights: {len(flights)} | Total Passengers: {total_pax} | Total Fuel: {round(total_fuel, 1)} L")


def search_by_airport(flights):
    if not flights:
        print("No flight records found.")
        return
    code = input("Enter 3-letter airport code: ").strip().upper()
    found = [f for f in flights if f["origin"] == code or f["dest"] == code]
    if not found:
        print(f"No flights involving {code}.")
        return
    print(f"\n--- Flights for {code} ---")
    for f in found:
        print(f"  {f['flight_no']}: {f['origin']} -> {f['dest']} ({f['status']})")


def update_status(flights):
    view_flights(flights)
    if not flights:
        return
    try:
        idx = int(input("\nFlight number to update status: ").strip()) - 1
        if 0 <= idx < len(flights):
            print("Options:", ", ".join(STATUS_OPTIONS))
            new_status = input("New status: ").strip().title()
            if new_status in STATUS_OPTIONS:
                flights[idx]["status"] = new_status
                save_flights(flights)
                print("Status updated.")
            else:
                print("Invalid status.")
        else:
            print("Invalid flight number.")
    except ValueError:
        print("Enter a valid number.")


def export_flight_report(flights):
    if not flights:
        print("Nothing to export.")
        return
    with open("flight_summary.txt", "w", encoding="utf-8") as out:
        out.write("AVIATION FLIGHT & FUEL REPORT\n")
        out.write("=" * 42 + "\n")
        for f in flights:
            out.write(
                f"{f['flight_no']} | {f['origin']}->{f['dest']} | "
                f"{f['distance_km']} km | {f['fuel_liters']} L | "
                f"Range {f['safe_range_km']} km | {f['status']}\n"
            )
        out.write("=" * 42 + "\n")
    print("Exported to flight_summary.txt")


def main():
    flights = load_flights()
    while True:
        print("\n=== Aviation Flight & Fuel Planner ===")
        print("1. Add Flight")
        print("2. View All Flights & Totals")
        print("3. Search by Airport Code")
        print("4. Update Flight Status")
        print("5. Export Text Report")
        print("6. Exit")

        choice = input("Choose (1-6): ").strip()
        if choice == "1":
            add_flight(flights)
        elif choice == "2":
            view_flights(flights)
        elif choice == "3":
            search_by_airport(flights)
        elif choice == "4":
            update_status(flights)
        elif choice == "5":
            export_flight_report(flights)
        elif choice == "6":
            print("Clear skies!")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
