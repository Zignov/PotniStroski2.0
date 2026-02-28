let editingTripId = null;
let cachedTrips = [];


function capitalizeWords(value) {
    return value
        .trim()
        .split(/\s+/)
        .map(word => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
        .join(" ");
}

async function loadLocationSuggestions(query = "") {
    const data = await fetchJSON(`/locations/?q=${encodeURIComponent(query)}`);
    const datalist = document.getElementById("location-suggestions");

    datalist.innerHTML = data
        .map(location => `<option value="${location.name}"></option>`)
        .join("");
}

function attachLocationAutocomplete() {
    const originInput = document.getElementById("origin");
    const destinationInput = document.getElementById("destination");

    const handler = async (event) => {
        const value = event.target.value.trim();
        await loadLocationSuggestions(value);
    };

    originInput.addEventListener("input", handler);
    destinationInput.addEventListener("input", handler);
}

function addMinutesToTimeString(timeValue, minutesToAdd) {
    if (!timeValue) {
        return "";
    }

    const [hours, minutes] = timeValue.split(":").map(Number);
    const totalMinutes = (hours * 60) + minutes + Number(minutesToAdd || 0);

    const normalized = ((totalMinutes % 1440) + 1440) % 1440;
    const resultHours = Math.floor(normalized / 60);
    const resultMinutes = normalized % 60;

    return `${String(resultHours).padStart(2, "0")}:${String(resultMinutes).padStart(2, "0")}`;
}

function updateEstimatedArrival() {
    const departureRaw = document.getElementById("departure_time").value;
    const duration = Number(document.getElementById("estimated_duration").value || 0);

    if (!departureRaw) {
        document.getElementById("estimated_arrival_time").value = "";
        return;
    }

    try {
        const departureTime = normalizeTimeString(departureRaw);
        document.getElementById("departure_time").value = departureTime;
        document.getElementById("estimated_arrival_time").value = addMinutesToTimeString(departureTime, duration);
    } catch {
        // user is still typing, ignore until valid
    }
}

function calculateMinutesBetweenTimes(startTime, endTime) {
    if (!startTime || !endTime) {
        return 0;
    }

    const [startHours, startMinutes] = startTime.split(":").map(Number);
    const [endHours, endMinutes] = endTime.split(":").map(Number);

    let startTotal = (startHours * 60) + startMinutes;
    let endTotal = (endHours * 60) + endMinutes;

    if (endTotal < startTotal) {
        endTotal += 1440;
    }

    return endTotal - startTotal;
}


function formatDateForDisplay(dateObj) {
    const day = String(dateObj.getDate()).padStart(2, "0");
    const month = String(dateObj.getMonth() + 1).padStart(2, "0");
    const year = dateObj.getFullYear();
    return `${day}.${month}.${year}`;
}

function convertDisplayDateToIso(displayDate) {
    const match = /^(\d{2})\.(\d{2})\.(\d{4})$/.exec(displayDate.trim());
    if (!match) {
        throw new Error("Datum mora biti v obliki DD.MM.YYYY");
    }

    const [, day, month, year] = match;
    return `${year}-${month}-${day}`;
}

function normalizeTimeString(value) {
    const trimmed = value.trim();
    const match = /^(\d{1,2}):(\d{2})$/.exec(trimmed);
    if (!match) {
        throw new Error("Ura mora biti v obliki HH:MM");
    }

    let hours = Number(match[1]);
    let minutes = Number(match[2]);

    if (hours < 0 || hours > 23 || minutes < 0 || minutes > 59) {
        throw new Error("Neveljavna ura");
    }

    return `${String(hours).padStart(2, "0")}:${String(minutes).padStart(2, "0")}`;
}

function updateDurationFromArrival() {
    const departureRaw = document.getElementById("departure_time").value;
    const arrivalRaw = document.getElementById("estimated_arrival_time").value;

    if (!departureRaw || !arrivalRaw) {
        return;
    }

    try {
        const departureTime = normalizeTimeString(departureRaw);
        const arrivalTime = normalizeTimeString(arrivalRaw);

        document.getElementById("departure_time").value = departureTime;
        document.getElementById("estimated_arrival_time").value = arrivalTime;

        const duration = calculateMinutesBetweenTimes(departureTime, arrivalTime);
        document.getElementById("estimated_duration").value = duration;
    } catch {
        // user is still typing, ignore until valid
    }
}

async function fetchJSON(url, options = {}) {
    const response = await fetch(url, options);

    if (!response.ok) {
        let errorMessage = "Prišlo je do napake.";
        try {
            const errorData = await response.json();
            errorMessage = errorData.detail || JSON.stringify(errorData);
        } catch {
            errorMessage = response.statusText;
        }
        throw new Error(errorMessage);
    }

    const contentType = response.headers.get("content-type") || "";
    if (contentType.includes("application/json")) {
        return response.json();
    }

    return null;
}

function showMessage(elementId, text, type) {
    const box = document.getElementById(elementId);
    box.textContent = text;
    box.className = `message ${type}`;
    box.style.display = "block";
}

function clearMessage(elementId) {
    const box = document.getElementById(elementId);
    box.textContent = "";
    box.className = "message";
    box.style.display = "none";
}

function populateSelect(selectElement, items, labelBuilder, includeEmpty = false, emptyText = "Izberi") {
    const previousValue = selectElement.value;
    selectElement.innerHTML = "";

    if (includeEmpty) {
        const emptyOption = document.createElement("option");
        emptyOption.value = "";
        emptyOption.textContent = emptyText;
        selectElement.appendChild(emptyOption);
    }

    for (const item of items) {
        const option = document.createElement("option");
        option.value = item.id;
        option.textContent = labelBuilder(item);
        selectElement.appendChild(option);
    }

    if ([...selectElement.options].some(option => option.value === previousValue)) {
        selectElement.value = previousValue;
    }
}

function resetSummary() {
    document.getElementById("summary-total-trips").textContent = "0";
    document.getElementById("summary-total-kilometers").textContent = "0.00";
    document.getElementById("summary-total-amount").textContent = "0.00";
}

function resetTripForm(keepSelections = true) {
    const selectedEmployee = document.getElementById("employee_id").value;
    const selectedVehicle = document.getElementById("vehicle_id").value;
    const selectedDate = document.getElementById("trip_date").value;

    editingTripId = null;
    document.getElementById("editing_trip_id").value = "";
    document.getElementById("trip-form").reset();
    document.getElementById("trip-form-title").textContent = "Dodaj pot";
    document.getElementById("trip-submit-btn").textContent = "Shrani pot";
    document.getElementById("trip-cancel-btn").style.display = "none";

    document.getElementById("reimbursement_rate").value = "0.43";
    document.getElementById("estimated_duration").value = "";
    document.getElementById("estimated_arrival_time").value = "";
    document.getElementById("is_round_trip").checked = true;
    document.getElementById("origin").value = "Šmartno Cerklje";
    document.getElementById("departure_time").value = "08:00";

    if (keepSelections) {
        document.getElementById("employee_id").value = selectedEmployee;
        document.getElementById("vehicle_id").value = selectedVehicle;
        document.getElementById("trip_date").value = selectedDate;
    } else {
        const now = new Date();
        document.getElementById("trip_date").value = formatDateForDisplay(now);
    }

    updateEstimatedArrival();
}

async function loadEmployees() {
    const employees = await fetchJSON("/employees/");

    const tripEmployeeSelect = document.getElementById("employee_id");
    const reportEmployeeSelect = document.getElementById("report_employee_id");
    const deleteEmployeeSelect = document.getElementById("delete_employee_id");

    populateSelect(
        tripEmployeeSelect,
        employees,
        (employee) => `${employee.full_name} (ID: ${employee.id})`
    );

    populateSelect(
        reportEmployeeSelect,
        employees,
        (employee) => `${employee.full_name} (ID: ${employee.id})`
    );

    populateSelect(
        deleteEmployeeSelect,
        employees,
        (employee) => `${employee.full_name} (ID: ${employee.id})`,
        true,
        "Izberi zaposlenega"
    );
}

async function loadVehicles() {
    const vehicles = await fetchJSON("/vehicles/");
    const vehicleSelect = document.getElementById("vehicle_id");
    const deleteVehicleSelect = document.getElementById("delete_vehicle_id");

    populateSelect(
        vehicleSelect,
        vehicles,
        (vehicle) => `${vehicle.make_model}${vehicle.registration ? ` (${vehicle.registration})` : ""}`,
        true,
        "Brez vozila"
    );

    populateSelect(
        deleteVehicleSelect,
        vehicles,
        (vehicle) => `${vehicle.make_model}${vehicle.registration ? ` (${vehicle.registration})` : ""}`,
        true,
        "Izberi vozilo"
    );
}

async function loadTrips() {
    const employeeId = document.getElementById("report_employee_id").value;
    const month = document.getElementById("report_month").value;
    const year = document.getElementById("report_year").value;

    let url = "/trips/";

    if (employeeId && month && year) {
        url = `/trips/?employee_id=${employeeId}&year=${year}&month=${month}`;
    }

    const trips = await fetchJSON(url);
    cachedTrips = trips;

    const tbody = document.getElementById("trips-table-body");

    if (!trips.length) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7">Ni podatkov.</td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = trips
        .map((trip) => `
            <tr>
                <td>${trip.id}</td>
                <td>${trip.trip_date}</td>
                <td>${trip.purpose}</td>
                <td>${trip.route_text || `${trip.origin} - ${trip.destination}`}</td>
                <td>${Number(trip.kilometers).toFixed(2)}</td>
                <td>${Number(trip.reimbursement_amount).toFixed(2)}</td>
                <td>
                    <button type="button" onclick="startEditTrip(${trip.id})">Uredi</button>
                    <button type="button" class="secondary" onclick="deleteTrip(${trip.id})">Izbriši</button>
                </td>
            </tr>
        `)
        .join("");
}

async function loadMonthlySummary() {
    clearMessage("summary-message");

    const employeeId = document.getElementById("report_employee_id").value;
    const month = document.getElementById("report_month").value;
    const year = document.getElementById("report_year").value;

    if (!employeeId || !month || !year) {
        resetSummary();
        showMessage("summary-message", "Izberi zaposlenega, mesec in leto.", "error");
        return;
    }

    try {
        const data = await fetchJSON(
            `/reports/monthly?employee_id=${employeeId}&year=${year}&month=${month}`
        );

        document.getElementById("summary-total-trips").textContent = data.total_trips;
        document.getElementById("summary-total-kilometers").textContent = Number(data.total_kilometers).toFixed(2);
        document.getElementById("summary-total-amount").textContent = Number(data.total_reimbursement).toFixed(2);

        if (data.total_trips === 0) {
            showMessage("summary-message", "Za izbrani mesec ni vnesenih poti.", "error");
        } else {
            showMessage("summary-message", "Povzetek je uspešno osvežen.", "success");
        }
    } catch (error) {
        resetSummary();
        showMessage("summary-message", error.message, "error");
    }
}

async function calculateDistance() {
    clearMessage("trip-message");

    const originValue = capitalizeWords(document.getElementById("origin").value);
    const destinationValue = capitalizeWords(document.getElementById("destination").value);
    const roundTrip = document.getElementById("is_round_trip").checked;

    document.getElementById("origin").value = originValue;
    document.getElementById("destination").value = destinationValue;

    if (!originValue || !destinationValue) {
        showMessage("trip-message", "Vnesi odhod in prihod za izračun razdalje.", "error");
        return;
    }

    const button = document.getElementById("calculate-distance-btn");
    const originalText = button.textContent;
    button.disabled = true;
    button.textContent = "Računam...";

    try {
        const data = await fetchJSON("/distance/calculate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                origin: originValue,
                destination: destinationValue,
                round_trip: roundTrip
            })
        });

        document.getElementById("kilometers").value = Number(data.kilometers).toFixed(2);
        document.getElementById("estimated_duration").value = data.duration_minutes;
        updateEstimatedArrival();

        document.getElementById("route_text").value = roundTrip
        ? `${originValue} - ${destinationValue} - ${originValue}`
        : `${originValue} - ${destinationValue}`;

        showMessage(
            "trip-message",
            `Razdalja: ${Number(data.kilometers).toFixed(2)} km, čas vožnje: ${data.duration_minutes} min`,
            "success"
        );
    } catch (error) {
        showMessage("trip-message", error.message, "error");
    } finally {
        button.disabled = false;
        button.textContent = originalText;
    }
}

async function submitEmployeeForm(event) {
    event.preventDefault();
    clearMessage("employee-message");

    const payload = {
        full_name: document.getElementById("employee_full_name").value,
        address: document.getElementById("employee_address").value || null,
        city: document.getElementById("employee_city").value || null
    };

    try {
        await fetchJSON("/employees/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        showMessage("employee-message", "Zaposleni je bil uspešno shranjen.", "success");
        document.getElementById("employee-form").reset();
        await loadEmployees();
        await loadMonthlySummary();
    } catch (error) {
        showMessage("employee-message", error.message, "error");
    }
}

async function deleteEmployee() {
    clearMessage("employee-message");

    const employeeId = document.getElementById("delete_employee_id").value;
    if (!employeeId) {
        showMessage("employee-message", "Izberi zaposlenega za brisanje.", "error");
        return;
    }

    const confirmed = confirm("Ali res želiš izbrisati izbranega zaposlenega?");
    if (!confirmed) {
        return;
    }

    try {
        await fetchJSON(`/employees/${employeeId}`, {
            method: "DELETE"
        });

        showMessage("employee-message", "Zaposleni je bil uspešno izbrisan.", "success");
        await loadEmployees();
        await loadMonthlySummary();
        await loadTrips();
    } catch (error) {
        showMessage("employee-message", error.message, "error");
    }
}

async function submitVehicleForm(event) {
    event.preventDefault();
    clearMessage("vehicle-message");

    const payload = {
        make_model: document.getElementById("vehicle_make_model").value,
        registration: document.getElementById("vehicle_registration").value || null
    };

    try {
        await fetchJSON("/vehicles/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        showMessage("vehicle-message", "Vozilo je bilo uspešno shranjeno.", "success");
        document.getElementById("vehicle-form").reset();
        await loadVehicles();
    } catch (error) {
        showMessage("vehicle-message", error.message, "error");
    }
}

async function deleteVehicle() {
    clearMessage("vehicle-message");

    const vehicleId = document.getElementById("delete_vehicle_id").value;
    if (!vehicleId) {
        showMessage("vehicle-message", "Izberi vozilo za brisanje.", "error");
        return;
    }

    const confirmed = confirm("Ali res želiš izbrisati izbrano vozilo?");
    if (!confirmed) {
        return;
    }

    try {
        await fetchJSON(`/vehicles/${vehicleId}`, {
            method: "DELETE"
        });

        showMessage("vehicle-message", "Vozilo je bilo uspešno izbrisano.", "success");
        await loadVehicles();
    } catch (error) {
        showMessage("vehicle-message", error.message, "error");
    }
}

async function submitTripForm(event) {
    event.preventDefault();
    clearMessage("trip-message");

    const employeeId = document.getElementById("employee_id").value;
    const vehicleId = document.getElementById("vehicle_id").value;

    const originValue = capitalizeWords(document.getElementById("origin").value);
    const destinationValue = capitalizeWords(document.getElementById("destination").value);
    const roundTrip = document.getElementById("is_round_trip").checked;

    document.getElementById("origin").value = originValue;
    document.getElementById("destination").value = destinationValue;

    const routeTextValue = roundTrip
        ? `${originValue} - ${destinationValue} - ${originValue}`
        : `${originValue} - ${destinationValue}`;

    document.getElementById("route_text").value = routeTextValue;

    const payload = {
        trip_date: convertDisplayDateToIso(document.getElementById("trip_date").value),
        departure_time: normalizeTimeString(document.getElementById("departure_time").value),
        purpose: document.getElementById("purpose").value,
        origin: originValue,
        destination: destinationValue,
        route_text: routeTextValue,
        is_round_trip: roundTrip,
        kilometers: Number(document.getElementById("kilometers").value),
        estimated_duration_minutes: Number(document.getElementById("estimated_duration").value || 0),
        reimbursement_rate: Number(document.getElementById("reimbursement_rate").value),
        employee_id: Number(employeeId),
        vehicle_id: vehicleId ? Number(vehicleId) : null
    };

    try {
        if (editingTripId) {
            await fetchJSON(`/trips/${editingTripId}`, {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            });
            showMessage("trip-message", "Pot je bila uspešno posodobljena.", "success");
            resetTripForm(false);
        } else {
            await fetchJSON("/trips/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            });
            showMessage("trip-message", "Pot je bila uspešno shranjena.", "success");
            resetTripForm(true);
            document.getElementById("employee_id").value = employeeId;
            document.getElementById("vehicle_id").value = vehicleId;
        }

        await loadTrips();
        await loadEmployees();
        await loadVehicles();
        await loadMonthlySummary();
    } catch (error) {
        showMessage("trip-message", error.message, "error");
    }
}

function startEditTrip(tripId) {
    const trip = cachedTrips.find((item) => item.id === tripId);
    if (!trip) {
        alert("Izbrana pot ni bila najdena.");
        return;
    }

    editingTripId = trip.id;
    document.getElementById("editing_trip_id").value = trip.id;

    document.getElementById("trip-form-title").textContent = `Uredi pot (ID: ${trip.id})`;
    document.getElementById("trip-submit-btn").textContent = "Shrani spremembe";
    document.getElementById("trip-cancel-btn").style.display = "block";

    document.getElementById("employee_id").value = String(trip.employee_id);
    document.getElementById("vehicle_id").value = trip.vehicle_id ? String(trip.vehicle_id) : "";
    const [year, month, day] = trip.trip_date.split("-");
    document.getElementById("trip_date").value = `${day}.${month}.${year}`;
    document.getElementById("departure_time").value = (trip.departure_time || "08:00").slice(0, 5);
    document.getElementById("purpose").value = trip.purpose;
    document.getElementById("origin").value = trip.origin;
    document.getElementById("destination").value = trip.destination;
    document.getElementById("route_text").value = trip.route_text || "";
    document.getElementById("is_round_trip").checked = Boolean(trip.is_round_trip);
    document.getElementById("kilometers").value = trip.kilometers;
    document.getElementById("estimated_duration").value = trip.estimated_duration_minutes || "";
    document.getElementById("reimbursement_rate").value = trip.reimbursement_rate;
    updateEstimatedArrival();

    window.scrollTo({ top: 0, behavior: "smooth" });
}

async function deleteTrip(tripId) {
    const confirmed = confirm(`Ali res želiš izbrisati pot z ID ${tripId}?`);
    if (!confirmed) {
        return;
    }

    try {
        await fetchJSON(`/trips/${tripId}`, {
            method: "DELETE"
        });

        if (editingTripId === tripId) {
            resetTripForm();
        }

        await loadTrips();
        await loadMonthlySummary();
    } catch (error) {
        alert(`Napaka pri brisanju: ${error.message}`);
    }
}

function openDownloadUrl(url) {
    if (window.pywebview && window.pywebview.api) {
        window.pywebview.api.open_external(url);
    } else {
        window.open(url, "_blank");
    }
}

function exportMonthlyReport() {
    const employeeId = document.getElementById("report_employee_id").value;
    const month = document.getElementById("report_month").value;
    const year = document.getElementById("report_year").value;

    if (!employeeId || !month || !year) {
        alert("Prosim izpolni zaposlenega, mesec in leto.");
        return;
    }

    const url = `http://127.0.0.1:8000/reports/monthly/export?employee_id=${employeeId}&year=${year}&month=${month}`;
    openDownloadUrl(url);
}

function exportYearlyReport() {
    const employeeId = document.getElementById("report_employee_id").value;
    const year = document.getElementById("report_year").value;

    if (!employeeId || !year) {
        alert("Prosim izpolni zaposlenega in leto.");
        return;
    }

    const url = `http://127.0.0.1:8000/reports/yearly/export?employee_id=${employeeId}&year=${year}`;
    openDownloadUrl(url);
}

function setDefaultDates() {
    const today = new Date();

    document.getElementById("trip_date").value = formatDateForDisplay(today);
    document.getElementById("departure_time").value = "08:00";
    document.getElementById("origin").value = "Šmartno Cerklje";
    document.getElementById("is_round_trip").checked = true;

    document.getElementById("report_month").value = today.getMonth() + 1;
    document.getElementById("report_year").value = today.getFullYear();

    updateEstimatedArrival();
}

async function initPage() {
    try {
        setDefaultDates();
        await loadEmployees();
        await loadVehicles();
        await loadTrips();
        await loadMonthlySummary();
        await loadLocationSuggestions();
        attachLocationAutocomplete();
        resetTripForm(true);

        document.getElementById("employee-form").addEventListener("submit", submitEmployeeForm);
        document.getElementById("vehicle-form").addEventListener("submit", submitVehicleForm);
        document.getElementById("delete-employee-btn").addEventListener("click", deleteEmployee);
        document.getElementById("delete-vehicle-btn").addEventListener("click", deleteVehicle);

        document.getElementById("trip-form").addEventListener("submit", submitTripForm);
        document.getElementById("trip-cancel-btn").addEventListener("click", () => resetTripForm(true));
        document.getElementById("calculate-distance-btn").addEventListener("click", calculateDistance);

        document.getElementById("estimated_duration").addEventListener("input", updateEstimatedArrival);
        document.getElementById("estimated_arrival_time").addEventListener("input", updateDurationFromArrival);

        document.getElementById("departure_time").addEventListener("change", updateEstimatedArrival);
        document.getElementById("is_round_trip").addEventListener("change", async () => {
            const originValue = document.getElementById("origin").value.trim();
            const destinationValue = document.getElementById("destination").value.trim();

            if (originValue && destinationValue) {
                await calculateDistance();
            }
        });

        document.getElementById("export-btn").addEventListener("click", exportMonthlyReport);
        document.getElementById("export-year-btn").addEventListener("click", exportYearlyReport);
        document.getElementById("refresh-trips-btn").addEventListener("click", loadTrips);
        document.getElementById("refresh-summary-btn").addEventListener("click", async () => {
            await loadMonthlySummary();
            await loadTrips();
        });

        document.getElementById("report_employee_id").addEventListener("change", async () => {
            await loadMonthlySummary();
            await loadTrips();
        });

        document.getElementById("report_month").addEventListener("change", async () => {
            await loadMonthlySummary();
            await loadTrips();
        });

        document.getElementById("report_year").addEventListener("change", async () => {
            await loadMonthlySummary();
            await loadTrips();
        });
    } catch (error) {
        alert(`Napaka pri nalaganju podatkov: ${error.message}`);
    }
}

document.addEventListener("DOMContentLoaded", initPage);