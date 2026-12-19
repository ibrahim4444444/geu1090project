# Water Tank Simulator

A Python program that simulates the water level of a rectangular storage tank hour by hour.
Written for the GEU1090 course project.

## 1. The engineering problem

**Field:** Civil / water-supply engineering.

A building (or a small neighbourhood) stores water in a rectangular concrete tank.
Water is pumped **in** and consumed **out** at different rates during the day.
The engineer needs to know: *Will the tank overflow? Will it run empty? What is the water level at each hour?*

**Inputs (typed by the user):**

| Input | Unit |
|---|---|
| Tank length, width, height | m |
| Starting water level | m |
| Number of hours to simulate | h |
| Inflow rate for each hour | m³/h |
| Outflow rate for each hour | m³/h |

**What the program computes:**

- Tank capacity (m³)
- Water volume (m³) and water level (m) at the end of every hour
- The tank status each hour: `FULL`, `HIGH`, `NORMAL`, `LOW`, `EMPTY`
- Total water lost by overflow (m³) and total demand that could not be supplied (m³)
- Highest, lowest and average level, and a list of alerts

## 2. Method

**Equations** (time step Δt = 1 hour):

```
A      = L × W                      base area of the tank           (m²)
V_max  = A × H                      capacity                        (m³)
V_new  = V + (Q_in − Q_out) × 1 h   volume after one hour           (m³)
h      = V / A                      water level                     (m)
```

**Rules applied after each hour:**

- If `V_new > V_max`: the extra water overflows. `V = V_max` and the extra amount is added to *total overflow*.
- If `V_new < 0`: the demand could not be met. `V = 0` and the missing amount is added to *total shortage*.
- Status: `FULL` if V = V_max, `EMPTY` if V = 0, `HIGH` if level ≥ 80 % of H, `LOW` if level ≤ 20 % of H, otherwise `NORMAL`.

**How the program works:** it reads and validates the inputs, then loops over the hours.
In every hour it updates the volume, converts it to a level, finds the status and stores a row.
At the end it prints the table, the summary and the alerts.
The code is split into functions: `read_float`, `read_in_range`, `read_tank_data`, `read_flows`,
`tank_area`, `tank_capacity`, `next_volume`, `tank_status`, `simulate`, `summarize`,
`print_table`, `print_summary`, `main`.

**How to run** (Python 3, no extra libraries):

```
python main.py
```

## 3. Verification with two hand-solved examples

Tank: L = 4 m, W = 5 m, H = 3 m, so A = 20 m² and V_max = 60 m³.

### Example 1: normal operation

Start level 1.0 m (V = 20 m³). Inflow 10 m³/h and outflow 4 m³/h for 3 hours (net +6 m³/h).

| Hour | Expected V (m³) | Expected level (m) | Program V (m³) | Program level (m) |
|---|---|---|---|---|
| 1 | 20 + 6 = 26 | 26 / 20 = 1.30 | 26.00 | 1.30 |
| 2 | 32 | 1.60 | 32.00 | 1.60 |
| 3 | 38 | 1.90 | 38.00 | 1.90 |

Expected: highest 1.90 m, lowest 1.30 m, average (1.30 + 1.60 + 1.90) / 3 = 1.60 m, no overflow, no shortage.
Program output: identical (see `example_run.txt`).

### Example 2: overflow and empty tank

Start level 2.5 m (V = 50 m³). Inflows 20, 0, 0 m³/h and outflows 5, 30, 40 m³/h.

| Hour | Expected calculation | Expected V (m³) | Program V (m³) | Program status |
|---|---|---|---|---|
| 1 | 50 + 20 − 5 = 65 > 60, so overflow 5 | 60 | 60.00 | FULL |
| 2 | 60 + 0 − 30 = 30 | 30 | 30.00 | NORMAL |
| 3 | 30 + 0 − 40 = −10 < 0, so shortage 10 | 0 | 0.00 | EMPTY |

Expected: total overflow 5 m³, total shortage 10 m³, average level (3.00 + 1.50 + 0.00) / 3 = 1.50 m.
Program output: identical (see `example_run_overflow.txt`).

## 4. Sample run (Example 1)

```
=== Water Tank Simulator ===
--- Tank data ---
Tank length (m): 4
Tank width (m): 5
Tank height (m): 3
Starting water level (0 to 3.0 m): 1
Hours to simulate (1 to 168): 3
--- Flow rates ---
Hour 1 - inflow (m3/h): 10
Hour 1 - outflow (m3/h): 4
Hour 2 - inflow (m3/h): 10
Hour 2 - outflow (m3/h): 4
Hour 3 - inflow (m3/h): 10
Hour 3 - outflow (m3/h): 4

Tank capacity: 60.00 m3

--- Hourly results ---
Hour  Volume(m3)  Level(m)   Status
   1       26.00      1.30   NORMAL
   2       32.00      1.60   NORMAL
   3       38.00      1.90   NORMAL

--- Summary ---
Highest level : 1.90 m
Lowest level  : 1.30 m
Average level : 1.60 m
Total overflow: 0.00 m3
Total shortage: 0.00 m3
Alerts: none
```

## 5. Input checking

The program keeps asking again until the value is valid. It rejects:

- text instead of a number (e.g. `abc`)
- negative values and zero (tank sides must be between 0.5 m and 100 m)
- a starting level below 0 or above the tank height
- flow rates below 0 or above 10 000 m³/h
- a number of hours that is not a whole number between 1 and 168

## 6. Results and limits

**Assumptions:**

- The tank is a rectangular box with vertical walls.
- Inflow and outflow are constant during each hour.
- The time step is exactly 1 hour.
- Overflow water is lost and does not come back.

**What the program does not cover:**

- Round or irregular tank shapes
- Water losses by evaporation or leakage
- Changing flow rates inside one hour (pump start-up, valves)
- Pipe friction, pump curves and pressure
- Water quality or temperature

The results are only as good as the flow rates the user types in.
