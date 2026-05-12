from uuid import uuid4
from datetime import datetime
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from core.models import Concert, Row, Seat, Ticket, TicketStatus, ScanLog
from typing import List, Optional

class ConcertService:
    @staticmethod
    async def get_all_concerts(session: AsyncSession) -> List[Concert]:
        stmt = select(Concert).order_by(Concert.date)
        result = await session.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def get_concert_by_id(session: AsyncSession, concert_id: int) -> Optional[Concert]:
        return await session.get(Concert, concert_id)

    @staticmethod
    async def create_concert(session: AsyncSession, **kwargs) -> Concert:
        concert = Concert(**kwargs)
        session.add(concert)
        await session.commit()
        await session.refresh(concert)
        return concert

class RowService:
    @staticmethod
    async def get_rows_by_concert(session: AsyncSession, concert_id: int) -> List[Row]:
        stmt = select(Row).where(Row.concert_id == concert_id).order_by(Row.row_number)
        result = await session.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def create_row(session: AsyncSession, concert_id: int, row_number: int, price: float, seat_count: int) -> Row:
        row = Row(concert_id=concert_id, row_number=row_number, price=price)
        session.add(row)
        await session.flush()
        
        # Create seats
        seats = [Seat(row_id=row.id, seat_number=i+1) for i in range(seat_count)]
        session.add_all(seats)
        await session.commit()
        await session.refresh(row)
        return row

class TicketService:
    @staticmethod
    async def create_ticket(session: AsyncSession, user_id: int, user_full_name: str, seat_id: int) -> Ticket:
        # Check if seat is already booked
        seat = await session.get(Seat, seat_id)
        if not seat or seat.is_booked:
            raise ValueError("Seat is already booked or does not exist")
        
        seat.is_booked = True
        ticket = Ticket(
            uuid=str(uuid4()),
            seat_id=seat_id,
            user_id=user_id,
            user_full_name=user_full_name,
            status=TicketStatus.NEW
        )
        session.add(ticket)
        await session.commit()
        await session.refresh(ticket)
        return ticket

    @staticmethod
    async def get_ticket_by_uuid(session: AsyncSession, uuid: str) -> Optional[Ticket]:
        stmt = select(Ticket).where(Ticket.uuid == uuid)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()

class ScanService:
    @staticmethod
    async def validate_ticket(session: AsyncSession, uuid: str, device_info: Optional[str] = None) -> dict:
        stmt = select(Ticket).where(Ticket.uuid == uuid)
        result = await session.execute(stmt)
        ticket = result.scalar_one_or_none()
        
        if not ticket:
            log = ScanLog(ticket_uuid=uuid, result="NOT_FOUND", device_info=device_info)
            session.add(log)
            await session.commit()
            return {"status": "not_found", "message": "Ticket not found"}

        if ticket.status == TicketStatus.USED:
            log = ScanLog(ticket_uuid=uuid, result="ALREADY_USED", device_info=device_info)
            session.add(log)
            await session.commit()
            return {"status": "used", "message": "Ticket already used", "used_at": ticket.used_at}

        if ticket.status == TicketStatus.BLOCKED:
            log = ScanLog(ticket_uuid=uuid, result="BLOCKED", device_info=device_info)
            session.add(log)
            await session.commit()
            return {"status": "blocked", "message": "Ticket is blocked"}

        if ticket.status == TicketStatus.NEW:
            ticket.status = TicketStatus.USED
            ticket.used_at = datetime.utcnow()
            log = ScanLog(ticket_uuid=uuid, result="SUCCESS", device_info=device_info)
            session.add(log)
            await session.commit()
            
            # Load relationships for response
            # Note: In a production environment, we'd use joinedload or a proper schema
            # For brevity, we return basic info
            return {
                "status": "success", 
                "message": "Access granted",
                "user": ticket.user_full_name,
                "ticket_id": ticket.id
            }

        return {"status": "error", "message": "Unknown error"}


class UserService:
    @staticmethod
    async def register(session: AsyncSession, tg_id: int, username: Optional[str], full_name: str):
        from core.models import BotUser
        from sqlalchemy.dialects.sqlite import insert as sqlite_insert
        stmt = select(BotUser).where(BotUser.tg_id == tg_id)
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()
        if user:
            user.username = username
            user.full_name = full_name
        else:
            user = BotUser(tg_id=tg_id, username=username, full_name=full_name)
            session.add(user)
        await session.commit()

    @staticmethod
    async def find_by_username(session: AsyncSession, username: str):
        from core.models import BotUser
        clean = username.lstrip("@").lower()
        stmt = select(BotUser).where(BotUser.username.ilike(clean))
        result = await session.execute(stmt)
        return result.scalar_one_or_none()
