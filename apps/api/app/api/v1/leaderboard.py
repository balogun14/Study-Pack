from fastapi import APIRouter

router = APIRouter()


@router.get("")
async def get_leaderboard():
    return {"data": []}


@router.get("/me")
async def get_my_rank():
    return {"data": {}}


@router.get("/stats")
async def get_stats():
    return {"data": {}}
