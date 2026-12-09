
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.utils.types import ErrorCode

from app.auth.dependencies import get_current_user
from app.config import config
from app.database import get_db
from app.models.folder import Folder
from app.models.qr_code import QrCode
from app.models.user import User
from app.schemas.qr_code import (
    QrCodeCreate,
    QrCodeListResponse,
    QrCodeResponse,
    QrCodeUpdate,
)
from app.services.qr_code import create_qr_code


router = APIRouter(
    prefix="/api/v1/qrs",
    tags=["QR Codes"],
)


def qr_code_to_response(qr_code: QrCode) -> QrCodeResponse:
    response = QrCodeResponse.model_validate(qr_code)
    response.resolver_url = (
        f"{config.API_BASE_URL}/r/{qr_code.slug}/"
    )
    return response


async def ensure_folder_owned(
    db: AsyncSession,
    folder_id: UUID,
    user_id: UUID,
):
    result = await db.execute(
        select(Folder.id).where(
            Folder.id == folder_id,
            Folder.user_id == user_id,
        )
    )

    if result.first() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": ErrorCode.NOT_FOUND,
                "message": "Folder not found",
            },
        )


@router.get(
    "/",
    response_model=QrCodeListResponse,
)
async def list_qr_codes(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    folder_id: UUID | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    filters = [QrCode.user_id == current_user.id]

    if folder_id is not None:
        filters.append(QrCode.folder_id == folder_id)

    count_result = await db.execute(
        select(func.count())
        .select_from(QrCode)
        .where(*filters)
    )

    total = count_result.scalar_one()

    offset = (page - 1) * page_size

    result = await db.execute(
        select(QrCode)
        .where(*filters)
        .order_by(QrCode.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )

    qr_codes = result.scalars().all()

    return {
        "items": [
            qr_code_to_response(qr_code)
            for qr_code in qr_codes
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.post(
    "/",
    response_model=QrCodeResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_qr(
    data: QrCodeCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if data.folder_id is not None:
        await ensure_folder_owned(
            db,
            data.folder_id,
            current_user.id,
        )

    qr_code = await create_qr_code(
        db=db,
        user_id=current_user.id,
        destination=str(data.destination),
        folder_id=data.folder_id,
    )

    return qr_code_to_response(qr_code)


@router.get(
    "/{qr_id}/",
    response_model=QrCodeResponse,
)
async def get_qr_code(
    qr_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(QrCode).where(
            QrCode.id == qr_id,
            QrCode.user_id == current_user.id,
        )
    )

    qr_code = result.scalar_one_or_none()

    if qr_code is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": ErrorCode.NOT_FOUND,
                "message": "QR code not found",
            },
        )

    return qr_code_to_response(qr_code)


@router.patch(
    "/{qr_id}/",
    response_model=QrCodeResponse,
)
async def update_qr_code(
    qr_id: UUID,
    data: QrCodeUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(QrCode).where(
            QrCode.id == qr_id,
            QrCode.user_id == current_user.id,
        )
    )

    qr_code = result.scalar_one_or_none()

    if qr_code is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": ErrorCode.NOT_FOUND,
                "message": "QR code not found",
            },
        )

    # Update destination
    if data.destination is not None:
        qr_code.destination = str(data.destination)

    # Update folder
    if "folder_id" in data.model_fields_set:
        if data.folder_id is not None:
            await ensure_folder_owned(
                db,
                data.folder_id,
                current_user.id,
            )
        qr_code.folder_id = data.folder_id

    await db.commit()
    await db.refresh(qr_code)

    return qr_code_to_response(qr_code)



@router.delete(
    "/{qr_id}/",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_qr_code(
    qr_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(QrCode).where(
            QrCode.id == qr_id,
            QrCode.user_id == current_user.id,
        )
    )

    qr_code = result.scalar_one_or_none()

    if qr_code is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": ErrorCode.NOT_FOUND,
                "message": "QR code not found",
            },
        )

    await db.delete(qr_code)
    await db.commit()
