import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.api.deps import CurrentUser
from app.core.database import get_db
from app.models import StudyGroup, GroupMember, User
from app.schemas import (
    StudyGroupCreate,
    StudyGroupOut,
    StudyGroupUpdate,
    GroupMemberOut,
    UserPublic,
)

router = APIRouter()


def generate_invite_code() -> str:
    return secrets.token_hex(8)


async def get_group_or_404(group_id: str, session: AsyncSession) -> StudyGroup:
    result = await session.execute(
        select(StudyGroup)
        .options(joinedload(StudyGroup.organizer), joinedload(StudyGroup.members))
        .where(StudyGroup.id == group_id)
    )
    group = result.unique().scalar_one_or_none()
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Study group not found",
        )
    return group


async def get_member_count(group_id: str, session: AsyncSession) -> int:
    count_result = await session.execute(
        select(func.count(GroupMember.id)).where(GroupMember.group_id == group_id)
    )
    return count_result.scalar() or 0


@router.post("", response_model=StudyGroupOut, status_code=status.HTTP_201_CREATED)
async def create_group(
    data: StudyGroupCreate,
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    group = StudyGroup(
        name=data.name,
        description=data.description,
        invite_code=generate_invite_code(),
        exam_date=data.exam_date,
        organizer_id=user.id,
    )
    session.add(group)
    await session.flush()

    membership = GroupMember(group_id=group.id, user_id=user.id, role="organizer")
    session.add(membership)
    await session.commit()
    await session.refresh(group)

    return await _to_group_out(group, session)


@router.get("", response_model=list[StudyGroupOut])
async def list_groups(
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    result = await session.execute(
        select(StudyGroup)
        .options(joinedload(StudyGroup.organizer), joinedload(StudyGroup.members))
        .join(GroupMember)
        .where(GroupMember.user_id == user.id)
        .order_by(StudyGroup.created_at.desc())
    )
    groups = result.unique().scalars().all()
    return [await _to_group_out(g, session) for g in groups]


@router.get("/{group_id}", response_model=StudyGroupOut)
async def get_group(
    group_id: str,
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    group = await get_group_or_404(group_id, session)
    member_ids = [m.user_id for m in group.members]
    if user.id not in member_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this group",
        )
    return await _to_group_out(group, session)


@router.put("/{group_id}", response_model=StudyGroupOut)
async def update_group(
    group_id: str,
    data: StudyGroupUpdate,
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    group = await get_group_or_404(group_id, session)

    if group.organizer_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the organizer can update the group",
        )

    if data.name is not None:
        group.name = data.name
    if data.description is not None:
        group.description = data.description
    if data.exam_date is not None:
        group.exam_date = data.exam_date

    await session.commit()
    await session.refresh(group)
    return await _to_group_out(group, session)


@router.delete("/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_group(
    group_id: str,
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    group = await get_group_or_404(group_id, session)

    if group.organizer_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the organizer can delete the group",
        )

    await session.delete(group)
    await session.commit()


@router.post("/{group_id}/join", response_model=GroupMemberOut)
async def join_group(
    group_id: str,
    invite_code: str,
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    group = await get_group_or_404(group_id, session)

    if group.invite_code != invite_code:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid invite code",
        )

    existing = await session.execute(
        select(GroupMember).where(
            GroupMember.group_id == group.id, GroupMember.user_id == user.id
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Already a member of this group",
        )

    membership = GroupMember(group_id=group.id, user_id=user.id, role="member")
    session.add(membership)
    await session.commit()
    await session.refresh(membership)

    return await _to_member_out(membership, session)


@router.get("/{group_id}/members", response_model=list[GroupMemberOut])
async def list_members(
    group_id: str,
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    group = await get_group_or_404(group_id, session)

    member_ids = [m.user_id for m in group.members]
    if user.id not in member_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a member of this group",
        )

    return [await _to_member_out(m, session) for m in group.members]


@router.delete("/{group_id}/members/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_member(
    group_id: str,
    member_id: str,
    user: User = Depends(CurrentUser),
    session: AsyncSession = Depends(get_db),
):
    group = await get_group_or_404(group_id, session)

    if group.organizer_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the organizer can remove members",
        )

    existing = await session.execute(
        select(GroupMember).where(
            GroupMember.group_id == group.id, GroupMember.user_id == member_id
        )
    )
    membership = existing.scalar_one_or_none()
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found in this group",
        )

    await session.delete(membership)
    await session.commit()


async def _to_group_out(group: StudyGroup, session: AsyncSession) -> StudyGroupOut:
    member_count = await get_member_count(str(group.id), session)
    return StudyGroupOut(
        id=group.id,
        name=group.name,
        description=group.description,
        invite_code=group.invite_code,
        exam_date=group.exam_date,
        organizer_id=group.organizer_id,
        organizer=UserPublic.model_validate(group.organizer) if group.organizer else None,
        member_count=member_count,
        created_at=group.created_at,
        updated_at=group.updated_at,
    )


async def _to_member_out(membership: GroupMember, session: AsyncSession) -> GroupMemberOut:
    user_result = await session.get(User, membership.user_id)
    user = user_result
    return GroupMemberOut(
        id=membership.id,
        group_id=membership.group_id,
        user_id=membership.user_id,
        role=membership.role,
        user=UserPublic.model_validate(user) if user else None,
        joined_at=membership.joined_at,
    )
