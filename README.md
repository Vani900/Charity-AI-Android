# CharityChain AI 🌍⛓️
> Smart Multi-Resource Donation Mobile App · AI Matching · Blockchain Records · Emergency Mode

![CharityChain AI](https://img.shields.io/badge/CharityChain-AI-2E8B57?style=for-the-badge&logo=ethereum)
![React Native](https://img.shields.io/badge/React_Native-Expo-61DAFB?style=for-the-badge&logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi)
![Blockchain](https://img.shields.io/badge/Blockchain-Ethereum-3C3C3D?style=for-the-badge&logo=ethereum)

---

## 🌟 Features

| Module | Features |
|--------|---------|
| **User Module** | OTP/Google Login · Donation Flow · AI Matching · Real-Time Tracking · Proof Upload · QR Verification |
| **NGO Module** | NGO Registration · Requirement Posts · Donation Management · Analytics |
| **Admin Module** | NGO Verification · User Management · Fraud Detection · Platform Analytics |
| **AI Matching** | GPS Location · Urgency · Resource Type · Availability (Weighted Scoring) |
| **Emergency Mode** | Real-Time Alerts · One-Tap Donate · Highest-Priority Matching |
| **Blockchain** | Tamper-Proof Records · Solidity Smart Contract · Ethereum Testnet |
| **Notifications** | Firebase FCM · Real-Time WebSocket Updates |

---

## 🏗️ Project Structure

```
CharityAI App/
├── mobile/          ← React Native Expo App
│   ├── App.js
│   ├── app.json
│   └── src/
│       ├── screens/ ← 23 screens (User/NGO/Admin)
│       ├── navigation/
│       ├── redux/
│       ├── services/
│       └── utils/
├── backend/         ← FastAPI Backend
│   ├── app/
│   │   ├── api/     ← 10 API modules
│   │   ├── models/  ← SQLAlchemy models
│   │   ├── schemas/
│   │   └── services/← AI Matching · Blockchain · Firebase
│   └── Dockerfile
├── blockchain/      ← Solidity Smart Contract
│   ├── contracts/CharityChain.sol
│   └── scripts/deploy.js
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 🚀 Quick Start

### Option A: Docker (Recommended)

```bash
# 1. Clone and setup
cd "CharityAI App"
cp .env.example .env
# Edit .env with your values

# 2. Start all services
docker-compose up --build

# 3. API available at:
# http://localhost:8000
# Swagger docs: http://localhost:8000/docs
```

### Option B: Manual Setup

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Setup environment
copy .env.example .env
# Edit .env

# Start PostgreSQL (or use Docker)
docker run -d -p 5432:5432 \
  -e POSTGRES_USER=charityuser \
  -e POSTGRES_PASSWORD=charitypass \
  -e POSTGRES_DB=charitychain \
  postgres:15-alpine

# Run backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Blockchain (Local)

```bash
cd blockchain

npm install

# Start local Hardhat node
npx hardhat node

# Deploy contract (new terminal)
npx hardhat run scripts/deploy.js --network localhost

# Copy CONTRACT_ADDRESS from output to backend/.env
```

#### Mobile App

```bash
cd mobile

npm install

# Start Expo
npx expo start

# Press 'a' for Android emulator
# Press 'i' for iOS simulator
# Scan QR code for physical device
```

---

## 📋 API Documentation

Once the backend is running:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### API Modules

| Module | Prefix | Description |
|--------|--------|-------------|
| Auth | `/api/auth` | Register, OTP, Google login, JWT |
| Donations | `/api/donations` | CRUD, proof upload, QR, tracking |
| NGOs | `/api/ngos` | Registration, requirements, analytics |
| Admin | `/api/admin` | Verification, users, fraud detection |
| Matching | `/api/matching` | AI NGO matching algorithm |
| Emergency | `/api/emergency` | Alerts, one-tap donate |
| Notifications | `/api/notifications` | FCM, read/unread |
| Blockchain | `/api/blockchain` | Records, verification |
| Analytics | `/api/analytics` | Impact stats, trends |
| WebSocket | `/ws/tracking/{id}` | Real-time status updates |

---

## 🤖 AI Matching Algorithm

```
Match Score = 
  (Location Score    × 0.40) +   # GPS distance to NGO
  (Urgency Score     × 0.30) +   # CRITICAL=1.0, HIGH=0.75, MEDIUM=0.5, LOW=0.25
  (Resource Match    × 0.20) +   # Exact resource type match
  (Availability Score × 0.10)    # NGO's current load
```

---

## ⛓️ Blockchain Smart Contract

The `CharityChain.sol` contract stores:
- Donation ID, Donor Hash (SHA-256), NGO Hash (SHA-256)
- Timestamp, Status, Resource Type

**Events**: `DonationCreated`, `DonationStatusUpdated`, `DonationVerified`

Deploy:
```bash
cd blockchain
npx hardhat run scripts/deploy.js --network sepolia  # Testnet
npx hardhat run scripts/deploy.js --network localhost # Local
```

---

## 🔥 Firebase Setup

1. Create project at [Firebase Console](https://console.firebase.google.com)
2. Enable Cloud Messaging
3. Download `google-services.json` → place in `mobile/`
4. Download `GoogleService-Info.plist` → place in `mobile/`
5. Download service account JSON → place in `backend/firebase-credentials.json`
6. Set `FIREBASE_CREDENTIALS_PATH=firebase-credentials.json` in `backend/.env`

---

## 🗺️ Google Maps Setup

1. Enable Maps SDK in [Google Cloud Console](https://console.cloud.google.com)
2. Create API key
3. Set `GOOGLE_MAPS_API_KEY=YOUR_KEY` in `.env`

---

## 🗄️ Database Schema

```sql
users           (id, name, email, phone, password_hash, role, latitude, longitude, fcm_token, ...)
ngos            (id, user_id, name, verification_status, latitude, longitude, ...)
donations       (id, user_id, ngo_id, resource_type, quantity, status, proof_images, tx_hash, ...)
requests        (id, ngo_id, resource_needed, urgency, is_emergency, ...)
notifications   (id, user_id, type, title, message, is_read, ...)
blockchain_records (id, donation_id, transaction_hash, block_number, ...)
```

---

## 🏗️ Build for Production

### Android APK
```bash
cd mobile
npx eas build --platform android --profile preview
```

### iOS IPA
```bash
cd mobile
npx eas build --platform ios --profile preview
```

---

## 🛡️ Security Features

- ✅ JWT Authentication (access + refresh tokens)
- ✅ Password hashing (bcrypt)
- ✅ OTP verification (time-based)
- ✅ Role-Based Access Control (USER / NGO / ADMIN)
- ✅ API Rate Limiting (slowapi)
- ✅ Secure file uploads (type + size validation)
- ✅ Blockchain immutability for donation records

---

## 🧑‍💻 Tech Stack

| Layer | Technology |
|-------|-----------|
| Mobile | React Native (Expo 51) |
| State | Redux Toolkit |
| Backend | FastAPI + Python 3.11 |
| Database | PostgreSQL 15 |
| ORM | SQLAlchemy 2.0 |
| Blockchain | Solidity 0.8.20 + Hardhat |
| Web3 | Web3.py 6.x |
| Notifications | Firebase FCM |
| Maps | Google Maps SDK |
| Real-time | WebSockets |
| Deployment | Docker + Docker Compose |

---

## 📞 Support

Built with ❤️ by **CharityChain AI Team**

> *Smart Donations. Real Impact. Powered by AI & Blockchain.*
