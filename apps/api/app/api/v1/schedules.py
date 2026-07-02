from fastapi import APIRouter

router = APIRouter()


@router.get("")
async def list_schedules():
    return {"data": []}


@router.get("/today")
async def today_schedule():
    return {"data": []}


@router.put("/{schedule_id}")
async def update_schedule(schedule_id: str):
    return {"data": {}}
