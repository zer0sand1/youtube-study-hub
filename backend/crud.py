from sqlalchemy.orm import Session
import models


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def create_user(db: Session, email: str, full_name: str, picture_url: str = None):
    db_user = models.User(email=email, full_name=full_name, picture_url=picture_url)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
