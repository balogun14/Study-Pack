from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.api.deps import CurrentUser
from app.core.database import get_db
from app.models import Course, StudyGroup, GroupMember, Syllabus, StudyMaterial, User
from app.schemas import (
    CourseCreate,
    CourseOut,
    SyllabusOut,
    SyllabusParsed,
    StudyMaterialCreate,
    StudyMaterialOut,
    UserPublic,
)

router = APIRouter()


async def verify_group_membership(group_id: str, user_id: str, session: AsyncSession) -> StudyGroup:
    result = await session.execute(
        select(StudyGroup).where(StudyGroup.id == group_id)
    )
    group = result.scalar_one_or_none()
    if not group:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Group not found")

    member_result = await session.execute(
        select(GroupMember).where(
            GroupMember.group_id == group_id, GroupMember.user_id == user_id
        )
    )
    if not member_result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not a group member")

    return group


@router.post("/groups/{group_id}/courses", response_model=CourseOut, status_code=status.HTTP_201_CREATED)
async def create_course(
    group_id: str,
    data: CourseCreate,
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    await verify_group_membership(group_id, str(user.id), session)

    course = Course(group_id=group_id, **data.model_dump())
    session.add(course)
    await session.commit()
    await session.refresh(course)
    return await _to_course_out(course, session)


@router.get("/groups/{group_id}/courses", response_model=list[CourseOut])
async def list_courses(
    group_id: str,
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    await verify_group_membership(group_id, str(user.id), session)

    result = await session.execute(
        select(Course).where(Course.group_id == group_id).order_by(Course.created_at)
    )
    courses = result.scalars().all()
    return [await _to_course_out(c, session) for c in courses]


@router.get("/{course_id}", response_model=CourseOut)
async def get_course(
    course_id: str,
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    result = await session.execute(
        select(Course).options(joinedload(Course.syllabi)).where(Course.id == course_id)
    )
    course = result.unique().scalar_one_or_none()
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

    await verify_group_membership(str(course.group_id), str(user.id), session)
    return await _to_course_out(course, session)


@router.put("/{course_id}", response_model=CourseOut)
async def update_course(
    course_id: str,
    data: CourseCreate,
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    result = await session.execute(select(Course).where(Course.id == course_id))
    course = result.scalar_one_or_none()
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

    await verify_group_membership(str(course.group_id), str(user.id), session)

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(course, key, value)

    await session.commit()
    await session.refresh(course)
    return await _to_course_out(course, session)


@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_course(
    course_id: str,
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    result = await session.execute(select(Course).where(Course.id == course_id))
    course = result.scalar_one_or_none()
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

    await verify_group_membership(str(course.group_id), str(user.id), session)
    await session.delete(course)
    await session.commit()


@router.post("/{course_id}/syllabus", response_model=SyllabusOut)
async def upload_syllabus(
    course_id: str,
    file: UploadFile = File(...),
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    result = await session.execute(select(Course).where(Course.id == course_id))
    course = result.scalar_one_or_none()
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

    await verify_group_membership(str(course.group_id), str(user.id), session)

    content = await file.read()
    file_type = file.content_type or "text"

    syllabus = Syllabus(
        course_id=course_id,
        file_type=file_type,
        raw_text=content.decode("utf-8", errors="replace")[:50000],
        parsing_status="pending",
    )
    session.add(syllabus)
    await session.commit()
    await session.refresh(syllabus)
    return syllabus


@router.post("/syllabi/{syllabus_id}/parse", response_model=SyllabusOut)
async def parse_syllabus(
    syllabus_id: str,
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    result = await session.execute(select(Syllabus).where(Syllabus.id == syllabus_id))
    syllabus = result.scalar_one_or_none()
    if not syllabus:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Syllabus not found")

    # TODO: Trigger AI parsing via celery task
    syllabus.parsing_status = "processing"
    await session.commit()
    await session.refresh(syllabus)
    return syllabus


@router.post("/{course_id}/topics/{topic_id}/materials", response_model=StudyMaterialOut)
async def add_material(
    course_id: str,
    topic_id: str,
    data: StudyMaterialCreate,
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    result = await session.execute(select(Course).where(Course.id == course_id))
    course = result.scalar_one_or_none()
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")

    await verify_group_membership(str(course.group_id), str(user.id), session)

    material = StudyMaterial(
        topic_id=topic_id,
        course_id=course_id,
        user_id=user.id,
        title=data.title,
        content_text=data.content_text,
        file_url=data.file_url,
        file_type=data.file_type,
    )
    session.add(material)
    await session.commit()
    await session.refresh(material)
    return await _to_material_out(material, session)


@router.get("/{course_id}/topics/{topic_id}/materials", response_model=list[StudyMaterialOut])
async def list_materials(
    course_id: str,
    topic_id: str,
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    result = await session.execute(
        select(StudyMaterial).where(
            StudyMaterial.course_id == course_id,
            StudyMaterial.topic_id == topic_id,
        )
    )
    materials = result.scalars().all()
    return [await _to_material_out(m, session) for m in materials]


@router.delete("/materials/{material_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_material(
    material_id: str,
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    material = await session.get(StudyMaterial, material_id)
    if not material:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Material not found")

    if material.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your material")

    await session.delete(material)
    await session.commit()


async def _to_course_out(course: Course, session: AsyncSession) -> CourseOut:
    topic_count = 0
    for syllabus in course.syllabi:
        if syllabus.parsed_json and "topics" in syllabus.parsed_json:
            topic_count = len(syllabus.parsed_json["topics"])
            break

    return CourseOut(
        id=course.id,
        group_id=course.group_id,
        name=course.name,
        code=course.code,
        exam_date=course.exam_date,
        exam_weight=course.exam_weight,
        institution=course.institution,
        topic_count=topic_count,
        created_at=course.created_at,
    )


async def _to_material_out(material: StudyMaterial, session: AsyncSession) -> StudyMaterialOut:
    user = await session.get(User, material.user_id)
    return StudyMaterialOut(
        id=material.id,
        topic_id=material.topic_id,
        course_id=material.course_id,
        user_id=material.user_id,
        title=material.title,
        content_text=material.content_text,
        file_url=material.file_url,
        file_type=material.file_type,
        user=UserPublic.model_validate(user) if user else None,
        created_at=material.created_at,
    )
