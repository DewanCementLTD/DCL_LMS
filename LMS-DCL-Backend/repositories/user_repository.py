from core.database import get_connection
from datetime import datetime


# ===============================
# AUTH
# ===============================

def authenticate_user(username: str, password: str) -> dict | None:
    """Authenticate via EMPLOYEE table only (plain-text USER_PASWD).
    Matches by MOBILE_NO, CARD_NO, or EMP_NO."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        u = str(username).strip()
        u_w = ('0' + u) if not u.startswith('0') else u

        cur.execute("""
            SELECT TO_CHAR(CARD_NO), USER_PASWD, EMP_NAME, MOBILE_NO
            FROM EMPLOYEE
            WHERE MOBILE_NO IN (:m1, :m2)
               OR TO_CHAR(CARD_NO) = :m3
               OR EMP_NO = :m4
        """, {"m1": u, "m2": u_w, "m3": u, "m4": u})
        row = cur.fetchone()
        if not row:
            print(f"[AUTH] No user found for '{username}'")
            return None

        card_no      = str(row[0]) if row[0] else u
        stored_paswd = (row[1] or "").strip()
        emp_name     = str(row[2] or "").strip()
        mobile_no    = str(row[3] or "").strip()

        if stored_paswd and stored_paswd != password.strip():
            print(f"[AUTH] Password mismatch for '{username}'")
            return None

        print(f"[AUTH] Login OK: card_no={card_no}, emp_name={emp_name}")
        return {
            "card_no": card_no,
            "emp_name": emp_name,
            "hr_admin": "N",
            "empcode": "",
            "mobile_no": mobile_no or u,
        }
    except Exception as e:
        print(f"[AUTH] EMPLOYEE query failed: {e}")
        return None
    finally:
        cur.close()
        conn.close()


# ===============================
# DASHBOARD
# ===============================

def get_dashboard(card_no: str):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT
                emp_pk, TO_CHAR(card_no), emp_no, emp_name,
                TO_CHAR(date_of_join, 'YYYY-MM-DD'), nic_no,
                designation, department, compc, brnch, hod1
            FROM EMPLOYEE
            WHERE TO_CHAR(card_no) = :c OR emp_no = :c2
        """, {"c": card_no, "c2": card_no})
        row = cursor.fetchone()
        if not row:
            return None
        cols = ["emp_pk", "card_no", "emp_no", "emp_name", "date_of_join",
                "nic_no", "designation", "department", "compc", "branch", "hod"]
        result = dict(zip(cols, row))
        result["card_no"] = str(result["card_no"]) if result["card_no"] else card_no

        result["compcnm"] = _safe_lookup(cursor,
            "SELECT MAX(DESCR) FROM COMPANY_INFO WHERE COMPC = :v", result.get("compc"))
        result["brnchnm"] = _safe_lookup(cursor,
            "SELECT MAX(DESCR) FROM COM_LOCATION WHERE LCODE = :v", result.get("branch"))
        result["hod_nm"]  = _safe_lookup(cursor,
            "SELECT MAX(NAME) FROM HR_EMP_MASTER WHERE EMPCODE = TO_CHAR(:v)", result.get("hod"))

        try:
            cursor.execute("SELECT SUM(balance) FROM ALL_LEAVE_BAL_V WHERE card_no = :c",
                           {"c": card_no})
            r = cursor.fetchone()
            result["balance"] = float(r[0]) if r and r[0] else None
        except Exception as e:
            print(f"[DASHBOARD] balance lookup failed: {e}")
            result["balance"] = None

        return result
    finally:
        cursor.close()
        conn.close()


def _safe_lookup(cursor, sql, value):
    if value is None:
        return None
    try:
        cursor.execute(sql, {"v": value})
        r = cursor.fetchone()
        return r[0] if r and r[0] else None
    except Exception:
        return None


# ===============================
# USER PROFILE
# ===============================

def get_user_profile(card_no: str):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT
                emp_pk, emp_no, emp_name, father_name,
                email_address, address, TO_CHAR(mobile_no) AS mobile_str,
                NULL AS gender, date_of_birth, date_of_join,
                department, designation, nic_no, nic_exp_date,
                eobi_no, uic_card_no, salary, type,
                TO_CHAR(card_no) AS card_no, compc, brnch, hod1, hod2,
                NULL AS emp_code, active AS emp_status
            FROM EMPLOYEE
            WHERE TO_CHAR(card_no) = :card
        """, {"card": card_no})
        row = cursor.fetchone()
        if not row:
            return None
        columns = [c[0].lower() for c in cursor.description]
        result = dict(zip(columns, row))
        if 'mobile_str' in result:
            result['mobile_no'] = str(result.pop('mobile_str') or '')
        for key in ('date_of_birth', 'date_of_join', 'nic_exp_date'):
            if result.get(key) and hasattr(result[key], 'strftime'):
                result[key] = result[key].strftime('%Y-%m-%d')
        result["compcnm"] = _safe_lookup(cursor,
            "SELECT MAX(DESCR) FROM COMPANY_INFO WHERE COMPC = :v", result.get("compc"))
        result["brnchnm"] = _safe_lookup(cursor,
            "SELECT MAX(DESCR) FROM COM_LOCATION WHERE LCODE = :v", result.get("brnch"))
        result["hod1nm"]  = _safe_lookup(cursor,
            "SELECT MAX(NAME) FROM HR_EMP_MASTER WHERE EMPCODE = TO_CHAR(:v)", result.get("hod1"))
        result["hod2nm"]  = _safe_lookup(cursor,
            "SELECT MAX(NAME) FROM HR_EMP_MASTER WHERE EMPCODE = TO_CHAR(:v)", result.get("hod2"))
        return result
    finally:
        cursor.close()
        conn.close()


# ===============================
# LEAVE
# ===============================

def get_leave_balances(card_no: str):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT leave_type, leave_desc, balance
            FROM ALL_LEAVE_BAL_V WHERE card_no = :card
        """, {"card": card_no})
        rows = cursor.fetchall()
        return [{"leave_type": r[0], "leave_desc": r[1], "balance": r[2]} for r in rows]
    finally:
        cursor.close()
        conn.close()


def get_leave_status(card_no: str):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT ENTRY_DATE, LEAVE_TYPE_FK, LEAVE_DATE_FROM,
                   LEAVE_DATE_TO, APPROVAL_STATUS
            FROM LEAVE_APPLICATION WHERE EMP_FK = :card
            ORDER BY ENTRY_DATE DESC
        """, {"card": card_no})
        rows = cursor.fetchall()
        columns = [col[0].lower() for col in cursor.description]
        result = [dict(zip(columns, r)) for r in rows]
        for row in result:
            for key in ('leave_date_from', 'leave_date_to', 'entry_date'):
                if row.get(key) and hasattr(row[key], 'strftime'):
                    row[key] = row[key].strftime('%Y-%m-%d')
        return result
    finally:
        cursor.close()
        conn.close()


def apply_leave(card_no, leave_type_id, from_date, to_date, reason, compc, brnch, emp_name):
    conn = get_connection()
    cursor = conn.cursor()
    d1 = datetime.strptime(from_date, "%Y-%m-%d")
    d2 = datetime.strptime(to_date, "%Y-%m-%d")
    leave_days = (d2 - d1).days + 1
    try:
        cursor.execute("""
            SELECT balance FROM ALL_LEAVE_BAL_V
            WHERE card_no = :card AND leave_type = :lt
        """, {"card": card_no, "lt": leave_type_id})
        bal_row = cursor.fetchone()
        current_balance = float(bal_row[0]) if bal_row else 0
        if current_balance <= 0:
            return {"status": "error", "message": "No remaining balance for this leave type."}
        if leave_days > current_balance:
            return {"status": "error",
                    "message": f"Insufficient balance. Available: {current_balance}, Requested: {leave_days}"}
    except Exception as e:
        print(f"[LEAVE] Balance check warning: {e}")
    try:
        cursor.execute("""
            INSERT INTO LEAVE_APPLICATION (
                LEAVE_DATE_FROM, LEAVE_DATE_TO, LEAVE_DAYS, EMP_FK,
                HRS, LEAVE_TYPE_FK, REASON, APPROVAL_STATUS,
                ENTRY_DATE, ENTRY_BY, COMPC, BRNCH
            ) VALUES (
                TO_DATE(:from_date,'YYYY-MM-DD'), TO_DATE(:to_date,'YYYY-MM-DD'),
                :leave_days, :emp_fk, 0, :leave_type_id, :reason,
                'PENDING', SYSDATE, :emp_name, :compc, :brnch
            )
        """, {"from_date": from_date, "to_date": to_date, "leave_days": leave_days,
              "emp_fk": card_no, "leave_type_id": leave_type_id, "reason": reason,
              "emp_name": emp_name, "compc": compc, "brnch": brnch})
        conn.commit()
        return {"status": "success"}
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": str(e)}
    finally:
        cursor.close()
        conn.close()


def update_password(card_no: str, new_hash: str):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE EMPLOYEE SET USER_PASWD = :hash WHERE TO_CHAR(card_no) = :card
        """, {"hash": new_hash, "card": card_no})
        conn.commit()
        return {"status": "success", "message": "Password updated"}
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": str(e)}
    finally:
        cursor.close()
        conn.close()


# Keep aliases used by other modules
def get_user_by_login(login: str):
    return get_user_by_phone(login)

def get_user_by_phone(phone: str):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        u = str(phone).strip()
        u_w = ('0' + u) if not u.startswith('0') else u
        cursor.execute("""
            SELECT TO_CHAR(CARD_NO), USER_PASWD, EMP_NAME, NVL(HR_EMP_FLAG,'N'), NULL AS empcode
            FROM EMPLOYEE
            WHERE MOBILE_NO IN (:m1, :m2)
               OR TO_CHAR(CARD_NO) = :m3 OR EMP_NO = :m4
        """, {"m1": u, "m2": u_w, "m3": u, "m4": u})
        row = cursor.fetchone()
        if row:
            return {"card_no": str(row[0]) if row[0] else phone,
                    "user_paswd": row[1], "emp_name": row[2] or "",
                    "hr_admin": "N",
                    "empcode": ""}
        return None
    finally:
        cursor.close()
        conn.close()

def lookup_by_phone(phone: str):
    result = get_user_by_phone(phone)
    if result:
        return {"card_no": result["card_no"], "emp_name": result.get("emp_name",""),
                "empcode": result.get("empcode","")}
    return None

def get_user_rights(*_) -> dict:
    return {"usrid": None, "allowed_companies": [], "allowed_branches": [],
            "company_list": [], "branch_list": []}
