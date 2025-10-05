from fastapi import FastAPI, HTTPException, Depends, Request, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import models
from fastapi.security import OAuth2PasswordBearer
import crud, schemas
from database import engine, SessionLocal
from config import settings
import httpx
from sqlalchemy.orm import Session
from authlib.integrations.starlette_client import OAuth
from jose import jwt, JWTError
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


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


async def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm]
        )
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = crud.get_user_by_email(db, email=email)

    if user is None:
        raise credentials_exception

    return user


@app.post("/api/videos", status_code=status.HTTP_201_CREATED)
def save_video(
    video: schemas.VideoCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    # 1. Get or create the folder
    folder = crud.get_or_create_folder(
        db, folder_name=video.folder_name, user_id=current_user.id
    )

    # 2. Get or create tags
    tags = crud.get_or_create_tags(db, tag_name=video.tags)

    # 3. create the video record

    video_data = {"url": video.url}

    db_video = crud.create_video(
        db,
        video_data=video_data,
        user_id=current_user.id,
        folder_id=folder.id,
        tags=tags,
    )

    return {"message": "Video saved successfully!", "video_id": db_video.id}
