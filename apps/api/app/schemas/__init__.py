from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


# ============================================
# User Schemas
# ============================================


class UserBase(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_]+$")
    full_name: Optional[str] = Field(default=None, max_length=100)


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)
    university: Optional[str] = Field(default=None, max_length=100)
    year: Optional[int] = Field(default=None, ge=1, le=7)
    major: Optional[str] = Field(default=None, max_length=100)


class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, max_length=100)
    avatar_url: Optional[str] = Field(default=None)
    university: Optional[str] = Field(default=None, max_length=100)
    year: Optional[int] = Field(default=None, ge=1, le=7)
    major: Optional[str] = Field(default=None, max_length=100)


class UserOut(UserBase):
    id: UUID
    supabase_id: Optional[UUID]
    avatar_url: Optional[str]
    university: Optional[str]
    year: Optional[int]
    major: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class UserPublic(BaseModel):
    id: UUID
    username: str
    full_name: Optional[str]
    avatar_url: Optional[str]

    model_config = {"from_attributes": True}


# ============================================
# Study Group Schemas
# ============================================


class StudyGroupCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    exam_date: Optional[datetime] = None


class StudyGroupUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    exam_date: Optional[datetime] = None


class StudyGroupOut(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    invite_code: str
    exam_date: Optional[datetime]
    organizer_id: UUID
    organizer: Optional[UserPublic]
    member_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class GroupMemberOut(BaseModel):
    id: UUID
    group_id: UUID
    user_id: UUID
    role: str
    user: UserPublic
    joined_at: datetime

    model_config = {"from_attributes": True}


# ============================================
# Course Schemas
# ============================================


class CourseCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    code: Optional[str] = Field(default=None, max_length=20)
    exam_date: Optional[datetime] = None
    exam_weight: int = Field(default=100, ge=0, le=100)
    institution: Optional[str] = Field(default=None, max_length=100)


class CourseOut(BaseModel):
    id: UUID
    group_id: UUID
    name: str
    code: Optional[str]
    exam_date: Optional[datetime]
    exam_weight: int
    institution: Optional[str]
    topic_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


# ============================================
# Syllabus Schemas
# ============================================


class SyllabusTopic(BaseModel):
    id: str
    name: str
    subtopics: list[str] = Field(default_factory=list)
    week: Optional[int] = None
    weight: int = Field(ge=0, le=100)
    estimated_hours: float = Field(ge=0)


class ExamFormat(BaseModel):
    mcq_percentage: int = Field(default=40, ge=0, le=100)
    short_answer_percentage: int = Field(default=30, ge=0, le=100)
    essay_percentage: int = Field(default=30, ge=0, le=100)


class SyllabusParsed(BaseModel):
    course_name: str
    course_code: Optional[str] = None
    institution: Optional[str] = None
    topics: list[SyllabusTopic]
    exam_format: ExamFormat
    institution_format: Optional[str] = None
    total_weeks: int
    parsing_confidence: float = Field(ge=0, le=1)


class SyllabusOut(BaseModel):
    id: UUID
    course_id: UUID
    file_url: Optional[str]
    file_type: Optional[str]
    parsed_json: Optional[SyllabusParsed]
    parsing_status: str
    parsing_error: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


# ============================================
# Study Material Schemas
# ============================================


class StudyMaterialCreate(BaseModel):
    topic_id: str = Field(min_length=1)
    title: Optional[str] = Field(default=None, max_length=200)
    content_text: Optional[str] = None
    file_url: Optional[str] = None
    file_type: Optional[str] = Field(default=None, max_length=20)


class StudyMaterialOut(BaseModel):
    id: UUID
    topic_id: str
    course_id: UUID
    user_id: UUID
    title: Optional[str]
    content_text: Optional[str]
    file_url: Optional[str]
    file_type: Optional[str]
    user: Optional[UserPublic]
    created_at: datetime

    model_config = {"from_attributes": True}


# ============================================
# Schedule Schemas
# ============================================


class ScheduleGenerateRequest(BaseModel):
    group_id: UUID
    syllabus_parsed: SyllabusParsed
    exam_date: datetime
    weekly_availability: dict[str, list[str]] = Field(
        default_factory=lambda: {},
        description="e.g., {'Monday': ['morning', 'evening']}",
    )


class StudyScheduleOut(BaseModel):
    id: UUID
    group_id: UUID
    course_id: UUID
    topic_id: str
    scheduled_date: datetime
    session_type: str
    status: str
    course_name: Optional[str] = None
    topic_name: Optional[str] = None

    model_config = {"from_attributes": True}


# ============================================
# Study Session Schemas
# ============================================


class SessionCheckIn(BaseModel):
    session_id: UUID


class SessionOut(BaseModel):
    id: UUID
    group_id: UUID
    schedule_id: Optional[UUID]
    session_type: str
    status: str
    scheduled_start: Optional[datetime]
    actual_start: Optional[datetime]
    ended_at: Optional[datetime]
    quorum_required: int
    attendee_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


# ============================================
# Mock Exam Schemas
# ============================================


class ExamQuestion(BaseModel):
    id: str
    type: str  # mcq, short_answer, essay
    topic_id: str
    subtopic: Optional[str] = None
    text: str
    marks: int
    difficulty: str = "medium"
    mcq_options: Optional[list[str]] = None
    mcq_correct: Optional[int] = None
    model_answer: Optional[str] = None
    marking_rubric: Optional[str] = None


class ExamCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    duration_minutes: int = Field(ge=5, le=300)
    total_marks: int = Field(ge=1)
    questions: list[ExamQuestion]
    instructions: Optional[str] = None


class ExamOut(BaseModel):
    id: UUID
    session_id: UUID
    course_id: Optional[UUID]
    title: str
    duration_minutes: int
    total_marks: int
    questions_json: dict
    generation_status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ExamSubmit(BaseModel):
    answers: dict[str, str] = Field(..., description="Map of question_id -> answer")


class ExamAttemptOut(BaseModel):
    id: UUID
    exam_id: UUID
    user_id: UUID
    anonymous_id: str
    answers_json: dict
    is_submitted: bool
    total_score: Optional[float]
    started_at: Optional[datetime]
    submitted_at: Optional[datetime]

    model_config = {"from_attributes": True}


# ============================================
# Grading Schemas
# ============================================


class GradeSubmission(BaseModel):
    question_id: str
    marks_awarded: float
    max_marks: float
    comment: Optional[str] = Field(default=None, max_length=500)
    is_disputed: bool = False


class GradingSubmitRequest(BaseModel):
    grades: list[GradeSubmission]


class GradingAssignmentOut(BaseModel):
    id: UUID
    exam_id: UUID
    grader_id: UUID
    script_id: UUID
    assigned_at: datetime
    completed_at: Optional[datetime]
    is_complete: bool
    script_anonymous_id: Optional[str] = None

    model_config = {"from_attributes": True}


class ScriptForGrading(BaseModel):
    id: UUID
    anonymous_id: str
    questions: list[ExamQuestion]
    answers: dict[str, str]

    model_config = {"from_attributes": True}


# ============================================
# Brainstorm Schemas
# ============================================


class BrainstormVoteRequest(BaseModel):
    question_id: str
    vote_option: str


class BrainstormResult(BaseModel):
    question_id: str
    votes: dict[str, int]
    total_votes: int
    ai_answer: Optional[str] = None
    ai_explanation: Optional[str] = None
    is_resolved: bool = False


# ============================================
# Leaderboard Schemas
# ============================================


class LeaderboardEntry(BaseModel):
    rank: int
    user_id: UUID
    username: str
    full_name: Optional[str]
    avatar_url: Optional[str]
    total_score: float
    session_count: int
    streak: int
    badges: list[str] = Field(default_factory=list)
    is_current_user: bool = False

    model_config = {"from_attributes": True}


class UserStats(BaseModel):
    total_sessions: int
    completed_sessions: int
    average_score: float
    highest_score: float
    total_grading_completed: int
    grading_accuracy: float
    current_streak: int
    longest_streak: int
    badges_earned: int
    topic_coverage: dict[str, float] = Field(default_factory=dict)
    score_trend: list[dict] = Field(default_factory=list)


# ============================================
# Notification Schemas
# ============================================


class NotificationCreate(BaseModel):
    user_id: UUID
    type: str = Field(max_length=50)
    title: str = Field(max_length=200)
    body: Optional[str] = None
    data: Optional[dict] = None


class NotificationOut(BaseModel):
    id: UUID
    type: str
    title: str
    body: Optional[str]
    data: Optional[dict]
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ============================================
# Common Schemas
# ============================================


class PaginatedResponse(BaseModel):
    data: list
    meta: dict


class APIResponse(BaseModel):
    data: dict | list | None = None
    message: str = "Success"