from fastapi import HTTPException
from core.database import get_connection


_DEFAULT = {
    "emp_name": "",
    "face_registered": "N",
    "hr_admin": "N",
    "empcode": "",
}


def get_employee_flags(card_no: str) -> dict:
    """Fetch emp_name and face_registered for a given card_no (DCL database).

    DCL EMPLOYEE table has no EMPCODE — HR_EMP_MASTER is joined via ATDTCARD#.
    HR admin is always 'N' as DCL database has no HR_ADMIN flag.
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        try:
            cursor.execute("""
                SELECT e.EMP_NAME,
                       NVL(h.EMPCODE, '') AS empcode
                FROM EMPLOYEE e
                LEFT JOIN HR_EMP_MASTER h ON TO_CHAR(e.CARD_NO) = TO_CHAR(h."ATDTCARD#")
                WHERE TO_CHAR(e.CARD_NO) = :card
            """, {"card": card_no})
            row = cursor.fetchone()
            if row:
                return {
                    "emp_name": row[0] or "",
                    "face_registered": "N",
                    "hr_admin": "N",
                    "empcode": row[1] or "",
                }
        except Exception as e1:
            print(f"[get_employee_flags] join failed: {e1}")

        # Fallback: EMPLOYEE only
        cursor2 = conn.cursor()
        try:
            cursor2.execute("""
                SELECT EMP_NAME
                FROM EMPLOYEE
                WHERE TO_CHAR(CARD_NO) = :card
            """, {"card": card_no})
            row = cursor2.fetchone()
            if not row:
                return dict(_DEFAULT)
            return {
                "emp_name": row[0] or "",
                "face_registered": "N",
                "hr_admin": "N",
                "empcode": "",
            }
        finally:
            cursor2.close()

    finally:
        cursor.close()
        conn.close()


def require_hr_admin(card_no: str):
    """Raise 403 — DCL database has no HR admin concept yet."""
    raise HTTPException(status_code=403, detail="HR admin access not configured for this backend")
