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


def get_or_create_folder(db: Session, folder_name: str, user_id: int):
    folder = (
        db.query(models.Folder)
        .filter(models.Folder.name == folder_name, models.Folder.user_id == user_id)
        .first()
    )
    if not folder:
        folder = models.Folder(name=folder_name, user_id=user_id)
        db.add(folder)
        db.commit()
        db.refresh(folder)
    return folder


def get_or_create_tags(db: Session, tag_name: list[str]):
    tags = []
    for name in tag_name:
        tag = db.query(models.Tag).filter(models.Tag.name == name).first()
        if not tag:
            tag = models.Tag(name=name)
            db.add(tag)
            db.commit()
            db.refresh(tag)
        tags.append(tag)
    return tags


def create_video(
    db: Session, video_data: dict, user_id: int, tags: list, folder_id: int
):
    db_video = models.Video(
        youtube_id=video_data["url"].split("v=")[-1],
        title="Temporary Title",
        thumbnail_url="https://via.placeholder.com/150",
        user_id=user_id,
        folder_id=folder_id,
    )
    db_video.tags.extend(tags)
    db.add(db_video)
    db.commit()
    db.refresh(db_video)
    return db_video
