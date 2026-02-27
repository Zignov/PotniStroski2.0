from io import BytesIO
from pathlib import Path
from datetime import datetime, timedelta
from app.paths import resource_path

from openpyxl import load_workbook


SLO_MONTHS = {
    1: "januar",
    2: "februar",
    3: "marec",
    4: "april",
    5: "maj",
    6: "junij",
    7: "julij",
    8: "avgust",
    9: "september",
    10: "oktober",
    11: "november",
    12: "december",
}

SHEET_BY_MONTH = {
    1: "jan",
    2: "feb",
    3: "mar",
    4: "apr",
    5: "maj",
    6: "jun",
    7: "jul",
    8: "aug",
    9: "sep",
    10: "okt",
    11: "nov",
    12: "dec",
}

TEMPLATE_PATH = resource_path("app/assets/fons_template.xlsx")


def _clear_trip_rows(ws, start_row: int = 30, end_row: int = 75):
    for row in range(start_row, end_row + 1):
        for col in range(1, 12):  # A:K
            ws.cell(row=row, column=col).value = None


def _format_time_for_excel(time_obj):
    if not time_obj:
        return None
    return time_obj.strftime("%H:%M")


def _calculate_arrival_time(departure_time, duration_minutes: int):
    if not departure_time:
        return None

    base = datetime.combine(datetime.today().date(), departure_time)
    result = base + timedelta(minutes=duration_minutes or 0)
    return result.time()


def build_monthly_report_workbook(report_data: dict) -> BytesIO:
    if not TEMPLATE_PATH.exists():
        raise FileNotFoundError(
            f"Predloga ni bila najdena: {TEMPLATE_PATH}. "
            f"Shrani FONS datoteko kot {TEMPLATE_PATH}"
        )

    wb = load_workbook(TEMPLATE_PATH)
    target_sheet_name = SHEET_BY_MONTH[report_data["month"]]

    if target_sheet_name not in wb.sheetnames:
        raise ValueError(f"V predlogi manjka list: {target_sheet_name}")

    for sheet_name in list(wb.sheetnames):
        if sheet_name != target_sheet_name:
            wb.remove(wb[sheet_name])

    ws = wb[target_sheet_name]

    # Header / employee info
    ws["F2"] = f"{SLO_MONTHS[report_data['month']]} {report_data['year']}"
    ws["E5"] = report_data["employee_name"]
    ws["E7"] = report_data.get("employee_role", "") or ""

    full_address = report_data.get("employee_address") or ""
    city = report_data.get("employee_city") or ""
    if full_address and city:
        full_address = f"{full_address}, {city}"
    elif city:
        full_address = city

    ws["E9"] = full_address

    ws["F11"] = None
    ws["F12"] = None
    ws["F13"] = None

    _clear_trip_rows(ws, 30, 75)

    trips = report_data["trips"][:46]

    for index, trip in enumerate(trips):
        row = 30 + index

        trip_date = trip["trip_date"]
        departure_time = trip.get("departure_time")
        duration_minutes = trip.get("estimated_duration_minutes", 0) or 0
        arrival_time = _calculate_arrival_time(departure_time, duration_minutes)

        route_text = trip["route_text"] or f'{trip["origin"]} - {trip["destination"]}'
        vehicle_label = trip.get("vehicle_label") or ""

        hours_part = duration_minutes // 60
        minutes_part = duration_minutes % 60

        ws.cell(row=row, column=1, value=trip_date)                               # A start day
        ws.cell(row=row, column=2, value=_format_time_for_excel(departure_time))  # B start time
        ws.cell(row=row, column=3, value=trip_date)                               # C end day
        ws.cell(row=row, column=4, value=_format_time_for_excel(arrival_time))    # D end time
        ws.cell(row=row, column=5, value=trip["purpose"])                         # E purpose
        ws.cell(row=row, column=6, value=route_text)                              # F route
        ws.cell(row=row, column=7, value=vehicle_label)                           # G vehicle
        ws.cell(row=row, column=8, value=0)                                       # H days
        ws.cell(row=row, column=9, value=hours_part)                              # I hours
        ws.cell(row=row, column=10, value=minutes_part)                           # J minutes
        ws.cell(row=row, column=11, value=trip["kilometers"])                     # K km

        ws.cell(row=row, column=1).number_format = "DD.MM.YYYY"
        ws.cell(row=row, column=3).number_format = "DD.MM.YYYY"
        ws.cell(row=row, column=11).number_format = "0.00"

    rate = report_data.get("rate", 0.43)

    ws["D77"] = "=SUM(K30:K75)"
    ws["E77"] = f"km x {str(rate).replace('.', ',')}€"
    ws["F77"] = f"=D77*{rate}"
    ws["F77"].number_format = "0.00"

    ws["F17"] = "=D77"
    ws["E21"] = "=F77+F19"

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def build_yearly_report_workbook(yearly_data: dict) -> BytesIO:
    if not TEMPLATE_PATH.exists():
        raise FileNotFoundError(
            f"Predloga ni bila najdena: {TEMPLATE_PATH}. "
            f"Shrani FONS datoteko kot {TEMPLATE_PATH}"
        )

    wb = load_workbook(TEMPLATE_PATH)

    for month in range(1, 13):
        sheet_name = SHEET_BY_MONTH[month]
        if sheet_name not in wb.sheetnames:
            continue

        ws = wb[sheet_name]
        month_data = yearly_data["months"][month]

        ws["F2"] = f"{SLO_MONTHS[month]} {yearly_data['year']}"
        ws["E5"] = yearly_data["employee_name"]
        ws["E7"] = yearly_data.get("employee_role", "") or ""

        full_address = yearly_data.get("employee_address") or ""
        city = yearly_data.get("employee_city") or ""
        if full_address and city:
            full_address = f"{full_address}, {city}"
        elif city:
            full_address = city

        ws["E9"] = full_address

        _clear_trip_rows(ws, 30, 75)

        trips = month_data["trips"][:46]

        for index, trip in enumerate(trips):
            row = 30 + index

            trip_date = trip["trip_date"]
            departure_time = trip.get("departure_time")
            duration_minutes = trip.get("estimated_duration_minutes", 0) or 0
            arrival_time = _calculate_arrival_time(departure_time, duration_minutes)

            route_text = trip["route_text"] or f'{trip["origin"]} - {trip["destination"]}'
            vehicle_label = trip.get("vehicle_label") or ""

            hours_part = duration_minutes // 60
            minutes_part = duration_minutes % 60

            ws.cell(row=row, column=1, value=trip_date)
            ws.cell(row=row, column=2, value=_format_time_for_excel(departure_time))
            ws.cell(row=row, column=3, value=trip_date)
            ws.cell(row=row, column=4, value=_format_time_for_excel(arrival_time))
            ws.cell(row=row, column=5, value=trip["purpose"])
            ws.cell(row=row, column=6, value=route_text)
            ws.cell(row=row, column=7, value=vehicle_label)
            ws.cell(row=row, column=8, value=0)
            ws.cell(row=row, column=9, value=hours_part)
            ws.cell(row=row, column=10, value=minutes_part)
            ws.cell(row=row, column=11, value=trip["kilometers"])

            ws.cell(row=row, column=1).number_format = "DD.MM.YYYY"
            ws.cell(row=row, column=3).number_format = "DD.MM.YYYY"
            ws.cell(row=row, column=11).number_format = "0.00"

        rate = month_data.get("rate", 0.43)

        ws["D77"] = "=SUM(K30:K75)"
        ws["E77"] = f"km x {str(rate).replace('.', ',')}€"
        ws["F77"] = f"=D77*{rate}"
        ws["F77"].number_format = "0.00"

        ws["F17"] = "=D77"
        ws["E21"] = "=F77+F19"

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output