from fastapi import APIRouter, Depends, HTTPException, status
import database
from auth import verify_token
from schemas import RecordCreate, RecordResponse

router = APIRouter(
    prefix="/records",
    tags=["records"],
    dependencies=[Depends(verify_token)],
)


@router.post("", response_model=RecordResponse, status_code=status.HTTP_201_CREATED)
async def add_record(record: RecordCreate) -> dict:
    return await database.create_record(record)


@router.get("", response_model=list[RecordResponse])
async def list_records() -> list[dict]:
    return await database.get_all_records()


@router.get("/{record_id}", response_model=RecordResponse)
async def get_record(record_id: int) -> dict:
    record = await database.get_record_by_id(record_id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Record with id {record_id} not found",
        )
    return record


@router.delete("/{record_id}", status_code=status.HTTP_200_OK)
async def remove_record(record_id: int) -> dict[str, str]:
    deleted = await database.delete_record(record_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Record with id {record_id} not found",
        )
    return {"detail": f"Record {record_id} deleted successfully"}