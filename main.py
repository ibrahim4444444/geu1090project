"""
Water Tank Simulator
--------------------
Simulates the water level of a rectangular storage tank hour by hour,
given the water that flows in and out during each hour.

Units used everywhere:
    lengths -> metres (m)          volumes -> cubic metres (m3)
    flow rates -> m3 per hour (m3/h)      time -> hours (h)
"""

# ---------- Settings: limits used to check the user's input ----------
MIN_DIMENSION = 0.5      # m, smallest tank side we accept
MAX_DIMENSION = 100.0    # m, largest tank side we accept
MAX_FLOW = 10000.0       # m3/h, largest flow rate we accept
MAX_HOURS = 168          # one week of simulation

LOW_FRACTION = 0.2       # level <= 20 % of tank height -> "LOW"
HIGH_FRACTION = 0.8      # level >= 80 % of tank height -> "HIGH"
TOLERANCE = 1e-9         # avoids tiny floating-point errors when comparing


# ---------- Input functions (they keep asking until the value is valid) ----------
def read_float(prompt):
    """Ask for a number. Repeats if the user types text instead of a number."""
    while True:
        text = input(prompt)
        try:
            return float(text)
        except ValueError:
            print("  Invalid: please enter a number.")


def read_in_range(prompt, low, high, whole=False):
    """Ask for a number between low and high (inclusive).
    Rejects negatives, zero (when low > 0) and out-of-range values.
    If whole=True, only whole numbers are accepted (e.g. number of hours)."""
    while True:
        value = read_float(prompt)
        # 'not (low <= value <= high)' also rejects nan and inf
        if not (low <= value <= high):
            print(f"  Invalid: enter a value between {low} and {high}.")
        elif whole and value != int(value):
            print("  Invalid: enter a whole number.")
        else:
            return value


def read_tank_data():
    """Read the tank size and the starting level. Returns (length, width, height, start_level)."""
    print("--- Tank data ---")
    length = read_in_range("Tank length (m): ", MIN_DIMENSION, MAX_DIMENSION)
    width = read_in_range("Tank width (m): ", MIN_DIMENSION, MAX_DIMENSION)
    height = read_in_range("Tank height (m): ", MIN_DIMENSION, MAX_DIMENSION)
    # the starting level cannot be below 0 or above the tank height
    start_level = read_in_range(f"Starting water level (0 to {height} m): ", 0, height)
    return length, width, height, start_level


def read_flows(hours):
    """Read the inflow and outflow (m3/h) for every hour. Returns two lists."""
    inflows = []
    outflows = []
    print("--- Flow rates ---")
    for hour in range(1, hours + 1):
        inflows.append(read_in_range(f"Hour {hour} - inflow (m3/h): ", 0, MAX_FLOW))
        outflows.append(read_in_range(f"Hour {hour} - outflow (m3/h): ", 0, MAX_FLOW))
    return inflows, outflows


# ---------- Engineering calculations ----------
def tank_area(length, width):
    """Base area of the tank in m2: A = L x W."""
    return length * width


def tank_capacity(area, height):
    """Maximum volume the tank can hold in m3: V_max = A x H."""
    return area * height


def next_volume(volume, capacity, inflow, outflow):
    """Water volume after one hour.
    V_new = V + (inflow - outflow) x 1 h
    If V_new is above the capacity the extra water overflows (is lost);
    if V_new is below zero the demand could not be met (shortage).
    Returns (new_volume, overflow, shortage), all in m3."""
    new_volume = volume + (inflow - outflow) * 1.0   # time step = 1 hour
    overflow = 0.0
    shortage = 0.0
    if new_volume > capacity:
        overflow = new_volume - capacity
        new_volume = capacity
    elif new_volume < 0:
        shortage = -new_volume
        new_volume = 0.0
    return new_volume, overflow, shortage


def tank_status(volume, capacity, level, height):
    """Classify the tank state as FULL, EMPTY, HIGH, LOW or NORMAL."""
    if volume >= capacity - TOLERANCE:
        return "FULL"
    elif volume <= TOLERANCE:
        return "EMPTY"
    elif level >= HIGH_FRACTION * height:
        return "HIGH"
    elif level <= LOW_FRACTION * height:
        return "LOW"
    else:
        return "NORMAL"


def simulate(length, width, height, start_level, inflows, outflows):
    """Run the simulation. Returns a list of rows, one per hour:
    (hour, volume m3, level m, status, overflow m3, shortage m3)."""
    area = tank_area(length, width)
    capacity = tank_capacity(area, height)
    volume = start_level * area              # V = level x A
    rows = []
    for hour in range(1, len(inflows) + 1):
        volume, overflow, shortage = next_volume(
            volume, capacity, inflows[hour - 1], outflows[hour - 1])
        level = volume / area                # h = V / A
        status = tank_status(volume, capacity, level, height)
        rows.append((hour, volume, level, status, overflow, shortage))
    return rows


def summarize(rows):
    """Highest, lowest and average level (m), total overflow and shortage (m3)."""
    levels = [row[2] for row in rows]
    highest = max(levels)
    lowest = min(levels)
    average = sum(levels) / len(levels)
    total_overflow = sum(row[4] for row in rows)
    total_shortage = sum(row[5] for row in rows)
    return highest, lowest, average, total_overflow, total_shortage


# ---------- Output functions ----------
def print_table(rows):
    """Print the hour-by-hour results as a table."""
    print(f"{'Hour':>4} {'Volume(m3)':>11} {'Level(m)':>9} {'Status':>8}")
    for hour, volume, level, status, overflow, shortage in rows:
        print(f"{hour:>4} {volume:>11.2f} {level:>9.2f} {status:>8}")


def print_summary(rows):
    """Print the summary and the list of alerts."""
    highest, lowest, average, total_overflow, total_shortage = summarize(rows)
    print("\n--- Summary ---")
    print(f"Highest level : {highest:.2f} m")
    print(f"Lowest level  : {lowest:.2f} m")
    print(f"Average level : {average:.2f} m")
    print(f"Total overflow: {total_overflow:.2f} m3")
    print(f"Total shortage: {total_shortage:.2f} m3")

    alerts = [row for row in rows if row[3] != "NORMAL"]
    if len(alerts) == 0:
        print("Alerts: none")
    else:
        print("Alerts:")
        for row in alerts:
            print(f"  Hour {row[0]}: {row[3]}")


def main():
    """Read the data, run the simulation, show the results."""
    print("=== Water Tank Simulator ===")
    length, width, height, start_level = read_tank_data()
    hours = int(read_in_range(f"Hours to simulate (1 to {MAX_HOURS}): ", 1, MAX_HOURS, whole=True))
    inflows, outflows = read_flows(hours)

    area = tank_area(length, width)
    print(f"\nTank capacity: {tank_capacity(area, height):.2f} m3")
    print("\n--- Hourly results ---")
    rows = simulate(length, width, height, start_level, inflows, outflows)
    print_table(rows)
    print_summary(rows)


# run main() only when this file is executed directly
if __name__ == "__main__":
    main()
