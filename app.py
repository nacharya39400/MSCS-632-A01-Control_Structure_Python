from __future__ import annotations

from typing import Dict, Any, Optional

from flask import Flask, redirect, render_template, request, url_for

from scheduler import Day, Employee, EmployeeStore, Shift, ScheduleResult, generate_weekly_schedule


app = Flask(__name__)

employee_store = EmployeeStore()
last_schedule: Optional[ScheduleResult] = None


def _empty_form() -> Dict[str, Any]:
    # Default: Morning for all days
    form: Dict[str, Any] = {"name": ""}
    for d in Day.ordered_week():
        form[d.form_name] = Shift.MORNING.name
    return form


@app.get("/")
def index():
    # Show blank form on initial render
    form = _empty_form()
    return render_template(
        "index.html",
        form=form,
        employees=employee_store.all(),
        shifts=list(Shift),
        days=Day.ordered_week(),
        employee_count=employee_store.size(),
        has_schedule=last_schedule is not None,
        error=None,
    )


@app.post("/employees")
def add_employee():
    global last_schedule

    name = (request.form.get("name") or "").strip()

    # Build preferences dict
    prefs = {}
    for d in Day.ordered_week():
        raw = request.form.get(d.form_name)
        shift = None
        if raw:
            try:
                shift = Shift[raw]
            except KeyError:
                shift = None
        prefs[d] = shift

    if not name:
        # Basic error handling, preserve submitted form values
        form = {"name": request.form.get("name", "")}
        for d in Day.ordered_week():
            form[d.form_name] = request.form.get(d.form_name, Shift.MORNING.name)

        return render_template(
            "index.html",
            form=form,
            employees=employee_store.all(),
            shifts=list(Shift),
            days=Day.ordered_week(),
            employee_count=employee_store.size(),
            has_schedule=last_schedule is not None,
            error="Employee name is required.",
        )

    employee_store.add(Employee(name=name, preferences=prefs))
    return redirect(url_for("index"))


@app.post("/schedule/generate")
def generate():
    global last_schedule
    last_schedule = generate_weekly_schedule(employee_store.all())
    return redirect(url_for("schedule"))


@app.get("/schedule")
def schedule():
    if last_schedule is None:
        return redirect(url_for("index"))

    return render_template(
        "schedule.html",
        schedule=last_schedule.assignments,
        notes=last_schedule.notes,
        days=Day.ordered_week(),
        shifts=list(Shift),
    )


@app.post("/reset")
def reset():
    global last_schedule
    employee_store.clear()
    last_schedule = None
    return redirect(url_for("index"))


if __name__ == "__main__":
    # Use port 8080 to match the Spring Boot example
    app.run(host="127.0.0.1", port=8080, debug=True)
