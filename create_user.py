import asyncio
import os
from uuid import uuid4

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from dotenv import load_dotenv

load_dotenv(dotenv_path=".env")

DATABASE_URL = os.getenv("DATABASE_URL")

async def create_user():
    """Creates a test user in the database."""
    if not DATABASE_URL:
        print("DATABASE_URL not found in api/.env file.")
        return

    engine = create_async_engine(DATABASE_URL, echo=True)
    AsyncSessionLocal = sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    from sqlalchemy import MetaData, Table, Column, String, Uuid, DateTime, func

    meta = MetaData()
    users_table = Table(
        'users', meta,
        Column('id', Uuid, primary_key=True, server_default=func.gen_random_uuid()),
        Column('name', String(255), nullable=False),
        Column('email', String(255), nullable=False, unique=True),
        Column('phone', String(20), nullable=False, unique=True),
        Column('created_at', DateTime, server_default=func.current_timestamp()),
        Column('updated_at', DateTime, server_default=func.current_timestamp(), onupdate=func.current_timestamp())
    )


    async with AsyncSessionLocal() as session:
        async with session.begin():
            user_phone = "+15551234567"
            
            from sqlalchemy import select
            result = await session.execute(select(users_table).where(users_table.c.phone == user_phone))
            if result.scalar_one_or_none():
                print(f"User with phone number {user_phone} already exists.")
                return

            await session.execute(
                users_table.insert().values(
                    name="Test User",
                    email="test.user@example.com",
                    phone=user_phone,
                )
            )
            print(f"User 'Test User' with phone {user_phone} created successfully.")


if __name__ == "__main__":
    asyncio.run(create_user())
