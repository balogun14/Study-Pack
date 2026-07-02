from fastapi import APIRouter

from app.api.v1 import auth, brainstorms, courses, exams, grading, groups, leaderboard, notifications, schedules, sessions

v1_router = APIRouter()

v1_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
v1_router.include_router(groups.router, prefix="/groups", tags=["Groups"])
v1_router.include_router(courses.router, prefix="/courses", tags=["Courses"])
v1_router.include_router(schedules.router, prefix="/schedules", tags=["Schedules"])
v1_router.include_router(sessions.router, prefix="/sessions", tags=["Sessions"])
v1_router.include_router(exams.router, prefix="/exams", tags=["Exams"])
v1_router.include_router(grading.router, prefix="/grading", tags=["Grading"])
v1_router.include_router(brainstorms.router, prefix="/brainstorms", tags=["Brainstorms"])
v1_router.include_router(leaderboard.router, prefix="/leaderboard", tags=["Leaderboard"])
v1_router.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
