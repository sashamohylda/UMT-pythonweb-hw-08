from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import or_, extract, and_
from typing import List, Optional
from datetime import date, timedelta

from app.database.db import get_db
from app.models.contact import Contact
from app.schemas.contact import ContactCreate, ContactUpdate, ContactResponse

router = APIRouter(prefix="/contacts", tags=["Contacts"])


@router.post(
    "/",
    response_model=ContactResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Створити новий контакт",
    description="Створює новий контакт у базі даних з усіма необхідними полями.",
)
def create_contact(contact: ContactCreate, db: Session = Depends(get_db)):
    existing = db.query(Contact).filter(Contact.email == contact.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Contact with email '{contact.email}' already exists",
        )
    db_contact = Contact(**contact.model_dump())
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact


@router.get(
    "/",
    response_model=List[ContactResponse],
    summary="Отримати список контактів",
    description=(
        "Повертає список усіх контактів. "
        "Підтримує пошук за іменем, прізвищем або email через query-параметри."
    ),
)
def get_contacts(
    first_name: Optional[str] = Query(None, description="Пошук за іменем"),
    last_name: Optional[str] = Query(None, description="Пошук за прізвищем"),
    email: Optional[str] = Query(None, description="Пошук за email"),
    skip: int = Query(0, ge=0, description="Кількість записів для пропуску"),
    limit: int = Query(100, ge=1, le=500, description="Максимальна кількість записів"),
    db: Session = Depends(get_db),
):
    query = db.query(Contact)

    filters = []
    if first_name:
        filters.append(Contact.first_name.ilike(f"%{first_name}%"))
    if last_name:
        filters.append(Contact.last_name.ilike(f"%{last_name}%"))
    if email:
        filters.append(Contact.email.ilike(f"%{email}%"))

    if filters:
        query = query.filter(or_(*filters))

    return query.offset(skip).limit(limit).all()


@router.get(
    "/birthdays",
    response_model=List[ContactResponse],
    summary="Контакти з днями народження на найближчі 7 днів",
    description="Повертає список контактів, у яких день народження припадає на найближчі 7 днів.",
)
def get_upcoming_birthdays(db: Session = Depends(get_db)):
    today = date.today()
    contacts = db.query(Contact).all()

    upcoming = []
    for contact in contacts:
        birthday_this_year = contact.birthday.replace(year=today.year)
        if birthday_this_year < today:
            birthday_this_year = contact.birthday.replace(year=today.year + 1)

        days_until = (birthday_this_year - today).days
        if 0 <= days_until <= 7:
            upcoming.append(contact)

    return upcoming


@router.get(
    "/{contact_id}",
    response_model=ContactResponse,
    summary="Отримати контакт за ID",
    description="Повертає один контакт за його унікальним ідентифікатором.",
)
def get_contact(contact_id: int, db: Session = Depends(get_db)):
    contact = db.query(Contact).filter(Contact.id == contact_id).first()
    if not contact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Contact with id {contact_id} not found",
        )
    return contact


@router.put(
    "/{contact_id}",
    response_model=ContactResponse,
    summary="Оновити контакт",
    description="Оновлює існуючий контакт за ID. Можна оновити будь-яке поле.",
)
def update_contact(
    contact_id: int, contact_data: ContactUpdate, db: Session = Depends(get_db)
):
    contact = db.query(Contact).filter(Contact.id == contact_id).first()
    if not contact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Contact with id {contact_id} not found",
        )

    if contact_data.email and contact_data.email != contact.email:
        existing = (
            db.query(Contact).filter(Contact.email == contact_data.email).first()
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Contact with email '{contact_data.email}' already exists",
            )

    update_data = contact_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(contact, field, value)

    db.commit()
    db.refresh(contact)
    return contact


@router.delete(
    "/{contact_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Видалити контакт",
    description="Видаляє контакт за його унікальним ідентифікатором.",
)
def delete_contact(contact_id: int, db: Session = Depends(get_db)):
    contact = db.query(Contact).filter(Contact.id == contact_id).first()
    if not contact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Contact with id {contact_id} not found",
        )
    db.delete(contact)
    db.commit()
