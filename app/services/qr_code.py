#Generate → Check → Create → Add → Save → Return
import secrets
import string

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.qr_code import QrCode


def generate_qr_slug(length: int = 8) -> str:
    """Generate a random slug for a QR code."""
    characters = string.ascii_letters + string.digits
    return "".join(secrets.choice(characters) for _ in range(length))


async def create_qr_code(
    db: AsyncSession,
    user_id,
    destination: str,
    folder_id=None,
) -> QrCode:
    """Create a new QR code for a user."""

    while True:
        slug = generate_qr_slug()

        result = await db.execute(
            select(QrCode).where(QrCode.slug == slug)
        )

        existing_qr = result.scalar_one_or_none()

        if existing_qr is None:
            break

    qr_code = QrCode(
        user_id=user_id,
        folder_id=folder_id,
        slug=slug,
        destination=destination,
    )

    db.add(qr_code)
    await db.commit()
    await db.refresh(qr_code)

    return qr_code
