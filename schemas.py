from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AdminActions(BaseModel):
    admin_user_id: int
    target_user_id: Optional[Union[int, float]]=None
    action_type: str
    notes: Optional[str]=None
    related_booking_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadAdminActions(BaseModel):
    admin_user_id: int
    target_user_id: Optional[Union[int, float]]=None
    action_type: str
    notes: Optional[str]=None
    related_booking_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Bookings(BaseModel):
    job_post_id: int
    worker_user_id: int
    status: Optional[str]=None
    payment_status: Optional[str]=None
    payment_amount: Optional[float]=None
    payment_logged_at_dt: Optional[Any]=None
    booked_at_dt: Optional[Any]=None
    confirmed_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    cancelled_at_dt: Optional[Any]=None
    cancellation_reason: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadBookings(BaseModel):
    job_post_id: int
    worker_user_id: int
    status: Optional[str]=None
    payment_status: Optional[str]=None
    payment_amount: Optional[float]=None
    payment_logged_at_dt: Optional[Any]=None
    booked_at_dt: Optional[Any]=None
    confirmed_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    cancelled_at_dt: Optional[Any]=None
    cancellation_reason: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Disputes(BaseModel):
    raised_by_user_id: int
    booking_id: int
    reason: str
    status: Optional[str]=None
    resolution_notes: Optional[str]=None
    resolved_by_admin_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    resolved_at_dt: Optional[Any]=None


class ReadDisputes(BaseModel):
    raised_by_user_id: int
    booking_id: int
    reason: str
    status: Optional[str]=None
    resolution_notes: Optional[str]=None
    resolved_by_admin_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    resolved_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class JobPosts(BaseModel):
    hirer_user_id: int
    title: str
    skill_required: str
    description: Optional[str]=None
    location_address: str
    latitude: Optional[float]=None
    longitude: Optional[float]=None
    job_date: str
    daily_wage_offered: float
    workers_needed: Optional[Union[int, float]]=None
    status: Optional[str]=None
    is_urgent: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadJobPosts(BaseModel):
    hirer_user_id: int
    title: str
    skill_required: str
    description: Optional[str]=None
    location_address: str
    latitude: Optional[float]=None
    longitude: Optional[float]=None
    job_date: str
    daily_wage_offered: float
    workers_needed: Optional[Union[int, float]]=None
    status: Optional[str]=None
    is_urgent: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Messages(BaseModel):
    booking_id: int
    sender_user_id: int
    receiver_user_id: int
    content: str
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[Any]=None


class ReadMessages(BaseModel):
    booking_id: int
    sender_user_id: int
    receiver_user_id: int
    content: str
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    title: str
    body: str
    type: str
    is_read: Optional[Union[int, float]]=None
    related_booking_id: Optional[Union[int, float]]=None
    related_job_post_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    title: str
    body: str
    type: str
    is_read: Optional[Union[int, float]]=None
    related_booking_id: Optional[Union[int, float]]=None
    related_job_post_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: str
    phone: Optional[str]=None
    city: Optional[str]=None
    skills: Optional[str]=None
    daily_wage: Optional[float]=None
    availability_status: Optional[str]=None
    profile_photo: Optional[str]=None
    id_proof_url: Optional[str]=None
    years_experience: Optional[Union[int, float]]=None
    average_rating: Optional[float]=None
    total_jobs_completed: Optional[Union[int, float]]=None
    language_preference: Optional[str]=None
    latitude: Optional[float]=None
    longitude: Optional[float]=None
    role: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: str
    phone: Optional[str]=None
    city: Optional[str]=None
    skills: Optional[str]=None
    daily_wage: Optional[float]=None
    availability_status: Optional[str]=None
    profile_photo: Optional[str]=None
    id_proof_url: Optional[str]=None
    years_experience: Optional[Union[int, float]]=None
    average_rating: Optional[float]=None
    total_jobs_completed: Optional[Union[int, float]]=None
    language_preference: Optional[str]=None
    latitude: Optional[float]=None
    longitude: Optional[float]=None
    role: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Ratings(BaseModel):
    booking_id: int
    rater_user_id: int
    ratee_user_id: int
    stars: int
    review: Optional[str]=None
    rater_role: str
    created_at_dt: Optional[Any]=None


class ReadRatings(BaseModel):
    booking_id: int
    rater_user_id: int
    ratee_user_id: int
    stars: int
    review: Optional[str]=None
    rater_role: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WorkerPhotos(BaseModel):
    profile_id: int
    photo_url: str
    caption: Optional[str]=None
    uploaded_at_dt: Optional[Any]=None


class ReadWorkerPhotos(BaseModel):
    profile_id: int
    photo_url: str
    caption: Optional[str]=None
    uploaded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostAdminActions(BaseModel):
    admin_user_id: int = Field(...)
    target_user_id: Optional[int]=None
    action_type: str = Field(..., max_length=50)
    notes: Optional[str]=None
    related_booking_id: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    phone: Optional[str]=None
    city: Optional[str]=None
    skills: Optional[str]=None
    daily_wage: Optional[Any]=None
    availability_status: Optional[str]=None
    profile_photo: Optional[str]=None
    id_proof_url: Optional[str]=None
    years_experience: Optional[Union[int, float]]=None
    average_rating: Optional[Any]=None
    total_jobs_completed: Optional[Union[int, float]]=None
    language_preference: Optional[str]=None
    latitude: Optional[Any]=None
    longitude: Optional[Any]=None
    role: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAdminActionsId(BaseModel):
    id: str = Field(..., max_length=100)
    admin_user_id: Union[int, float] = Field(...)
    target_user_id: Optional[Union[int, float]]=None
    action_type: str = Field(..., max_length=50)
    notes: Optional[str]=None
    related_booking_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWorkerPhotos(BaseModel):
    profile_id: Union[int, float] = Field(...)
    photo_url: str = Field(..., max_length=500)
    caption: Optional[str]=None
    uploaded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWorkerPhotosId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Union[int, float] = Field(...)
    photo_url: str = Field(..., max_length=500)
    caption: Optional[str]=None
    uploaded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMessages(BaseModel):
    booking_id: Union[int, float] = Field(...)
    sender_user_id: Union[int, float] = Field(...)
    receiver_user_id: Union[int, float] = Field(...)
    content: str = Field(..., max_length=100)
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    booking_id: Union[int, float] = Field(...)
    sender_user_id: Union[int, float] = Field(...)
    receiver_user_id: Union[int, float] = Field(...)
    content: str = Field(..., max_length=100)
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    body: str = Field(..., max_length=100)
    type: str = Field(..., max_length=50)
    is_read: Optional[Union[int, float]]=None
    related_booking_id: Optional[Union[int, float]]=None
    related_job_post_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    body: str = Field(..., max_length=100)
    type: str = Field(..., max_length=50)
    is_read: Optional[Union[int, float]]=None
    related_booking_id: Optional[Union[int, float]]=None
    related_job_post_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRatings(BaseModel):
    booking_id: Union[int, float] = Field(...)
    rater_user_id: Union[int, float] = Field(...)
    ratee_user_id: Union[int, float] = Field(...)
    stars: Union[int, float] = Field(...)
    review: Optional[str]=None
    rater_role: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRatingsId(BaseModel):
    id: str = Field(..., max_length=100)
    booking_id: Union[int, float] = Field(...)
    rater_user_id: Union[int, float] = Field(...)
    ratee_user_id: Union[int, float] = Field(...)
    stars: Union[int, float] = Field(...)
    review: Optional[str]=None
    rater_role: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostJobPosts(BaseModel):
    hirer_user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=150)
    skill_required: str = Field(..., max_length=100)
    description: Optional[str]=None
    location_address: str = Field(..., max_length=100)
    latitude: Optional[Any]=None
    longitude: Optional[Any]=None
    job_date: str = Field(..., max_length=100)
    daily_wage_offered: Any = Field(...)
    workers_needed: Optional[Union[int, float]]=None
    status: Optional[str]=None
    is_urgent: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutJobPostsId(BaseModel):
    id: str = Field(..., max_length=100)
    hirer_user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=150)
    skill_required: str = Field(..., max_length=100)
    description: Optional[str]=None
    location_address: str = Field(..., max_length=100)
    latitude: Optional[Any]=None
    longitude: Optional[Any]=None
    job_date: str = Field(..., max_length=100)
    daily_wage_offered: Any = Field(...)
    workers_needed: Optional[Union[int, float]]=None
    status: Optional[str]=None
    is_urgent: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    phone: Optional[str]=None
    city: Optional[str]=None
    skills: Optional[str]=None
    daily_wage: Optional[Any]=None
    availability_status: Optional[str]=None
    profile_photo: Optional[str]=None
    id_proof_url: Optional[str]=None
    years_experience: Optional[Union[int, float]]=None
    average_rating: Optional[Any]=None
    total_jobs_completed: Optional[Union[int, float]]=None
    language_preference: Optional[str]=None
    latitude: Optional[Any]=None
    longitude: Optional[Any]=None
    role: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDisputes(BaseModel):
    raised_by_user_id: Union[int, float] = Field(...)
    booking_id: Union[int, float] = Field(...)
    reason: str = Field(..., max_length=100)
    status: Optional[str]=None
    resolution_notes: Optional[str]=None
    resolved_by_admin_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    resolved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDisputesId(BaseModel):
    id: str = Field(..., max_length=100)
    raised_by_user_id: Union[int, float] = Field(...)
    booking_id: Union[int, float] = Field(...)
    reason: str = Field(..., max_length=100)
    status: Optional[str]=None
    resolution_notes: Optional[str]=None
    resolved_by_admin_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    resolved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBookings(BaseModel):
    job_post_id: Union[int, float] = Field(...)
    worker_user_id: Union[int, float] = Field(...)
    status: Optional[str]=None
    payment_status: Optional[str]=None
    payment_amount: Optional[Any]=None
    payment_logged_at_dt: Optional[str]=None
    booked_at_dt: Optional[str]=None
    confirmed_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    cancelled_at_dt: Optional[str]=None
    cancellation_reason: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBookingsId(BaseModel):
    id: str = Field(..., max_length=100)
    job_post_id: Union[int, float] = Field(...)
    worker_user_id: Union[int, float] = Field(...)
    status: Optional[str]=None
    payment_status: Optional[str]=None
    payment_amount: Optional[Any]=None
    payment_logged_at_dt: Optional[str]=None
    booked_at_dt: Optional[str]=None
    confirmed_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    cancelled_at_dt: Optional[str]=None
    cancellation_reason: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetAdminActionsIdQueryParams(BaseModel):
    """Query parameter validation for get_admin_actions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAdminActionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_admin_actions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWorkerPhotosIdQueryParams(BaseModel):
    """Query parameter validation for get_worker_photos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWorkerPhotosIdQueryParams(BaseModel):
    """Query parameter validation for delete_worker_photos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRatingsIdQueryParams(BaseModel):
    """Query parameter validation for get_ratings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRatingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ratings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetJobPostsIdQueryParams(BaseModel):
    """Query parameter validation for get_job_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteJobPostsIdQueryParams(BaseModel):
    """Query parameter validation for delete_job_posts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDisputesIdQueryParams(BaseModel):
    """Query parameter validation for get_disputes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDisputesIdQueryParams(BaseModel):
    """Query parameter validation for delete_disputes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBookingsIdQueryParams(BaseModel):
    """Query parameter validation for get_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
