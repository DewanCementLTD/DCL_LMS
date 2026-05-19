from core.database import get_connection
from datetime import datetime


def insert_upload_record(
    empcode: str,
    mobile_no: str,
    screenshot_filename: str,
    latitude: str = None,
    longitude: str = None,
    location_name: str = None,
    attendance_type: str = None,
    accuracy: str = None,
    address: str = None,
    formatted_address: str = None,
    device_type: str = None,
    client_ip: str = None,
    device_info: str = None,
    timestamp_str: str = None,
    device_id: str = None,
    device_model: str = None,
    app_version: str = None,
) -> int:
    """Insert a new record into IMG_UPLOAD_TRACKING. Returns the new TID."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        # Safe TID generation using MAX+1
        cur.execute("SELECT NVL(MAX(TID), 0) + 1 FROM IMG_UPLOAD_TRACKING")
        tid = cur.fetchone()[0]

        # Convert mobile_no to NUMBER — strip non-digits and take last 10
        mobile_num = None
        if mobile_no:
            digits = ''.join(filter(str.isdigit, str(mobile_no)))
            if digits:
                try:
                    mobile_num = int(digits[-15:])  # Oracle NUMBER, take at most 15 digits
                except ValueError:
                    mobile_num = 0
        if mobile_num is None:
            mobile_num = 0

        cur.execute("""
            INSERT INTO IMG_UPLOAD_TRACKING (
                TID, EMPCODE, LONGITUDE, LATITUDE, UPLOAD_DATE,
                SCREENSHOT_FILENAME, DEVICE_TYPE, CLIENT_IP, DEVICE_INFO,
                LOCATION_NAME, ATTENDANCE_TYPE, ACCURACY, ADDRESS,
                FORMATTED_ADDRESS, TIMESTAMP, DEVICE_ID, DEVICE_MODEL,
                APP_VERSION, MOBILE_NO
            ) VALUES (
                :tid, :empcode, :longitude, :latitude, SYSDATE,
                :screenshot_filename, :device_type, :client_ip, :device_info,
                :location_name, :attendance_type, :accuracy, :address,
                :formatted_address, :timestamp_str, :device_id, :device_model,
                :app_version, :mobile_no
            )
        """, {
            "tid": tid,
            "empcode": empcode[:30] if empcode else "",
            "longitude": (longitude or "")[:50],
            "latitude": (latitude or "")[:50],
            "screenshot_filename": (screenshot_filename or "")[:255],
            "device_type": (device_type or "")[:50],
            "client_ip": (client_ip or "")[:50],
            "device_info": (device_info or "")[:400],
            "location_name": (location_name or "")[:400],
            "attendance_type": (attendance_type or "")[:100],
            "accuracy": (accuracy or "")[:100],
            "address": (address or "")[:100],
            "formatted_address": (formatted_address or "")[:400],
            "timestamp_str": (timestamp_str or datetime.utcnow().isoformat())[:400],
            "device_id": (device_id or "")[:400],
            "device_model": (device_model or "")[:400],
            "app_version": (app_version or "1.0.0")[:400],
            "mobile_no": mobile_num,
        })
        conn.commit()
        return int(tid)
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def get_uploads_by_empcode(empcode: str, limit: int = 50) -> list[dict]:
    """Fetch recent uploads for an employee."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT * FROM (
                SELECT TID, EMPCODE, ATTENDANCE_TYPE, SCREENSHOT_FILENAME,
                       LATITUDE, LONGITUDE, LOCATION_NAME, FORMATTED_ADDRESS,
                       TO_CHAR(UPLOAD_DATE, 'YYYY-MM-DD') AS UPLOAD_DATE,
                       TO_CHAR(UPLOAD_TIME, 'YYYY-MM-DD HH24:MI:SS') AS UPLOAD_TIME,
                       DEVICE_TYPE, DEVICE_MODEL, CLIENT_IP, APP_VERSION
                FROM IMG_UPLOAD_TRACKING
                WHERE EMPCODE = :ec
                ORDER BY TID DESC
            ) WHERE ROWNUM <= :lim
        """, {"ec": empcode, "lim": limit})
        cols = [c[0].lower() for c in cur.description]
        rows = cur.fetchall()
        return [dict(zip(cols, r)) for r in rows]
    finally:
        cur.close()
        conn.close()


def get_all_uploads(limit: int = 100) -> list[dict]:
    """Fetch recent uploads across all employees (HR admin)."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT * FROM (
                SELECT TID, EMPCODE, ATTENDANCE_TYPE, SCREENSHOT_FILENAME,
                       LATITUDE, LONGITUDE, LOCATION_NAME, FORMATTED_ADDRESS,
                       TO_CHAR(UPLOAD_DATE, 'YYYY-MM-DD') AS UPLOAD_DATE,
                       TO_CHAR(UPLOAD_TIME, 'YYYY-MM-DD HH24:MI:SS') AS UPLOAD_TIME,
                       DEVICE_TYPE, DEVICE_MODEL, CLIENT_IP, APP_VERSION
                FROM IMG_UPLOAD_TRACKING
                ORDER BY TID DESC
            ) WHERE ROWNUM <= :lim
        """, {"lim": limit})
        cols = [c[0].lower() for c in cur.description]
        rows = cur.fetchall()
        return [dict(zip(cols, r)) for r in rows]
    finally:
        cur.close()
        conn.close()
