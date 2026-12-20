
import json

from sqlalchemy.orm import Session

from app.database.models import (
    Conversion,
    DesignJSON,
    ConversionOutput
)


def create_conversion(
    db: Session,
    filename: str,
    file_format: str
):
    conversion = Conversion(
        input_filename=filename,
        input_format=file_format,
        status="PENDING"
    )

    db.add(conversion)
    db.commit()
    db.refresh(conversion)

    return conversion


def save_design_json(
    db: Session,
    conversion_id: int,
    design_data: dict
):
    record = DesignJSON(
        conversion_id=conversion_id,
        schema_version=design_data["schema_version"],
        json_content=json.dumps(design_data)
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


def save_conversion_output(
    db: Session,
    conversion_id: int,
    filename: str,
    output_path: str,
    output_format: str = "pmd"
):
    output = ConversionOutput(
        conversion_id=conversion_id,
        output_filename=filename,
        output_path=output_path,
        output_format=output_format
    )

    db.add(output)
    db.commit()
    db.refresh(output)

    return output


def get_conversion_by_id(db: Session, conversion_id: int):
    return db.query(Conversion).filter(
        Conversion.id == conversion_id
    ).first()


def get_all_conversions(db: Session):
    return db.query(Conversion).order_by(
        Conversion.created_at.desc()
    ).all()


def update_conversion_status(
    db: Session,
    conversion_id: int,
    status: str
):
    conversion = get_conversion_by_id(db, conversion_id)

    if conversion is None:
        return None

    conversion.status = status
    db.commit()
    db.refresh(conversion)

    return conversion
