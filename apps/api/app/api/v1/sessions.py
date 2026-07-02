from fastapi import APIRouter

router = APIRouter()


@router.get("")
async def list_sessions():
    return {"data": []}


@router.post("")
async def create_session():
    return {"data": {}}


@router.get("/{session_id}")
async def get_session(session_id: str):
    return {"data": {}}


@router.post("/{session_id}/check-in")
async def check_in(session_id: str):
    return {"data": {}}


@router.post("/{session_id}/start")
async def start_session(session_id: str):
    return {"data": {}}


@router.post("/{session_id}/end")
async def end_session(session_id: str):
    return {"data": {}}
