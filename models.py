from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AdminActions(Base):
    __tablename__ = "admin_actions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    admin_user_id = Column(Integer)
    target_user_id = Column(Integer, nullable=True)
    action_type = Column(String)
    notes = Column(String, nullable=True)
    related_booking_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Bookings(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_post_id = Column(Integer)
    worker_user_id = Column(Integer)
    status = Column(String, nullable=True)
    payment_status = Column(String, nullable=True)
    payment_amount = Column(Float, nullable=True)
    payment_logged_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    booked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    confirmed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    cancelled_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    cancellation_reason = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Disputes(Base):
    __tablename__ = "disputes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    raised_by_user_id = Column(Integer)
    booking_id = Column(Integer)
    reason = Column(String)
    status = Column(String, nullable=True)
    resolution_notes = Column(String, nullable=True)
    resolved_by_admin_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    resolved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class JobPosts(Base):
    __tablename__ = "job_posts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    hirer_user_id = Column(Integer)
    title = Column(String)
    skill_required = Column(String)
    description = Column(String, nullable=True)
    location_address = Column(String)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    job_date = Column(String)
    daily_wage_offered = Column(Float)
    workers_needed = Column(Integer, nullable=True)
    status = Column(String, nullable=True)
    is_urgent = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Messages(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer)
    sender_user_id = Column(Integer)
    receiver_user_id = Column(Integer)
    content = Column(String)
    is_read = Column(Integer, nullable=True)
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    title = Column(String)
    body = Column(String)
    type = Column(String)
    is_read = Column(Integer, nullable=True)
    related_booking_id = Column(Integer, nullable=True)
    related_job_post_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    phone = Column(String, nullable=True)
    city = Column(String, nullable=True)
    skills = Column(String, nullable=True)
    daily_wage = Column(Float, nullable=True)
    availability_status = Column(String, nullable=True)
    profile_photo = Column(String, nullable=True)
    id_proof_url = Column(String, nullable=True)
    years_experience = Column(Integer, nullable=True)
    average_rating = Column(Float, nullable=True)
    total_jobs_completed = Column(Integer, nullable=True)
    language_preference = Column(String, nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    role = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Ratings(Base):
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer)
    rater_user_id = Column(Integer)
    ratee_user_id = Column(Integer)
    stars = Column(Integer)
    review = Column(String, nullable=True)
    rater_role = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WorkerPhotos(Base):
    __tablename__ = "worker_photos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer)
    photo_url = Column(String)
    caption = Column(String, nullable=True)
    uploaded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


