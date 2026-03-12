import httpx
import pytest
import pytest_asyncio
from pytest_asyncio import is_async_test
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from src.configurations.settings import settings
from src.models import books  # noqa: F401
from src.models import seller  # noqa: F401
from src.models.base import BaseModel


def pytest_collection_modifyitems(items):
    """
    Принудительно запускаем все async tests в одном session-scoped loop.
    Это устраняет конфликт loop между pytest-asyncio и async SQLAlchemy/asyncpg.
    """
    session_scope_marker = pytest.mark.asyncio(loop_scope="session")
    for item in items:
        if is_async_test(item):
            item.add_marker(session_scope_marker, append=False)


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def async_test_engine():
    """
    Engine создается внутри pytest async fixture, а не на уровне модуля.
    NullPool убирает повторное использование connection между разными задачами/loop.
    """
    engine = create_async_engine(
        settings.database_test_url,
        echo=True,
        poolclass=NullPool,
    )
    try:
        yield engine
    finally:
        await engine.dispose()


@pytest_asyncio.fixture(scope="session", loop_scope="session", autouse=True)
async def prepare_database(async_test_engine):
    """
    Перед тестовой сессией пересоздаем таблицы.
    """
    async with async_test_engine.begin() as connection:
        await connection.run_sync(BaseModel.metadata.drop_all)
        await connection.run_sync(BaseModel.metadata.create_all)


@pytest_asyncio.fixture(scope="function", loop_scope="session")
async def db_session(async_test_engine) -> AsyncSession:
    """
    На каждый тест:
    - отдельное connection
    - отдельная транзакция
    - один и тот же session event loop
    """
    async with async_test_engine.connect() as connection:
        transaction = await connection.begin()

        session_factory = async_sessionmaker(
            bind=connection,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )

        async with session_factory() as session:
            try:
                yield session
            finally:
                await session.close()
                if transaction.is_active:
                    await transaction.rollback()


@pytest.fixture(scope="function")
def override_get_async_session(db_session):
    async def _override_get_async_session():
        yield db_session

    return _override_get_async_session


@pytest.fixture(scope="function")
def test_app(override_get_async_session):
    from src.configurations.database import get_async_session
    from src.main import app

    app.dependency_overrides[get_async_session] = override_get_async_session
    try:
        yield app
    finally:
        app.dependency_overrides.clear()


@pytest_asyncio.fixture(scope="function", loop_scope="session")
async def async_client(test_app):
    transport = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://127.0.0.1:8000",
    ) as client:
        yield client