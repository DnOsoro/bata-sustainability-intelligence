import pandas as pd


REPORTING_DATE = pd.Timestamp("2026-11-30")


def calculate_cap_kpis(caps):
    """Calculate CAP performance indicators at the reporting date."""

    closed = caps[caps["CAP_Status"] == "Closed"].copy()
    open_caps = caps[caps["CAP_Status"] == "Open"].copy()

    overdue_open = open_caps[
        open_caps["Due_Date"] < REPORTING_DATE
    ]

    closed_on_time = int(closed["Closed_On_Time"].sum())
    closed_late = int(len(closed) - closed_on_time)

    on_time_closure_rate = (
        closed_on_time / len(closed) * 100
        if len(closed) > 0
        else 0.0
    )

    return {
        "Total_CAPs": int(len(caps)),
        "Closed_CAPs": int(len(closed)),
        "Open_CAPs": int(len(open_caps)),
        "Overdue_Open_CAPs": int(len(overdue_open)),
        "Open_Not_Overdue_CAPs": int(len(open_caps) - len(overdue_open)),
        "Closed_On_Time": closed_on_time,
        "Closed_Late": closed_late,
        "On_Time_Closure_Rate_Pct": round(on_time_closure_rate, 2),
    }
