import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class UUIDMixin:
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
    )


class User(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "users"

    supabase_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), unique=True, nullable=True, index=True
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    avatar_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    university: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    year: Mapped[Optional[int]] = mapped_column(nullable=True)
    major: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Relationships
    group_memberships: Mapped[list["GroupMember"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    owned_groups: Mapped[list["StudyGroup"]] = relationship(
        back_populates="organizer", foreign_keys="StudyGroup.organizer_id"
    )
    study_materials: Mapped[list["StudyMaterial"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    exam_attempts: Mapped[list["ExamAttempt"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    grading_assignments: Mapped[list["GradingAssignment"]] = relationship(
        back_populates="grader", cascade="all, delete-orphan"
    )
    grades: Mapped[list["Grade"]] = relationship(
        back_populates="grader", foreign_keys="Grade.grader_id", cascade="all, delete-orphan"
    )
    brainstorm_votes: Mapped[list["BrainstormVote"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    session_scores: Mapped[list["SessionScore"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    streaks: Mapped[list["UserStreak"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    badges: Mapped[list["Badge"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    notifications: Mapped[list["Notification"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    session_attendance: Mapped[list["SessionAttendance"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class StudyGroup(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "study_groups"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    invite_code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    exam_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    organizer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    # Relationships
    organizer: Mapped["User"] = relationship(back_populates="owned_groups", foreign_keys=[organizer_id])
    members: Mapped[list["GroupMember"]] = relationship(
        back_populates="group", cascade="all, delete-orphan"
    )
    courses: Mapped[list["Course"]] = relationship(
        back_populates="group", cascade="all, delete-orphan"
    )
    schedules: Mapped[list["StudySchedule"]] = relationship(
        back_populates="group", cascade="all, delete-orphan"
    )
    sessions: Mapped[list["StudySession"]] = relationship(
        back_populates="group", cascade="all, delete-orphan"
    )


class GroupMember(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "group_members"

    group_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("study_groups.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    role: Mapped[str] = mapped_column(String(20), default="member", nullable=False)

    # Relationships
    group: Mapped["StudyGroup"] = relationship(back_populates="members")
    user: Mapped["User"] = relationship(back_populates="group_memberships")

    __table_args__ = (UniqueConstraint("group_id", "user_id", name="uq_group_member"),)


class Course(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "courses"

    group_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("study_groups.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    code: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    exam_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    exam_weight: Mapped[int] = mapped_column(default=100, nullable=False)
    institution: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Relationships
    group: Mapped["StudyGroup"] = relationship(back_populates="courses")
    syllabi: Mapped[list["Syllabus"]] = relationship(
        back_populates="course", cascade="all, delete-orphan"
    )
    study_materials: Mapped[list["StudyMaterial"]] = relationship(
        back_populates="course", cascade="all, delete-orphan"
    )
    schedules: Mapped[list["StudySchedule"]] = relationship(
        back_populates="course", cascade="all, delete-orphan"
    )
    mock_exams: Mapped[list["MockExam"]] = relationship(
        back_populates="course", cascade="all, delete-orphan"
    )


class Syllabus(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "syllabi"

    course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), nullable=False
    )
    file_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    file_type: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    raw_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    parsed_json: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    parsing_status: Mapped[str] = mapped_column(
        String(20), default="pending", nullable=False
    )
    parsing_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    course: Mapped["Course"] = relationship(back_populates="syllabi")


class StudyMaterial(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "study_materials"

    topic_id: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    content_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    file_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    file_type: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    # Relationships
    course: Mapped["Course"] = relationship(back_populates="study_materials")
    user: Mapped["User"] = relationship(back_populates="study_materials")


class StudySchedule(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "study_schedules"

    group_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("study_groups.id", ondelete="CASCADE"), nullable=False
    )
    course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), nullable=False
    )
    topic_id: Mapped[str] = mapped_column(String(50), nullable=False)
    scheduled_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    session_type: Mapped[str] = mapped_column(String(20), default="study", nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="scheduled", nullable=False)

    # Relationships
    group: Mapped["StudyGroup"] = relationship(back_populates="schedules")
    course: Mapped["Course"] = relationship(back_populates="schedules")
    sessions: Mapped[list["StudySession"]] = relationship(
        back_populates="schedule", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint("group_id", "scheduled_date", "topic_id", name="uq_group_date_topic"),
    )


class StudySession(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "study_sessions"

    group_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("study_groups.id", ondelete="CASCADE"), nullable=False
    )
    schedule_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("study_schedules.id", ondelete="SET NULL"), nullable=True
    )
    session_type: Mapped[str] = mapped_column(String(20), default="study", nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="scheduled", nullable=False)
    scheduled_start: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    actual_start: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    quorum_required: Mapped[int] = mapped_column(default=2, nullable=False)

    # Relationships
    group: Mapped["StudyGroup"] = relationship(back_populates="sessions")
    schedule: Mapped[Optional["StudySchedule"]] = relationship(back_populates="sessions")
    attendance: Mapped[list["SessionAttendance"]] = relationship(
        back_populates="session", cascade="all, delete-orphan"
    )
    mock_exams: Mapped[list["MockExam"]] = relationship(
        back_populates="session", cascade="all, delete-orphan"
    )
    session_scores: Mapped[list["SessionScore"]] = relationship(
        back_populates="session", cascade="all, delete-orphan"
    )


class SessionAttendance(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "session_attendance"

    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("study_sessions.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    checked_in_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    session: Mapped["StudySession"] = relationship(back_populates="attendance")
    user: Mapped["User"] = relationship(back_populates="session_attendance")

    __table_args__ = (UniqueConstraint("session_id", "user_id", name="uq_session_attendance"),)


class MockExam(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "mock_exams"

    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("study_sessions.id", ondelete="CASCADE"), nullable=False
    )
    course_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("courses.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(nullable=False)
    total_marks: Mapped[int] = mapped_column(nullable=False)
    questions_json: Mapped[dict] = mapped_column(JSONB, nullable=False)
    model_answers_json: Mapped[dict] = mapped_column(JSONB, nullable=False)
    generation_status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    generation_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    session: Mapped["StudySession"] = relationship(back_populates="mock_exams")
    course: Mapped[Optional["Course"]] = relationship(back_populates="mock_exams")
    attempts: Mapped[list["ExamAttempt"]] = relationship(
        back_populates="exam", cascade="all, delete-orphan"
    )
    grading_assignments: Mapped[list["GradingAssignment"]] = relationship(
        back_populates="exam", cascade="all, delete-orphan"
    )
    brainstorm_votes: Mapped[list["BrainstormVote"]] = relationship(
        back_populates="exam", cascade="all, delete-orphan"
    )
    ai_adjudications: Mapped[list["AIAdjudication"]] = relationship(
        back_populates="exam", cascade="all, delete-orphan"
    )


class ExamAttempt(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "exam_attempts"

    exam_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("mock_exams.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    session_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("study_sessions.id", ondelete="SET NULL"), nullable=True
    )
    answers_json: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    anonymous_id: Mapped[str] = mapped_column(String(50), nullable=False)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    submitted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    time_remaining_seconds: Mapped[Optional[int]] = mapped_column(nullable=True)
    is_submitted: Mapped[bool] = mapped_column(default=False, nullable=False)
    total_score: Mapped[Optional[float]] = mapped_column(nullable=True)
    graded_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    exam: Mapped["MockExam"] = relationship(back_populates="attempts")
    user: Mapped["User"] = relationship(back_populates="exam_attempts")
    grading_assignments: Mapped[list["GradingAssignment"]] = relationship(
        back_populates="script", cascade="all, delete-orphan"
    )

    __table_args__ = (UniqueConstraint("exam_id", "user_id", name="uq_exam_attempt"),)


class GradingAssignment(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "grading_assignments"

    exam_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("mock_exams.id", ondelete="CASCADE"), nullable=False
    )
    grader_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    script_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("exam_attempts.id", ondelete="CASCADE"), nullable=False
    )
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    is_complete: Mapped[bool] = mapped_column(default=False, nullable=False)

    # Relationships
    exam: Mapped["MockExam"] = relationship(back_populates="grading_assignments")
    grader: Mapped["User"] = relationship(back_populates="grading_assignments")
    script: Mapped["ExamAttempt"] = relationship(back_populates="grading_assignments")
    grades: Mapped[list["Grade"]] = relationship(
        back_populates="assignment", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint("exam_id", "grader_id", "script_id", name="uq_grading_assignment"),
    )


class Grade(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "grades"

    assignment_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("grading_assignments.id", ondelete="CASCADE"), nullable=False
    )
    question_id: Mapped[str] = mapped_column(String(50), nullable=False)
    marks_awarded: Mapped[float] = mapped_column(nullable=False)
    max_marks: Mapped[float] = mapped_column(nullable=False)
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_disputed: Mapped[bool] = mapped_column(default=False, nullable=False)

    # Relationships
    assignment: Mapped["GradingAssignment"] = relationship(back_populates="grades")
    grader: Mapped["User"] = relationship(
        back_populates="grades", foreign_keys="Grade.grader_id"
    )


class BrainstormVote(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "brainstorm_votes"

    exam_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("mock_exams.id", ondelete="CASCADE"), nullable=False
    )
    question_id: Mapped[str] = mapped_column(String(50), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    vote_option: Mapped[str] = mapped_column(Text, nullable=False)

    # Relationships
    exam: Mapped["MockExam"] = relationship(back_populates="brainstorm_votes")
    user: Mapped["User"] = relationship(back_populates="brainstorm_votes")

    __table_args__ = (UniqueConstraint("exam_id", "question_id", "user_id", name="uq_brainstorm_vote"),)


class AIAdjudication(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "ai_adjudications"

    exam_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("mock_exams.id", ondelete="CASCADE"), nullable=False
    )
    question_id: Mapped[str] = mapped_column(String(50), nullable=False)
    ai_answer: Mapped[str] = mapped_column(Text, nullable=False)
    ai_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    ai_confidence: Mapped[float] = mapped_column(nullable=False)

    # Relationships
    exam: Mapped["MockExam"] = relationship(back_populates="ai_adjudications")


class SessionScore(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "session_scores"

    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("study_sessions.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    exam_score: Mapped[Optional[float]] = mapped_column(nullable=True)
    grading_bonus: Mapped[int] = mapped_column(default=0, nullable=False)
    brainstorm_bonus: Mapped[int] = mapped_column(default=0, nullable=False)
    streak_multiplier: Mapped[float] = mapped_column(default=1.0, nullable=False)
    total_score: Mapped[float] = mapped_column(nullable=False)
    rank: Mapped[Optional[int]] = mapped_column(nullable=True)

    # Relationships
    session: Mapped["StudySession"] = relationship(back_populates="session_scores")
    user: Mapped["User"] = relationship(back_populates="session_scores")

    __table_args__ = (UniqueConstraint("session_id", "user_id", name="uq_session_score"),)


class UserStreak(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "user_streaks"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    group_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("study_groups.id", ondelete="CASCADE"), nullable=False
    )
    current_streak: Mapped[int] = mapped_column(default=0, nullable=False)
    longest_streak: Mapped[int] = mapped_column(default=0, nullable=False)
    last_session_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="streaks")
    group: Mapped["StudyGroup"] = relationship()

    __table_args__ = (UniqueConstraint("user_id", "group_id", name="uq_user_streak"),)


class Badge(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "badges"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    group_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("study_groups.id", ondelete="CASCADE"), nullable=False
    )
    badge_type: Mapped[str] = mapped_column(String(50), nullable=False)
    earned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    session_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("study_sessions.id", ondelete="SET NULL"), nullable=True
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="badges")
    group: Mapped["StudyGroup"] = relationship()


class Notification(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "notifications"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    data: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    is_read: Mapped[bool] = mapped_column(default=False, nullable=False)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="notifications")

    __table_args__ = (
        UniqueConstraint("user_id", "type", "data", name="uq_notification_dedup"),
    )