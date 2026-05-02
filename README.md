# 🏥 MediBook Plus - Full Stack Medical Portal

MediBook Plus is a modern, responsive, and full-stack web application designed for hospitals and clinics. It features a seamless patient-facing interface for booking appointments and contacting the clinic, paired with a secure, backend-driven Admin Dashboard for managing doctors, appointments, and patient inquiries.

## 🚀 Features

### For Patients
- **Beautiful Landing Page:** Highlights hospital services, top specialists, and emergency contact details.
- **Dynamic Doctor Selection:** View the live roster of doctors fetched directly from the database.
- **Interactive Booking Wizard:** Book an appointment by selecting a doctor and an available time slot seamlessly.
- **Appointment Tracking:** Check the status of your booked appointments using your email.
- **Contact Form:** Send inquiries directly to the clinic administrators.

### For Administrators
- **Secure Login Portal:** Session-based authentication protecting the admin routes.
- **Appointments Management:** View a live feed of all incoming appointments and cancel/remove them if necessary.
- **Doctor Management:** Add new doctors to the system (instantly updating the public website) and remove outgoing staff.
- **Message Center:** Read and resolve inquiries sent via the public Contact form.

## 🛠️ Technology Stack
- **Backend:** Python, Flask
- **Database:** MongoDB (using `pymongo`)
- **Frontend:** HTML5, Vanilla CSS (Custom Design System), JavaScript (Fetch API for dynamic rendering)

## 📦 Setup & Installation

Follow these steps to run the MediBook application locally:

### 1. Prerequisites
- **Python 3.x** installed on your system.
- **MongoDB Server** installed and running locally on the default port `27017`.

### 2. Install Dependencies
Navigate to the project directory and install the required Python packages:
```bash
pip install Flask pymongo
```
*(Or use `pip install -r requirements.txt` if you are using a virtual environment)*

### 3. Run the Application
Start the Flask development server:
```bash
python app.py
```
The server will start, and the database will automatically seed with default doctors if empty.

### 4. Access the Portals
- **Public Portal:** Open your browser and go to `http://localhost:5000/`
- **Admin Dashboard:** Go to `http://localhost:5000/admin`
  - *Default Admin Credentials:* Username: `admin` / Password: `password123`

## 📁 Project Structure

```
MediBook/
├── app.py                  # Main Flask application and API routes
├── README.md               # Project documentation
├── templates/
│   ├── index.html          # Public single-page application (Patient Portal)
│   ├── login.html          # Admin authentication gateway
│   └── admin.html          # Secure Admin Dashboard
```

---
*Built with ❤️ for better healthcare management.*
