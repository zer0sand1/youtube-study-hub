from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import models, crud
from database import engine, SessionLocal
from config import settings
import httpx
from sqlalchemy.orm import Session
from authlib.integrations.starlette_client import OAuth
from jose import jwt
from datetime import datetime, timedelta, timezone


models.Base.metadata.create_all(bind=engine)


# --- Configuration ---


class AuthRequest(BaseModel):
    code: str


app = FastAPI()


origins = ["http://localhost:5173"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Dependency for getting DB session ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# --- OAuth Setup ---
oauth = OAuth()
oauth.register(
    name="google",
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_id=settings.google_client_id,
    client_secret=settings.google_client_secret,
    client_kwargs={"scope": "openid email profile"},
)


# --- JWT Creation ---
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=1440)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm
    )
    return encoded_jwt


# --- API Endpoints ---
@app.get("/")
def read_root():
    return {"Hello": "Backend"}


@app.get("/api/message")
def message():
    return {"message": "Hello from the FastAPI backend!"}


@app.post("/api/auth/google")
async def auth_google(
    auth_request: AuthRequest, request: Request, db: Session = Depends(get_db)
):
    # Exchange the authorization code for tokens
    try:
        token_endpoint = "https://oauth2.googleapis.com/token"

        async with httpx.AsyncClient() as client:
            response = await client.post(
                token_endpoint,
                data={
                    "code": auth_request.code,
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "redirect_uri": "http://localhost:5173",
                    "grant_type": "authorization_code",
                },
            )

            if response.status_code != 200:
                raise HTTPException(
                    status_code=400, detail="Failed to exchange code for token"
                )

            token_data = response.json()

        # Get user info
        async with httpx.AsyncClient() as client:
            userinfo_response = await client.get(
                "https://www.googleapis.com/oauth2/v2/userinfo",
                headers={"Authorization": f"Bearer {token_data['access_token']}"},
            )

            if userinfo_response.status_code != 200:
                raise HTTPException(status_code=400, detail="Could not fetch user info")

            user_info = userinfo_response.json()

        # Rest of your code remains the same
        db_user = crud.get_user_by_email(db, email=user_info["email"])
        if not db_user:
            db_user = crud.create_user(
                db=db,
                email=user_info["email"],
                full_name=user_info["name"],
                picture_url=user_info["picture"],
            )

        access_token = create_access_token(
            data={"sub": db_user.email, "user_id": db_user.id}
        )

        return {"access_token": access_token, "token_type": "bearer"}

    except Exception as e:
        print(f"Error during OAuth: {e}")
        raise HTTPException(status_code=400, detail=f"Authentication failed: {str(e)}")
