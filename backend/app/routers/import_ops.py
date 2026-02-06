from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Order, Student, ImportJob, ImportSourceType, StudentLevel, Discipline
from ..auth import get_current_user
import pandas as pd
import io
import requests

router = APIRouter()

def process_dataframe(df, order_id, db: Session):
    # Normalize headers
    df.columns = [c.lower().strip().replace(' ', '_') for c in df.columns]

    # Expected columns mapping (very basic for MVP)
    # first_name, last_name, height, weight, shoe, level, discipline

    count = 0
    for _, row in df.iterrows():
        try:
            # Safe get
            def get_val(col_list, default=None):
                for c in col_list:
                    if c in df.columns: return row[c]
                return default

            st = Student(
                order_id=order_id,
                first_name=get_val(['first_name', 'prenom'], 'Unknown'),
                last_name=get_val(['last_name', 'nom'], 'Unknown'),
                height_cm=int(get_val(['height', 'taille', 'cm'], 170)),
                weight_kg=int(get_val(['weight', 'poids', 'kg'], 70)),
                shoe_mondo_or_eu=str(get_val(['shoe', 'pointure', 'size'], '42')),
                level=StudentLevel(get_val(['level', 'niveau'], 'BEGINNER').upper()), # Assumes strict match or needs cleaning
                discipline=Discipline(get_val(['discipline', 'type'], 'SKI').upper())
            )
            db.add(st)
            count += 1
        except Exception as e:
            print(f"Row error: {e}")
            continue

    db.commit()
    return count

@router.post("/{order_id}/import/upload")
async def import_file(
    order_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    # Check perms...

    content = await file.read()
    filename = file.filename
    count = 0

    if filename.endswith('.xlsx'):
        df = pd.read_excel(io.BytesIO(content))
        count = process_dataframe(df, order_id, db)
    elif filename.endswith('.csv'):
        df = pd.read_csv(io.BytesIO(content))
        count = process_dataframe(df, order_id, db)
    else:
        raise HTTPException(400, "Invalid format")

    return {"message": f"Imported {count} students", "filename": filename}

@router.post("/{order_id}/import/gsheet")
async def import_gsheet(
    order_id: int,
    url_payload: dict,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    url = url_payload.get('url')
    # Convert share URL to export URL if needed
    # https://docs.google.com/spreadsheets/d/ID/edit -> .../d/ID/export?format=csv
    if "/edit" in url:
        base = url.split("/edit")[0]
        url = f"{base}/export?format=csv"

    try:
        df = pd.read_csv(url)
        count = process_dataframe(df, order_id, db)
        return {"message": f"Imported {count} students from Sheet"}
    except Exception as e:
         raise HTTPException(400, f"Failed to fetch sheet: {str(e)}")
