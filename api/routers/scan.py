from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from core.services.db_service import ScanService
from api.schemas.ticket import ScanRequest, ScanResponse

router = APIRouter(prefix="/scan", tags=["Scan"])

@router.post("", response_model=ScanResponse)
async def scan_ticket(payload: ScanRequest, db: AsyncSession = Depends(get_db)):
    """
    Validate QR code token.
    """
    result = await ScanService.validate_ticket(
        db, 
        uuid=payload.token, 
        device_info=payload.device_info
    )
    return result
