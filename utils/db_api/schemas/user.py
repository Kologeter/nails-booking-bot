import datetime
import os

from dotenv import load_dotenv

# from aiogram.filters.state import StatesGroup, State
# from aiogram.dispatcher.filters.state import StatesGroup, State #aiogram2
from sqlalchemy import (
    UUID,
    BigInteger,
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    LargeBinary,
    Numeric,
    String,
    Text,
    inspect,
    text,
)
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy.schema import MetaData

# from loader import logger

load_dotenv()

host, password, database, user, schema = map(os.getenv, ["HOST", "PASSWORD", "DATABASE", "USER", "SCHEMA"])


engine = create_async_engine(f"postgresql+asyncpg://{user}:{password}@{host}/{database}")

# engine_two = create_async_engine(f"postgresql+asyncpg://{user}:{password}@{host}/{database}")

async_session = sessionmaker(bind=engine, expire_on_commit=False, class_=AsyncSession)

# async_session_two = sessionmaker(bind=)

Base = declarative_base(metadata=MetaData(schema=schema))

metadata = MetaData()


async def get_async_session() -> AsyncSession:
    async with async_session() as session:
        yield session


class User(Base):
    __tablename__ = "users"
    __table_args__ = {"schema": schema}

    id = Column(BigInteger, primary_key=True)
    username = Column(Text)
    name = Column(Text)
    register_date = Column(Text)
    last_activity = Column(Text)
    books = Column(Integer)
    phone = Column(Text)
    quantity_canceletion = Column(Integer)
    transfer_qnt = Column(Integer)
    blacklist_status = Column(Boolean, default=False)
    caldav_authorization = Column(Boolean, default=False)
    partner = Column(String, default=None)
    year_results = Column(Boolean, default=False)
    blocked = Column(Boolean, default=False)
    # deactivated =
    # req_to_nail_ai = Column(Integer, default=0)
    # ideas_to_ai = Column(String)


class Partners(Base):
    __tablename__ = "partners"
    __table_args__ = {"schema": schema}

    id = Column(Integer, primary_key=True)
    partner = Column(String)
    quantity_users = Column(Integer)


class data_autobook(Base):
    __tablename__ = "data_autobook"
    __table_args__ = {"schema": schema}

    timestamp = Column(BigInteger, primary_key=True)
    user_id = Column(BigInteger)
    username = Column(String)
    date = Column(DateTime)
    service_type = Column(String)
    user_id_send = Column(String)
    message_id_send = Column(String)


class awaiting_users(Base):
    __tablename__ = "awaiting_users"
    __table_args__ = {"schema": schema}

    id = Column(BigInteger, primary_key=True)
    username = Column(String)
    name = Column(String)


class Messages(Base):
    __tablename__ = "messages"
    __table_args__ = {"schema": schema}

    id = Column(Integer, primary_key=True)
    name = Column(String)
    message_id = Column(BigInteger)


# class Archive(Base):
#     __tablename__ = 'archive'
#
#     id = Column(Integer, primary_key=True)
#     time = Column(Text)
#     user_id = Column(BigInteger)
#     username = Column(String)
#     name = Column(String)
#     service_type = Column(String)
#     payment_info = Column(String)


class Archive(Base):
    __tablename__ = "archive_new"
    __table_args__ = {"schema": schema}

    id = Column(Integer, primary_key=True)
    time = Column(DateTime, default=None)
    user_id = Column(BigInteger)
    username = Column(String)
    name = Column(String)
    service_type = Column(String)
    payment_info = Column(String)


class Books(Base):
    __tablename__ = "books"
    __table_args__ = {"schema": schema}

    id = Column(Integer, primary_key=True)
    date = Column(DateTime, default=None)
    user_id = Column(BigInteger, ForeignKey(f"{schema}.users.id"), default=None)
    username = Column(Text, default=None)
    fullname = Column(Text, default=None)
    phone = Column(String, default=None)
    service_type = Column(Text, default=None)
    event_uid = Column(UUID, default=None)
    alarm_uid = Column(UUID, default=None)
    todo_uid = Column(UUID, default=None)
    reminder_id = Column(String, default=None)
    goodbye_id = Column(String, default=None)
    user = relationship("User", lazy="joined")


class Options(Base):
    __tablename__ = "options"
    __table_args__ = {"schema": schema}

    id = Column(Integer, primary_key=True)
    name = Column(String)
    name_rus = Column(String)
    status = Column(Boolean)


class ServiceType(Base):
    __tablename__ = "servicetype"
    __table_args__ = {"schema": schema}

    id = Column(Integer, primary_key=True)
    name = Column(String)
    price = Column(Integer)
    proportion = Column(Numeric)
    proportion_status = Column(Boolean)


class Props(Base):
    __tablename__ = "props"
    __table_args__ = {"schema": schema}

    id = Column(Integer, primary_key=True)
    name = Column(String)
    options = Column(String)


class Images(Base):
    __tablename__ = "images"
    __table_args__ = {"schema": schema}
    id = Column(Integer, primary_key=True, index=True)
    image_name = Column(String, nullable=False)
    image_type = Column(String, nullable=False)
    image_data = Column(LargeBinary, nullable=False)  # Хранение изображения в бинарном виде
    created_at = Column(DateTime, default=datetime.datetime.now())


async def create_schema_if_not_exists():
    """
    Проверяет, существует ли схема, и создаёт её, если не существует.
    """
    async with engine.connect() as connection:
        # Проверяем существование схемы
        def check_schema(connection):
            inspector = inspect(connection)
            return schema in inspector.get_schema_names()

        schema_exists = await connection.run_sync(check_schema)

        if schema_exists:
            print(f"Схема '{schema}' уже существует.")
            return

        # Создание схемы
        try:
            # create_schema_query = f'CREATE SCHEMA "{schema}"'
            async with engine.connect() as connection:
                async with connection.begin():  # Явная транзакция
                    create_schema_query = text(f'CREATE SCHEMA "{schema}"')
                    await connection.execute(create_schema_query)
                    print(f"Схема '{schema}' успешно создана.")
        except Exception as e:
            print(f"Ошибка при создании схемы '{schema}': {e}")


async def create_tables():
    # async with engine.begin() as session:
    #     await session.run_sync(Base.metadata.drop_all)
    async with engine.begin() as session:
        await session.run_sync(Base.metadata.create_all)
