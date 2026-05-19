# DCL LMS — Leave & Attendance Management System

Backend services for the **Dewan Cement Limited** Leave Management System (DCL LMS).

## Repository Structure

```
DCL_LMS/
├── LMS-DCL-Backend/      # Main FastAPI backend (attendance, HRMS, leave, auth)
└── LMS-Face-Backend/     # Face-recognition service (InsightFace + FAISS + Oracle)
```

---

## LMS-DCL-Backend

FastAPI backend connecting to the DCL Oracle 11g database.

### Requirements
- Python 3.10
- Oracle Instant Client (for cx_Oracle)

### Setup

```bash
cd LMS-DCL-Backend
pip install -r requirements.txt
copy .env.example .env       # then fill in your DB credentials
python main.py               # starts on port 8001
```

### Environment variables (`.env`)

```
DB_USER=erp_dcl
DB_PASSWORD=your_password
DB_DSN=host:port/service_name
```

### Key endpoints
| Method | Path | Description |
|--------|------|-------------|
| POST | `/auth/login` | Employee login |
| GET | `/attendance/today` | Today's attendance status |
| POST | `/attendance/checkin` | Check in |
| POST | `/attendance/checkout` | Check out |
| GET | `/hr/dashboard` | HR dashboard stats |
| GET | `/hrms/employees` | Employee list |
| GET | `/reference/departments` | Department lookup |

---

## LMS-Face-Backend

Face recognition microservice using InsightFace + FAISS, storing embeddings in Oracle.

### Requirements
- Python 3.10
- Oracle Instant Client
- Pre-built wheels included: `insightface-0.7.3`, `dlib-19.22.99`
- Download `shape_predictor_68_face_landmarks.dat` (95 MB) from dlib.net and place it in this folder

### Setup

```bash
cd LMS-Face-Backend
pip install -r requirements.txt
copy .env.example .env       # fill in ORACLE_DSN
python -m uvicorn api:app --host 0.0.0.0 --port 8002
```

### Environment variables (`.env`)

```
ORACLE_DSN=username/password@host:port/service_name
```

### Endpoints
| Method | Path | Description |
|--------|------|-------------|
| POST | `/face/register` | Register face embeddings |
| POST | `/face/verify` | Verify face match |
| GET | `/face/status/{card_no}` | Check registration status |
| DELETE | `/face/delete/{card_no}` | Remove face registration |
| POST | `/face/identify` | Identify unknown face |

---

## Database

- Oracle 11g at DCL server
- Compatible with cx_Oracle / python-oracledb
- All SQL is Oracle 11g compliant (no `FETCH FIRST` — uses `ROWNUM` subqueries)
