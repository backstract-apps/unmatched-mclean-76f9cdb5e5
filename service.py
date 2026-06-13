from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJ2aWthc2hzaDE1OUBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJlYTBmMWUyYWE2YjY0OWUxOTVhMGM1ZGMyMjlkNzIwMSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJWaWthc2hTaGFybWEiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODE5MzA5MTcsICJleHBpcnlfdGltZSI6IDE3ODE5MzA5MTd9cZrb4yMnL35U_2nKm6uxgdRQ0qd86baLQ6wdSGuBR2VzwnMd7z74CX1dengELlwxyGuqsmsOoB3p36mU9VFcDw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_07dcae49dedc4724a20bf21c83a4c30c",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """KHGvDQ7IrVYbNzUFqT6EILoaK6UJO92dLyGwIvi5fOk="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_admin_actions(
    request: Request,
    db: Session,
):

    query = db.query(models.AdminActions)

    admin_actions_all = query.all()
    admin_actions_all = (
        [new_data.to_dict() for new_data in admin_actions_all]
        if admin_actions_all
        else admin_actions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_actions_all": admin_actions_all},
    }
    return res


async def get_admin_actions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminActions)
    query = query.filter(and_(models.AdminActions.id == id))

    admin_actions_one = query.first()

    admin_actions_one = (
        (
            admin_actions_one.to_dict()
            if hasattr(admin_actions_one, "to_dict")
            else vars(admin_actions_one)
        )
        if admin_actions_one
        else admin_actions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_actions_one": admin_actions_one},
    }
    return res


async def post_admin_actions(
    request: Request,
    db: Session,
    raw_data: schemas.PostAdminActions,
):
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    target_user_id: Union[int, float] = raw_data.target_user_id
    action_type: str = raw_data.action_type
    notes: str = raw_data.notes
    related_booking_id: Union[int, float] = raw_data.related_booking_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "action_type": action_type,
        "admin_user_id": admin_user_id,
        "created_at_dt": created_at_dt,
        "target_user_id": target_user_id,
        "related_booking_id": related_booking_id,
    }
    new_admin_actions = models.AdminActions(**record_to_be_added)
    db.add(new_admin_actions)
    db.commit()
    db.refresh(new_admin_actions)
    admin_actions_inserted_record = new_admin_actions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_actions_inserted_record": admin_actions_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    city: str = raw_data.city
    skills: str = raw_data.skills
    daily_wage: float = raw_data.daily_wage
    availability_status: str = raw_data.availability_status
    profile_photo: str = raw_data.profile_photo
    id_proof_url: str = raw_data.id_proof_url
    years_experience: Union[int, float] = raw_data.years_experience
    average_rating: float = raw_data.average_rating
    total_jobs_completed: Union[int, float] = raw_data.total_jobs_completed
    language_preference: str = raw_data.language_preference
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    role: str = raw_data.role
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "name": name,
            "role": role,
            "phone": phone,
            "skills": skills,
            "user_id": user_id,
            "latitude": latitude,
            "longitude": longitude,
            "daily_wage": daily_wage,
            "id_proof_url": id_proof_url,
            "profile_photo": profile_photo,
            "updated_at_dt": updated_at_dt,
            "average_rating": average_rating,
            "years_experience": years_experience,
            "availability_status": availability_status,
            "language_preference": language_preference,
            "total_jobs_completed": total_jobs_completed,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def put_admin_actions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAdminActionsId,
):
    id: str = raw_data.id
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    target_user_id: Union[int, float] = raw_data.target_user_id
    action_type: str = raw_data.action_type
    notes: str = raw_data.notes
    related_booking_id: Union[int, float] = raw_data.related_booking_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AdminActions)
    query = query.filter(and_(models.AdminActions.id == id))
    admin_actions_edited_record = query.first()

    if admin_actions_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "action_type": action_type,
            "admin_user_id": admin_user_id,
            "created_at_dt": created_at_dt,
            "target_user_id": target_user_id,
            "related_booking_id": related_booking_id,
        }.items():
            setattr(admin_actions_edited_record, key, value)

        db.commit()

        db.refresh(admin_actions_edited_record)

        admin_actions_edited_record = (
            admin_actions_edited_record.to_dict()
            if hasattr(admin_actions_edited_record, "to_dict")
            else vars(admin_actions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_actions_edited_record": admin_actions_edited_record},
    }
    return res


async def delete_admin_actions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminActions)
    query = query.filter(and_(models.AdminActions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        admin_actions_deleted = record_to_delete.to_dict()
    else:
        admin_actions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_actions_deleted": admin_actions_deleted},
    }
    return res


async def get_worker_photos(
    request: Request,
    db: Session,
):

    query = db.query(models.WorkerPhotos)

    worker_photos_all = query.all()
    worker_photos_all = (
        [new_data.to_dict() for new_data in worker_photos_all]
        if worker_photos_all
        else worker_photos_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"worker_photos_all": worker_photos_all},
    }
    return res


async def get_worker_photos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorkerPhotos)
    query = query.filter(and_(models.WorkerPhotos.id == id))

    worker_photos_one = query.first()

    worker_photos_one = (
        (
            worker_photos_one.to_dict()
            if hasattr(worker_photos_one, "to_dict")
            else vars(worker_photos_one)
        )
        if worker_photos_one
        else worker_photos_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"worker_photos_one": worker_photos_one},
    }
    return res


async def get_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.Messages)

    messages_all = query.all()
    messages_all = (
        [new_data.to_dict() for new_data in messages_all]
        if messages_all
        else messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_all": messages_all},
    }
    return res


async def post_worker_photos(
    request: Request,
    db: Session,
    raw_data: schemas.PostWorkerPhotos,
):
    profile_id: Union[int, float] = raw_data.profile_id
    photo_url: str = raw_data.photo_url
    caption: str = raw_data.caption
    uploaded_at_dt: str = convert_to_datetime(raw_data.uploaded_at_dt)

    record_to_be_added = {
        "caption": caption,
        "photo_url": photo_url,
        "profile_id": profile_id,
        "uploaded_at_dt": uploaded_at_dt,
    }
    new_worker_photos = models.WorkerPhotos(**record_to_be_added)
    db.add(new_worker_photos)
    db.commit()
    db.refresh(new_worker_photos)
    worker_photos_inserted_record = new_worker_photos.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"worker_photos_inserted_record": worker_photos_inserted_record},
    }
    return res


async def put_worker_photos_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWorkerPhotosId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    photo_url: str = raw_data.photo_url
    caption: str = raw_data.caption
    uploaded_at_dt: str = convert_to_datetime(raw_data.uploaded_at_dt)

    query = db.query(models.WorkerPhotos)
    query = query.filter(and_(models.WorkerPhotos.id == id))
    worker_photos_edited_record = query.first()

    if worker_photos_edited_record:
        for key, value in {
            "id": id,
            "caption": caption,
            "photo_url": photo_url,
            "profile_id": profile_id,
            "uploaded_at_dt": uploaded_at_dt,
        }.items():
            setattr(worker_photos_edited_record, key, value)

        db.commit()

        db.refresh(worker_photos_edited_record)

        worker_photos_edited_record = (
            worker_photos_edited_record.to_dict()
            if hasattr(worker_photos_edited_record, "to_dict")
            else vars(worker_photos_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"worker_photos_edited_record": worker_photos_edited_record},
    }
    return res


async def delete_worker_photos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorkerPhotos)
    query = query.filter(and_(models.WorkerPhotos.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        worker_photos_deleted = record_to_delete.to_dict()
    else:
        worker_photos_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"worker_photos_deleted": worker_photos_deleted},
    }
    return res


async def get_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    messages_one = query.first()

    messages_one = (
        (
            messages_one.to_dict()
            if hasattr(messages_one, "to_dict")
            else vars(messages_one)
        )
        if messages_one
        else messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_one": messages_one},
    }
    return res


async def post_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostMessages,
):
    booking_id: Union[int, float] = raw_data.booking_id
    sender_user_id: Union[int, float] = raw_data.sender_user_id
    receiver_user_id: Union[int, float] = raw_data.receiver_user_id
    content: str = raw_data.content
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    record_to_be_added = {
        "content": content,
        "is_read": is_read,
        "booking_id": booking_id,
        "sent_at_dt": sent_at_dt,
        "sender_user_id": sender_user_id,
        "receiver_user_id": receiver_user_id,
    }
    new_messages = models.Messages(**record_to_be_added)
    db.add(new_messages)
    db.commit()
    db.refresh(new_messages)
    messages_inserted_record = new_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_inserted_record": messages_inserted_record},
    }
    return res


async def put_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMessagesId,
):
    id: str = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    sender_user_id: Union[int, float] = raw_data.sender_user_id
    receiver_user_id: Union[int, float] = raw_data.receiver_user_id
    content: str = raw_data.content
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))
    messages_edited_record = query.first()

    if messages_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "is_read": is_read,
            "booking_id": booking_id,
            "sent_at_dt": sent_at_dt,
            "sender_user_id": sender_user_id,
            "receiver_user_id": receiver_user_id,
        }.items():
            setattr(messages_edited_record, key, value)

        db.commit()

        db.refresh(messages_edited_record)

        messages_edited_record = (
            messages_edited_record.to_dict()
            if hasattr(messages_edited_record, "to_dict")
            else vars(messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_edited_record": messages_edited_record},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def delete_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        messages_deleted = record_to_delete.to_dict()
    else:
        messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_deleted": messages_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """KHGvDQ7IrVYbNzUFqT6EILoaK6UJO92dLyGwIvi5fOk=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    body: str = raw_data.body
    type: str = raw_data.type
    is_read: Union[int, float] = raw_data.is_read
    related_booking_id: Union[int, float] = raw_data.related_booking_id
    related_job_post_id: Union[int, float] = raw_data.related_job_post_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "body": body,
        "type": type,
        "title": title,
        "is_read": is_read,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "related_booking_id": related_booking_id,
        "related_job_post_id": related_job_post_id,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    body: str = raw_data.body
    type: str = raw_data.type
    is_read: Union[int, float] = raw_data.is_read
    related_booking_id: Union[int, float] = raw_data.related_booking_id
    related_job_post_id: Union[int, float] = raw_data.related_job_post_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "type": type,
            "title": title,
            "is_read": is_read,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "related_booking_id": related_booking_id,
            "related_job_post_id": related_job_post_id,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_ratings(
    request: Request,
    db: Session,
):

    query = db.query(models.Ratings)

    ratings_all = query.all()
    ratings_all = (
        [new_data.to_dict() for new_data in ratings_all] if ratings_all else ratings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ratings_all": ratings_all},
    }
    return res


async def get_ratings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Ratings)
    query = query.filter(and_(models.Ratings.id == id))

    ratings_one = query.first()

    ratings_one = (
        (
            ratings_one.to_dict()
            if hasattr(ratings_one, "to_dict")
            else vars(ratings_one)
        )
        if ratings_one
        else ratings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ratings_one": ratings_one},
    }
    return res


async def post_ratings(
    request: Request,
    db: Session,
    raw_data: schemas.PostRatings,
):
    booking_id: Union[int, float] = raw_data.booking_id
    rater_user_id: Union[int, float] = raw_data.rater_user_id
    ratee_user_id: Union[int, float] = raw_data.ratee_user_id
    stars: Union[int, float] = raw_data.stars
    review: str = raw_data.review
    rater_role: str = raw_data.rater_role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "stars": stars,
        "review": review,
        "booking_id": booking_id,
        "rater_role": rater_role,
        "created_at_dt": created_at_dt,
        "ratee_user_id": ratee_user_id,
        "rater_user_id": rater_user_id,
    }
    new_ratings = models.Ratings(**record_to_be_added)
    db.add(new_ratings)
    db.commit()
    db.refresh(new_ratings)
    ratings_inserted_record = new_ratings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ratings_inserted_record": ratings_inserted_record},
    }
    return res


async def put_ratings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRatingsId,
):
    id: str = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    rater_user_id: Union[int, float] = raw_data.rater_user_id
    ratee_user_id: Union[int, float] = raw_data.ratee_user_id
    stars: Union[int, float] = raw_data.stars
    review: str = raw_data.review
    rater_role: str = raw_data.rater_role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Ratings)
    query = query.filter(and_(models.Ratings.id == id))
    ratings_edited_record = query.first()

    if ratings_edited_record:
        for key, value in {
            "id": id,
            "stars": stars,
            "review": review,
            "booking_id": booking_id,
            "rater_role": rater_role,
            "created_at_dt": created_at_dt,
            "ratee_user_id": ratee_user_id,
            "rater_user_id": rater_user_id,
        }.items():
            setattr(ratings_edited_record, key, value)

        db.commit()

        db.refresh(ratings_edited_record)

        ratings_edited_record = (
            ratings_edited_record.to_dict()
            if hasattr(ratings_edited_record, "to_dict")
            else vars(ratings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ratings_edited_record": ratings_edited_record},
    }
    return res


async def delete_ratings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Ratings)
    query = query.filter(and_(models.Ratings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ratings_deleted = record_to_delete.to_dict()
    else:
        ratings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ratings_deleted": ratings_deleted},
    }
    return res


async def get_job_posts(
    request: Request,
    db: Session,
):

    query = db.query(models.JobPosts)

    job_posts_all = query.all()
    job_posts_all = (
        [new_data.to_dict() for new_data in job_posts_all]
        if job_posts_all
        else job_posts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"job_posts_all": job_posts_all},
    }
    return res


async def get_job_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.JobPosts)
    query = query.filter(and_(models.JobPosts.id == id))

    job_posts_one = query.first()

    job_posts_one = (
        (
            job_posts_one.to_dict()
            if hasattr(job_posts_one, "to_dict")
            else vars(job_posts_one)
        )
        if job_posts_one
        else job_posts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"job_posts_one": job_posts_one},
    }
    return res


async def post_job_posts(
    request: Request,
    db: Session,
    raw_data: schemas.PostJobPosts,
):
    hirer_user_id: Union[int, float] = raw_data.hirer_user_id
    title: str = raw_data.title
    skill_required: str = raw_data.skill_required
    description: str = raw_data.description
    location_address: str = raw_data.location_address
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    job_date: str = convert_to_datetime(raw_data.job_date)
    daily_wage_offered: float = raw_data.daily_wage_offered
    workers_needed: Union[int, float] = raw_data.workers_needed
    status: str = raw_data.status
    is_urgent: Union[int, float] = raw_data.is_urgent
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "job_date": job_date,
        "latitude": latitude,
        "is_urgent": is_urgent,
        "longitude": longitude,
        "description": description,
        "created_at_dt": created_at_dt,
        "hirer_user_id": hirer_user_id,
        "updated_at_dt": updated_at_dt,
        "skill_required": skill_required,
        "workers_needed": workers_needed,
        "location_address": location_address,
        "daily_wage_offered": daily_wage_offered,
    }
    new_job_posts = models.JobPosts(**record_to_be_added)
    db.add(new_job_posts)
    db.commit()
    db.refresh(new_job_posts)
    job_posts_inserted_record = new_job_posts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"job_posts_inserted_record": job_posts_inserted_record},
    }
    return res


async def put_job_posts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutJobPostsId,
):
    id: str = raw_data.id
    hirer_user_id: Union[int, float] = raw_data.hirer_user_id
    title: str = raw_data.title
    skill_required: str = raw_data.skill_required
    description: str = raw_data.description
    location_address: str = raw_data.location_address
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    job_date: str = convert_to_datetime(raw_data.job_date)
    daily_wage_offered: float = raw_data.daily_wage_offered
    workers_needed: Union[int, float] = raw_data.workers_needed
    status: str = raw_data.status
    is_urgent: Union[int, float] = raw_data.is_urgent
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.JobPosts)
    query = query.filter(and_(models.JobPosts.id == id))
    job_posts_edited_record = query.first()

    if job_posts_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "job_date": job_date,
            "latitude": latitude,
            "is_urgent": is_urgent,
            "longitude": longitude,
            "description": description,
            "created_at_dt": created_at_dt,
            "hirer_user_id": hirer_user_id,
            "updated_at_dt": updated_at_dt,
            "skill_required": skill_required,
            "workers_needed": workers_needed,
            "location_address": location_address,
            "daily_wage_offered": daily_wage_offered,
        }.items():
            setattr(job_posts_edited_record, key, value)

        db.commit()

        db.refresh(job_posts_edited_record)

        job_posts_edited_record = (
            job_posts_edited_record.to_dict()
            if hasattr(job_posts_edited_record, "to_dict")
            else vars(job_posts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"job_posts_edited_record": job_posts_edited_record},
    }
    return res


async def delete_job_posts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.JobPosts)
    query = query.filter(and_(models.JobPosts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        job_posts_deleted = record_to_delete.to_dict()
    else:
        job_posts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"job_posts_deleted": job_posts_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def get_bookings(
    request: Request,
    db: Session,
):

    query = db.query(models.Bookings)

    bookings_all = query.all()
    bookings_all = (
        [new_data.to_dict() for new_data in bookings_all]
        if bookings_all
        else bookings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_all": bookings_all},
    }
    return res


async def get_disputes(
    request: Request,
    db: Session,
):

    query = db.query(models.Disputes)

    disputes_all = query.all()
    disputes_all = (
        [new_data.to_dict() for new_data in disputes_all]
        if disputes_all
        else disputes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"disputes_all": disputes_all},
    }
    return res


async def get_disputes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Disputes)
    query = query.filter(and_(models.Disputes.id == id))

    disputes_one = query.first()

    disputes_one = (
        (
            disputes_one.to_dict()
            if hasattr(disputes_one, "to_dict")
            else vars(disputes_one)
        )
        if disputes_one
        else disputes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"disputes_one": disputes_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    city: str = raw_data.city
    skills: str = raw_data.skills
    daily_wage: float = raw_data.daily_wage
    availability_status: str = raw_data.availability_status
    profile_photo: str = raw_data.profile_photo
    id_proof_url: str = raw_data.id_proof_url
    years_experience: Union[int, float] = raw_data.years_experience
    average_rating: float = raw_data.average_rating
    total_jobs_completed: Union[int, float] = raw_data.total_jobs_completed
    language_preference: str = raw_data.language_preference
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    role: str = raw_data.role
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "city": city,
        "name": name,
        "role": role,
        "phone": phone,
        "skills": skills,
        "user_id": user_id,
        "latitude": latitude,
        "longitude": longitude,
        "daily_wage": daily_wage,
        "id_proof_url": id_proof_url,
        "profile_photo": profile_photo,
        "updated_at_dt": updated_at_dt,
        "average_rating": average_rating,
        "years_experience": years_experience,
        "availability_status": availability_status,
        "language_preference": language_preference,
        "total_jobs_completed": total_jobs_completed,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def post_disputes(
    request: Request,
    db: Session,
    raw_data: schemas.PostDisputes,
):
    raised_by_user_id: Union[int, float] = raw_data.raised_by_user_id
    booking_id: Union[int, float] = raw_data.booking_id
    reason: str = raw_data.reason
    status: str = raw_data.status
    resolution_notes: str = raw_data.resolution_notes
    resolved_by_admin_id: Union[int, float] = raw_data.resolved_by_admin_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)

    record_to_be_added = {
        "reason": reason,
        "status": status,
        "booking_id": booking_id,
        "created_at_dt": created_at_dt,
        "resolved_at_dt": resolved_at_dt,
        "resolution_notes": resolution_notes,
        "raised_by_user_id": raised_by_user_id,
        "resolved_by_admin_id": resolved_by_admin_id,
    }
    new_disputes = models.Disputes(**record_to_be_added)
    db.add(new_disputes)
    db.commit()
    db.refresh(new_disputes)
    disputes_inserted_record = new_disputes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"disputes_inserted_record": disputes_inserted_record},
    }
    return res


async def put_disputes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDisputesId,
):
    id: str = raw_data.id
    raised_by_user_id: Union[int, float] = raw_data.raised_by_user_id
    booking_id: Union[int, float] = raw_data.booking_id
    reason: str = raw_data.reason
    status: str = raw_data.status
    resolution_notes: str = raw_data.resolution_notes
    resolved_by_admin_id: Union[int, float] = raw_data.resolved_by_admin_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)

    query = db.query(models.Disputes)
    query = query.filter(and_(models.Disputes.id == id))
    disputes_edited_record = query.first()

    if disputes_edited_record:
        for key, value in {
            "id": id,
            "reason": reason,
            "status": status,
            "booking_id": booking_id,
            "created_at_dt": created_at_dt,
            "resolved_at_dt": resolved_at_dt,
            "resolution_notes": resolution_notes,
            "raised_by_user_id": raised_by_user_id,
            "resolved_by_admin_id": resolved_by_admin_id,
        }.items():
            setattr(disputes_edited_record, key, value)

        db.commit()

        db.refresh(disputes_edited_record)

        disputes_edited_record = (
            disputes_edited_record.to_dict()
            if hasattr(disputes_edited_record, "to_dict")
            else vars(disputes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"disputes_edited_record": disputes_edited_record},
    }
    return res


async def delete_disputes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Disputes)
    query = query.filter(and_(models.Disputes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        disputes_deleted = record_to_delete.to_dict()
    else:
        disputes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"disputes_deleted": disputes_deleted},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """KHGvDQ7IrVYbNzUFqT6EILoaK6UJO92dLyGwIvi5fOk="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))

    bookings_one = query.first()

    bookings_one = (
        (
            bookings_one.to_dict()
            if hasattr(bookings_one, "to_dict")
            else vars(bookings_one)
        )
        if bookings_one
        else bookings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_one": bookings_one},
    }
    return res


async def post_bookings(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookings,
):
    job_post_id: Union[int, float] = raw_data.job_post_id
    worker_user_id: Union[int, float] = raw_data.worker_user_id
    status: str = raw_data.status
    payment_status: str = raw_data.payment_status
    payment_amount: float = raw_data.payment_amount
    payment_logged_at_dt: str = convert_to_datetime(raw_data.payment_logged_at_dt)
    booked_at_dt: str = convert_to_datetime(raw_data.booked_at_dt)
    confirmed_at_dt: str = convert_to_datetime(raw_data.confirmed_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    cancelled_at_dt: str = convert_to_datetime(raw_data.cancelled_at_dt)
    cancellation_reason: str = raw_data.cancellation_reason
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "job_post_id": job_post_id,
        "booked_at_dt": booked_at_dt,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "payment_amount": payment_amount,
        "payment_status": payment_status,
        "worker_user_id": worker_user_id,
        "cancelled_at_dt": cancelled_at_dt,
        "completed_at_dt": completed_at_dt,
        "confirmed_at_dt": confirmed_at_dt,
        "cancellation_reason": cancellation_reason,
        "payment_logged_at_dt": payment_logged_at_dt,
    }
    new_bookings = models.Bookings(**record_to_be_added)
    db.add(new_bookings)
    db.commit()
    db.refresh(new_bookings)
    bookings_inserted_record = new_bookings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_inserted_record": bookings_inserted_record},
    }
    return res


async def put_bookings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookingsId,
):
    id: str = raw_data.id
    job_post_id: Union[int, float] = raw_data.job_post_id
    worker_user_id: Union[int, float] = raw_data.worker_user_id
    status: str = raw_data.status
    payment_status: str = raw_data.payment_status
    payment_amount: float = raw_data.payment_amount
    payment_logged_at_dt: str = convert_to_datetime(raw_data.payment_logged_at_dt)
    booked_at_dt: str = convert_to_datetime(raw_data.booked_at_dt)
    confirmed_at_dt: str = convert_to_datetime(raw_data.confirmed_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    cancelled_at_dt: str = convert_to_datetime(raw_data.cancelled_at_dt)
    cancellation_reason: str = raw_data.cancellation_reason
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))
    bookings_edited_record = query.first()

    if bookings_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "job_post_id": job_post_id,
            "booked_at_dt": booked_at_dt,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "payment_amount": payment_amount,
            "payment_status": payment_status,
            "worker_user_id": worker_user_id,
            "cancelled_at_dt": cancelled_at_dt,
            "completed_at_dt": completed_at_dt,
            "confirmed_at_dt": confirmed_at_dt,
            "cancellation_reason": cancellation_reason,
            "payment_logged_at_dt": payment_logged_at_dt,
        }.items():
            setattr(bookings_edited_record, key, value)

        db.commit()

        db.refresh(bookings_edited_record)

        bookings_edited_record = (
            bookings_edited_record.to_dict()
            if hasattr(bookings_edited_record, "to_dict")
            else vars(bookings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_edited_record": bookings_edited_record},
    }
    return res


async def delete_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bookings_deleted = record_to_delete.to_dict()
    else:
        bookings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_deleted": bookings_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
