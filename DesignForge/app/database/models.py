
from datetime import datetime, timezone

from sqlalchemy import (
    Column, Integer, String, DateTime,
    ForeignKey, Text
)
from sqlalchemy.orm import relationship

from app.database.connection import Base


def utc_now():
    return datetime.now(timezone.utc)


class Conversion(Base):
    __tablename__ = "conversions"

    id = Column(Integer, primary_key=True, index=True)

    input_filename = Column(String(255), nullable=False)
    input_format = Column(String(20), nullable=False)
    status = Column(String(30), default="PENDING")

    created_at = Column(DateTime(timezone=True), default=utc_now)
    updated_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now
    )

    design_json = relationship(
        "DesignJSON",
        back_populates="conversion",
        cascade="all, delete-orphan"
    )

    outputs = relationship(
        "ConversionOutput",
        back_populates="conversion",
        cascade="all, delete-orphan"
    )


class DesignJSON(Base):
    __tablename__ = "design_json"

    id = Column(Integer, primary_key=True, index=True)

    conversion_id = Column(
        Integer,
        ForeignKey("conversions.id"),
        nullable=False
    )

    schema_version = Column(String(20), nullable=False)
    json_content = Column(Text, nullable=False)

    created_at = Column(DateTime(timezone=True), default=utc_now)

    conversion = relationship(
        "Conversion",
        back_populates="design_json"
    )


class ConversionOutput(Base):
    __tablename__ = "conversion_outputs"

    id = Column(Integer, primary_key=True, index=True)

    conversion_id = Column(
        Integer,
        ForeignKey("conversions.id"),
        nullable=False
    )

    output_filename = Column(String(255), nullable=False)
    output_path = Column(Text, nullable=False)
    output_format = Column(String(30), default="pmd")

    created_at = Column(DateTime(timezone=True), default=utc_now)

    conversion = relationship(
        "Conversion",
        back_populates="outputs"
    )
