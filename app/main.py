import json
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.database import init_db, get_connection
from app.schemas import (
    RegisterRequest,
    AdminCreateUserRequest,
    LoginRequest,
    TokenResponse,
    UserResponse,
    UrlCheckRequest,
    UrlCheckResponse,
    UrlHistoryItem,
    AdminUrlHistoryItem,
)
from app.auth import (
    is_valid_email,
    is_strong_password,
    is_valid_role,
    hash_password,
    verify_password,
    create_access_token,
    get_user_by_email,
    get_current_user,
    require_admin,
)
from app.url_checker import calculate_url_risk


app = FastAPI(
    title="TSAC URL Risk Checker API",
    description="Aplicatie pentru testarea autentificarii, autorizarii si verificarii URL-urilor suspecte.",
    version="1.1.0",
)


app.mount("/static", StaticFiles(directory="frontend"), name="static")


@app.on_event("startup")
def startup_event():
    init_db()


@app.get("/")
def root():
    return FileResponse("frontend/index.html")


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "tsac-url-auth-project",
        "version": "1.1.0"
    }


@app.post("/auth/register", response_model=UserResponse)
def register_user(request: RegisterRequest):
    email = request.email.strip().lower()
    password = request.password
    role = "user"

    if not is_valid_email(email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid email format",
        )

    if not is_strong_password(password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password is too weak",
        )

    existing_user = get_user_by_email(email)

    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists",
        )

    password_hash = hash_password(password)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO users (email, password_hash, role)
        VALUES (?, ?, ?)
        """,
        (email, password_hash, role),
    )

    conn.commit()
    user_id = cursor.lastrowid
    conn.close()

    return {
        "id": user_id,
        "email": email,
        "role": role,
    }


@app.post("/auth/login", response_model=TokenResponse)
def login_user(request: LoginRequest):
    email = request.email.strip().lower()
    password = request.password

    user = get_user_by_email(email)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if not verify_password(password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    token = create_access_token(
        data={
            "sub": str(user["id"]),
            "email": user["email"],
            "role": user["role"],
        }
    )

    return {
        "access_token": token,
        "token_type": "bearer",
    }


@app.get("/users/me", response_model=UserResponse)
def get_my_profile(current_user=Depends(get_current_user)):
    return {
        "id": current_user["id"],
        "email": current_user["email"],
        "role": current_user["role"],
    }


@app.get("/admin/users")
def list_users(current_user=Depends(require_admin)):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id, email, role FROM users ORDER BY id ASC")
    users = cursor.fetchall()

    conn.close()

    return [
        {
            "id": user["id"],
            "email": user["email"],
            "role": user["role"],
        }
        for user in users
    ]


@app.post("/admin/users", response_model=UserResponse)
def admin_create_user(
    request: AdminCreateUserRequest,
    current_user=Depends(require_admin),
):
    email = request.email.strip().lower()
    password = request.password
    role = request.role.strip().lower()

    if not is_valid_email(email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid email format",
        )

    if not is_strong_password(password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password is too weak",
        )

    if not is_valid_role(role):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid role",
        )

    existing_user = get_user_by_email(email)

    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists",
        )

    password_hash = hash_password(password)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO users (email, password_hash, role)
        VALUES (?, ?, ?)
        """,
        (email, password_hash, role),
    )

    conn.commit()
    user_id = cursor.lastrowid
    conn.close()

    return {
        "id": user_id,
        "email": email,
        "role": role,
    }


@app.post("/url/check", response_model=UrlCheckResponse)
def check_url(
    request: UrlCheckRequest,
    current_user=Depends(get_current_user),
):
    url = request.url.strip()
    result = calculate_url_risk(url)
    normalized_url = result["normalized_url"]

    created_at = datetime.now(timezone.utc).isoformat()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO url_checks (user_id, url, score, classification, reasons, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            current_user["id"],
            normalized_url,
            result["score"],
            result["classification"],
            json.dumps(result["reasons"]),
            created_at,
        ),
    )

    conn.commit()
    conn.close()

    return {
        "url": normalized_url,
        "score": result["score"],
        "classification": result["classification"],
        "reasons": result["reasons"],
    }


@app.get("/url/history", response_model=list[UrlHistoryItem])
def get_my_url_history(current_user=Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, url, score, classification, reasons, created_at
        FROM url_checks
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        (current_user["id"],),
    )

    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "id": row["id"],
            "url": row["url"],
            "score": row["score"],
            "classification": row["classification"],
            "reasons": json.loads(row["reasons"]),
            "created_at": row["created_at"],
        }
        for row in rows
    ]


@app.get("/admin/url-checks", response_model=list[AdminUrlHistoryItem])
def get_all_url_checks(current_user=Depends(require_admin)):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT 
            url_checks.id,
            url_checks.user_id,
            users.email AS user_email,
            url_checks.url,
            url_checks.score,
            url_checks.classification,
            url_checks.reasons,
            url_checks.created_at
        FROM url_checks
        INNER JOIN users ON users.id = url_checks.user_id
        ORDER BY url_checks.id DESC
        """
    )

    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "id": row["id"],
            "user_id": row["user_id"],
            "user_email": row["user_email"],
            "url": row["url"],
            "score": row["score"],
            "classification": row["classification"],
            "reasons": json.loads(row["reasons"]),
            "created_at": row["created_at"],
        }
        for row in rows
    ]