# Employee Scheduler (Python + Flask)

## What it does

- Collects employee names and preferred shifts (**morning/afternoon/evening**) for each day of the week
- Generates a weekly schedule with these rules:
  - No employee works more than **one shift per day**
  - An employee works a maximum of **5 days per week**
  - Each day has **3 shifts**, and each shift tries to have at least **2 employees**
  - If a preferred shift is already "full" (capacity = 2), the app detects a conflict and tries:
    - another available shift on the **same day**, otherwise
    - an available shift on the **next day**
  - If a shift has fewer than 2 employees, the app randomly assigns employees who have not worked 5 days yet.

> Note: If there are not enough employees to satisfy all minimums (2 employees/shift/day), the app fills as many slots as possible.

## Requirements

- Python **3.10+** (3.8+ should also work)

## Run locally

### 1) Create and activate a virtual environment

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2) Install dependencies

```bash
pip install -r requirements.txt
```

### 3) Start the web app

```bash
python app.py
```

Then open:

- http://127.0.0.1:8080

## Project structure

```
employee-scheduler-python/
  app.py
  requirements.txt
  scheduler/
    models.py
    store.py
    scheduling_service.py
  templates/
    index.html
    schedule.html
  static/
    styles.css
```

## Screenshots

![Landing Page](webapp.png)

![Weekly Schedule](weekly.png)

![Notes](notes.png)
