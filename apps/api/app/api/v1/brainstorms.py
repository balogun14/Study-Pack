from fastapi import APIRouter

router = APIRouter()


@router.post("/{exam_id}/vote")
async def cast_vote(exam_id: str):
    return {"data": {}}


@router.get("/{exam_id}/results")
async def get_results(exam_id: str):
    return {"data": []}


@router.post("/{exam_id}/adjudicate")
async def ai_adjudicate(exam_id: str):
    return {"data": {}}
