from fastapi import APIRouter

router = APIRouter()


@router.post("/{exam_id}/assign")
async def assign_grading(exam_id: str):
    return {"data": []}


@router.get("/{exam_id}/assignments")
async def list_assignments(exam_id: str):
    return {"data": []}


@router.get("/assignments/{assignment_id}/script")
async def get_script(assignment_id: str):
    return {"data": {}}


@router.post("/assignments/{assignment_id}/submit")
async def submit_grades(assignment_id: str):
    return {"data": {}}


@router.post("/assignments/{assignment_id}/dispute")
async def dispute_grade(assignment_id: str):
    return {"data": {}}
