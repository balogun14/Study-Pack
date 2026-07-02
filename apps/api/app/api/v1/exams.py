from fastapi import APIRouter

router = APIRouter()


@router.get("")
async def list_exams():
    return {"data": []}


@router.get("/{exam_id}")
async def get_exam(exam_id: str):
    return {"data": {}}


@router.post("/{exam_id}/start")
async def start_exam(exam_id: str):
    return {"data": {}}


@router.post("/{exam_id}/submit")
async def submit_exam(exam_id: str):
    return {"data": {}}


@router.get("/{exam_id}/attempt")
async def get_attempt(exam_id: str):
    return {"data": {}}
