# Real-Time Unified Shipment Tracking Platform

A production-grade SaaS shipment tracking system that integrates multiple courier services, normalizes tracking responses, provides real-time visibility, and delivers AI-powered delay analytics.

## 🚀 Features
- **Multi-Courier Integration**: Native support for FedEx, Delhivery, Blue Dart, and DTDC using the Adapter Pattern.
- **Normalization Engine**: Standardizes messy courier responses into a unified JSON schema.
- **Real-Time Visibility**: Powered by WebSockets and Redis Pub/Sub for instant status updates.
- **Background Polling**: Automated Celery workers that sync data every 5 minutes.
- **Multi-Channel Notifications**: In-app, Email (SMTP), and mock SMS/WhatsApp alerts.
- **AI-Powered Analytics**: Predictive delay modeling and courier performance benchmarking.
- **Enterprise Security**: JWT-based authentication with Role-Based Access Control (RBAC).
- **Dockerized**: One-click deployment with Docker Compose.

## 🛠️ Tech Stack
- **Backend**: Python (FastAPI), PostgreSQL, Redis, Celery, SQLAlchemy.
- **Frontend**: React.js, Tailwind CSS, Recharts, Lucide Icons.
- **DevOps**: Docker, Nginx, GitHub Actions (optional).

## 📂 Architecture Diagram
```text
+----------------+      +------------------+      +-------------------+
|   React Web    | <--- |   Nginx Proxy    | <--- |   Vite Bundle     |
|   Dashboard    |      +------------------+      +-------------------+
+-------^--------+               |
        | Websocket              | HTTP API
        |                        v
+-------v--------+      +------------------+      +-------------------+
|  Redis Pub/Sub | <--- | FastAPI Backend  | ---> |  Postgres DB      |
+-------^--------+      +------------------+      +-------------------+
        |                        ^
        |                        | Polling Task
        |                +------------------+      +-------------------+
        +--------------- |  Celery Worker   | ---> |  Courier APIs     |
                         +------------------+      +-------------------+
```

## 📦 Getting Started

### Prerequisites
- Docker & Docker Compose
- Python 3.10+ (for local development)
- Node.js 18+ (for local development)

### One-Click Setup (Docker)
1. Clone the repository.
2. Run the platform:
   ```bash
   docker-compose up --build
   ```
3. Access the platform at `http://localhost`.

### Manual Local Setup (Backend)
1. `cd backend`
2. `pip install -r requirements.txt`
3. Configure `.env` file.
4. `uvicorn app.main:app --reload`

### Manual Local Setup (Frontend)
1. `cd frontend`
2. `npm install`
3. `npm run dev`

## ☁️ Deployment Guide (AWS EC2)
1. **Provision EC2 Instance**: Use Ubuntu 22.04 LTS (t3.medium recommended).
2. **Install Docker**:
   ```bash
   sudo apt update
   sudo apt install docker.io docker-compose -y
   ```
3. **Configure Nginx**: Set up a reverse proxy for ports 80 (Frontend) and 8000 (Backend API).
4. **SSL Setup**: Use Certbot for Let's Encrypt SSL.
5. **Environment Variables**: Populate the production `.env` files.

## 📊 Analytics & Intelligence
The platform uses historical shipment event data to calculate a "Route Risk Score" which predicts potential delays before they happen. Anomaly detection flags shipments that haven't moved in 48 hours or show "logical backtracking" in their status updates.
