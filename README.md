# HealthSync Analytics 🏥

> A Smart Healthcare Data Integration System built with Python, Flask, and MongoDB.

HealthSync Analytics is a robust backend system and dynamic dashboard designed to manage, process, and visualize complex healthcare data. It was built to demonstrate advanced NoSQL database capabilities, shifting heavy computational workloads from the application layer to the database layer using MongoDB Aggregation Pipelines.

## ✨ Features

- **Dynamic Frontend Dashboard:** A premium, dark-mode glassmorphism UI that polls data asynchronously.
- **Intelligent Medical Search:** Uses MongoDB's `$text` index to provide full-text search across doctor consultations directly from the UI.
- **Live Audit Trail Widget:** A real-time scrolling feed proving that the automated auditing system is intercepting and logging every action for HIPAA compliance.
- **Advanced Aggregation Pipelines:** Uses `$group`, `$cond`, `$multiply`, and `$divide` to calculate real-time patient alert percentages, 24-hour average vitals, and doctor workloads entirely on the database side.
- **Programmatic Indexing:** Implements Single, Compound, Text, and TTL (Time-To-Live) indexes for highly optimized query performance.
- **RESTful API:** Clean and modular endpoints for managing Patient Vitals, Doctor Notes, and Medical Imaging.

## 🚀 Tech Stack

- **Backend:** Python, Flask
- **Database:** MongoDB (PyMongo)
- **Frontend:** HTML5, Vanilla CSS (Glassmorphism), Vanilla JavaScript

## ⚙️ Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/HealthSync-Analytics.git
   cd HealthSync-Analytics
   ```

2. **Set up the virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: .\venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the Database:**
   *(Ensure MongoDB is running locally on port 27017, or set a `MONGO_URI` environment variable)*
   ```bash
   python init_db.py
   ```

5. **Run the Application:**
   ```bash
   python app.py
   ```
   *Visit `http://127.0.0.1:5000/` in your browser to view the dashboard!*

## 🔮 Future Roadmap
- [ ] Integrate IoT device streams for real-time vitals.
- [ ] Add JWT Authentication for Doctors and Nurses.
- [ ] Implement AI-driven diagnosis predictions using Python ML libraries.
