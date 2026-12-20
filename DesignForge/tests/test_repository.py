
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.connection import Base
from app.database import models
from app.database.repository import (
    create_conversion,
    save_design_json,
    get_conversion_by_id,
    get_all_conversions,
    update_conversion_status
)


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False
    )

    session = TestingSession()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_create_conversion(db_session):
    conversion = create_conversion(
        db_session,
        "sample.pdf",
        "pdf"
    )

    assert conversion.id is not None
    assert conversion.input_filename == "sample.pdf"
    assert conversion.status == "PENDING"


def test_save_design_json(db_session):
    conversion = create_conversion(
        db_session,
        "sample.pdf",
        "pdf"
    )

    data = {
        "schema_version": "1.0",
        "document": {"title": "Sample"},
        "pages": []
    }

    record = save_design_json(
        db_session,
        conversion.id,
        data
    )

    assert record.conversion_id == conversion.id
    assert record.schema_version == "1.0"


def test_get_conversion(db_session):
    conversion = create_conversion(
        db_session,
        "sample.docx",
        "docx"
    )

    result = get_conversion_by_id(
        db_session,
        conversion.id
    )

    assert result.input_filename == "sample.docx"


def test_get_all_conversions(db_session):
    create_conversion(db_session, "one.pdf", "pdf")
    create_conversion(db_session, "two.docx", "docx")

    results = get_all_conversions(db_session)

    assert len(results) == 2


def test_update_conversion_status(db_session):
    conversion = create_conversion(
        db_session,
        "sample.xlsx",
        "xlsx"
    )

    result = update_conversion_status(
        db_session,
        conversion.id,
        "COMPLETED"
    )

    assert result.status == "COMPLETED"
