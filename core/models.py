import enum
from datetime import datetime
from typing import List, Optional
from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, Text, Enum, BigInteger, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.database import Base

class TicketStatus(enum.Enum):
    NEW = "new"
    USED = "used"
    BLOCKED = "blocked"
    INVALID = "invalid"

class Concert(Base):
    __tablename__ = "concerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[Optional[str]] = mapped_column(Text)
    image_path: Mapped[Optional[str]] = mapped_column(String(512))
    date: Mapped[datetime] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    rows: Mapped[List["Row"]] = relationship("Row", back_populates="concert", cascade="all, delete-orphan")

class Row(Base):
    __tablename__ = "rows"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    concert_id: Mapped[int] = mapped_column(ForeignKey("concerts.id"))
    row_number: Mapped[int] = mapped_column(Integer)
    price: Mapped[float] = mapped_column(Float)
    
    concert: Mapped["Concert"] = relationship("Concert", back_populates="rows")
    seats: Mapped[List["Seat"]] = relationship("Seat", back_populates="row", cascade="all, delete-orphan")

class Seat(Base):
    __tablename__ = "seats"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    row_id: Mapped[int] = mapped_column(ForeignKey("rows.id"))
    seat_number: Mapped[int] = mapped_column(Integer)
    is_booked: Mapped[bool] = mapped_column(Boolean, default=False)
    
    row: Mapped["Row"] = relationship("Row", back_populates="seats")
    ticket: Mapped[Optional["Ticket"]] = relationship("Ticket", back_populates="seat")

class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    uuid: Mapped[str] = mapped_column(String(36), unique=True, index=True) # Secure Token
    seat_id: Mapped[int] = mapped_column(ForeignKey("seats.id"), unique=True)
    user_id: Mapped[int] = mapped_column(BigInteger) # Telegram ID
    user_full_name: Mapped[str] = mapped_column(String(255))
    status: Mapped[TicketStatus] = mapped_column(Enum(TicketStatus), default=TicketStatus.NEW)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    used_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    seat: Mapped["Seat"] = relationship("Seat", back_populates="ticket")

class ScanLog(Base):
    __tablename__ = "scan_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ticket_uuid: Mapped[str] = mapped_column(String(36), index=True)
    result: Mapped[str] = mapped_column(String(50))
    scanned_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    device_info: Mapped[Optional[str]] = mapped_column(String(512))


class BotUser(Base):
    __tablename__ = "bot_users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    username: Mapped[Optional[str]] = mapped_column(String(255), index=True)
    full_name: Mapped[str] = mapped_column(String(255))
    joined_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
