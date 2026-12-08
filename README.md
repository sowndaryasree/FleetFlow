# 🚛 FleetFlow — Operations & Fleet Management System

**FleetFlow** is a full-stack web application designed to streamline day-to-day operations for earthmoving and construction transport businesses (JCB backhoe loaders and tipper lorries). Built with **FastAPI**, **SQLAlchemy**, and **Supabase PostgreSQL**, it centralizes vehicle records, driver rosters, trip billing, fuel logs, maintenance expenses, driver salaries, monthly attendance, and Excel financial reporting into a responsive, dark-themed interface.

🔗 **Live Demo:** [fleetflowmanagement.vercel.app](https://fleetflowmanagement.vercel.app)

---

## 🔐 Demo Credentials

Use the following admin credentials to sign in and explore the live dashboard:

- **Username:** `harish`
- **Password:** `12345`

---

## ✨ Key Features

- **📊 Executive Dashboard & Analytics:** Real-time KPI cards tracking total revenue, loading costs, fuel spend, maintenance expenses, and net profit, paired with interactive monthly revenue and per-vehicle net profitability charts.
- **🚜 Vehicle & Fleet Registry:** Manage JCBs and tipper lorries with unit capacity tracking, duplicate registration number validation, and quick edit/delete controls.
- **👷 Driver Roster & Monthly Attendance:** Maintain driver contact and license records and track daily attendance (`Present`, `Half Day`, `Absent`) on an interactive monthly calendar grid.
- **🛣️ Trip & Work Order Logging:** Record material deliveries (`M.SAND`, `P.SAND`, aggregate/jalli) and JCB earthmoving work hours, locations, units, loading costs, and customer payments.
- **⛽ Fuel & 🛠️ Maintenance Tracking:** Log fuel fills (litres, rate, auto-calculated total cost, bunk/station) and workshop maintenance expenses per vehicle.
- **💰 Salary Management & Excel Export:** Track driver payouts and export a multi-sheet `.xlsx` report (`Trips`, `Fuel`, `Maintenance`, `Salary`, `Vehicles`, `Drivers`, `Attendance`) with one click.
- **📱 Mobile-First Responsive Drawer UI:** Dark, minimal interface with a slide-out sidebar drawer and touch-friendly tables for on-site mobile use.

---

## 🛠️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend API** | Python 3, FastAPI, Pydantic, Uvicorn |
| **ORM & Database** | SQLAlchemy, PostgreSQL (Supabase Pooler) |
| **Frontend** | HTML5, CSS3 (Custom Dark UI + Responsive Drawer), Vanilla JavaScript, Chart.js |
| **Reporting** | OpenPyXL (Multi-sheet `.xlsx` generation) |
| **Deployment** | Vercel (Serverless Python Functions + Static Frontend) |

---

## 📁 Project Structure

```text
FleetFlow/
├── api/
│   └── index.py              # Vercel serverless entrypoint wrapping FastAPI
├── backend/
│   ├── database.py           # SQLAlchemy engine & Supabase PostgreSQL session setup
│   ├── main.py               # REST API routes (/api/*) & Excel report generator
│   └── models.py             # ORM models (User, Vehicle, Driver, Trip, Fuel, Maintenance, Salary, Attendance)
├── frontend/
│   ├── api.js                # Shared API client, auth guard, mobile viewport & drawer logic
│   ├── style.css             # Dark theme & mobile/tablet responsive styles
│   ├── login.html            # Admin authentication page
│   ├── dashboard.html        # KPI overview & Chart.js analytics
│   ├── vehicles.html         # Fleet vehicle CRUD
│   ├── drivers.html          # Driver directory CRUD
│   ├── trips.html            # Material supply & JCB trip logs
│   ├── fuel.html             # Fuel consumption & cost logs
│   ├── maintenance.html      # Service & repair records
│   ├── salary.html           # Driver salary ledger
│   └── attendance.html       # Interactive monthly attendance calendar
├── requirements.txt          # Python dependencies
└── vercel.json               # Vercel routing & build configuration
