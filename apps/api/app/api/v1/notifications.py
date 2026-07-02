from fastapi import APIRouter

router = APIRouter()


@router.get("")
async def list_notifications():
    return {"data": []}


@router.put("/{notification_id}/read")
async def mark_read(notification_id: str):
    return {"data": {}}


@router.put("/read-all")
async def mark_all_read():
    return {"data": {}}
