# StudyPack Implementation Plan
## AI-Powered Collaborative Study & Peer-Graded Exam Platform

**Version:** 1.0  
**Date:** April 2026  
**Status:** Draft for Implementation  
**Audience:** Founders / Dev Team / Open Source Contributors

---

## 1. Project Overview

StudyPack is a mobile-first academic platform that transforms how university students prepare for exams through:
- AI-powered syllabus parsing and intelligent scheduling
- AI-generated mock exams from student notes + syllabi
- Anonymous peer grading with AI adjudication
- Gamified leaderboard and progress tracking
- Social study group dynamics

---

## 2. Design Read & System Selection

**Design Read:** *"Reading this as: Mobile-first educational SaaS for university study groups, with a clean/calm/editorial language, leaning toward a custom Tailwind + Motion design system with editorial typography, generous whitespace, and purposeful motion."*

**Dial Settings:**
- **DESIGN_VARIANCE:** 6 (editorial asymmetry, asymmetric grids for dashboards)
- **MOTION_INTENSITY:** 5 (meaningful transitions, exam timer, grading flow)
- **VISUAL_DENSITY:** 4 (balanced - dashboards need density, study views need calm)

**Design System:** Custom Tailwind v4 + Motion (Framer Motion) + shadcn/ui primitives  
**Typography:** Geist Sans + Geist Mono (editorial, technical, clean)  
**Color Philosophy:** Single accent (Emerald #10B981), neutral Zinc scale, WCAG AA contrast

---

## 3. Technical Architecture

### 3.1 Tech Stack

| Layer | Technology | Rationale |
|-------|-----------|-----------|
| **Frontend** | React Native (Expo) + Expo Router | True mobile-first, Expo Router for file-based routing, native performance |
| **Backend** | FastAPI (Python) + PostgreSQL | FastAPI for AI integration, PostgreSQL for relational data |
| **Real-time** | Supabase Realtime (WebSockets) | Live exam sessions, brainstorm voting, presence |
| **Auth** | Supabase Auth (Google, Apple, Email) | Managed auth, social login, row-level security |
| **Database** | PostgreSQL (Supabase) + S3 (Supabase Storage) | Relational data + file storage (syllabi, notes, scripts) |
| **AI Layer** | Anthropic Claude API (Haiku/Sonnet) | Syllabus parsing, exam generation, answer adjudication |
| **Notifications** | Expo Push Notifications + Supabase Functions | Push notifications for sessions, grading reminders |
| **Real-time Sync** | Supabase Realtime + React Query | Optimistic updates, live exam sync |

### 3.2 Project Structure

```
study-pack/
├── apps/
│   ├── mobile/                 # Expo React Native app
│   │   ├── app/                # Expo Router file-based routing
│   │   │   ├── (auth)/         # Auth stack (login, signup, onboarding)
│   │   │   ├── (app)/          # Main app stack (tabs)
│   │   │   │   ├── index.tsx   # Home/Dashboard
│   │   │   │   ├── groups/     # Study groups
│   │   │   │   ├── schedule/   # Timetable/Calendar
│   │   │   │   ├── exams/      # Mock exams & grading
│   │   │   │   ├── leaderboard/# Leaderboard & stats
│   │   │   │   └── profile/    # Profile & settings
│   │   │   └── +not-found.tsx
│   │   ├── components/         # Shared UI components
│   │   │   ├── ui/             # shadcn/ui primitives (Button, Card, etc.)
│   │   │   ├── forms/          # Form components
│   │   │   ├── exam/           # Exam-specific components
│   │   │   ├── grading/        # Grading UI components
│   │   │   └── leaderboard/    # Leaderboard components
│   │   ├── lib/                # Utilities, hooks, constants
│   │   │   ├── api/            # API client (TanStack Query)
│   │   │   ├── auth/           # Auth helpers
│   │   │   ├── hooks/          # Custom hooks
│   │   │   ├── motion/         # Motion variants, presets
│   │   │   ├── supabase/       # Supabase client
│   │   │   └── utils/          # Helpers, formatters
│   │   ├── hooks/              # Custom React hooks
│   │   ├── stores/             # Zustand stores (auth, group, exam session)
│   │   ├── types/              # TypeScript types
│   │   ├── constants/          # Constants, enums, config
│   │   └── assets/             # Fonts, images, animations
│   │
│   └── api/                    # FastAPI Backend
│       ├── app/
│       │   ├── api/            # API routes
│       │   │   ├── v1/
│       │   │   │   ├── auth/
│       │   │   │   ├── groups/
│       │   │   │   ├── courses/
│       │   │   │   ├── syllabi/
│       │   │   │   ├── schedules/
│       │   │   │   ├── sessions/
│       │   │   │   ├── exams/
│       │   │   │   ├── grading/
│       │   │   │   ├── leaderboard/
│       │   │   │   └── notifications/
│       │   ├── core/           # Config, security, database
│       │   ├── models/         # SQLAlchemy models
│       │   ├── schemas/        # Pydantic schemas
│       │   ├── services/       # Business logic
│       │   │   ├── ai/         # AI services (syllabus, exam, grading)
│       │   │   ├── scheduling/ # Scheduling engine
│       │   │   ├── grading/    # Grading logic
│       │   │   └── notifications/
│       │   ├── tasks/          # Background tasks (Celery/BackgroundTasks)
│       │   └── websocket/      # WebSocket handlers
│       ├── tests/
│       ├── alembic/            # Migrations
│       └── pyproject.toml
│
├── packages/
│   ├── shared/                 # Shared types, constants, utilities
│   │   ├── types/              # Shared TypeScript/Python types
│   │   ├── constants/          # Shared constants
│   │   └── validators/         # Shared validation schemas
│   └── ui/                     # Shared UI components (web + mobile)
│
├── docs/
│   ├── architecture/           # Architecture decisions (ADRs)
│   ├── api/                    # API documentation (OpenAPI)
│   ├── design/                 # Design system docs
│   └── contributing/           # Contribution guidelines
│
├── .github/
│   ├── workflows/              # CI/CD pipelines
│   └── ISSUE_TEMPLATE/
│
├── docker-compose.yml
├── turbo.json                  # Turborepo config
├── package.json                # Root package.json
└── README.md
```

---

## 4. Database Schema (PostgreSQL)

```sql
-- Users & Auth
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    supabase_id UUID UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    username TEXT UNIQUE NOT NULL,
    full_name TEXT,
    avatar_url TEXT,
    university TEXT,
    year INTEGER,
    major TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Study Groups
CREATE TABLE study_groups (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    description TEXT,
    invite_code TEXT UNIQUE NOT NULL,
    organizer_id UUID REFERENCES users(id),
    exam_date DATE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE group_members (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    group_id UUID REFERENCES study_groups(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    role TEXT DEFAULT 'member', -- 'organizer', 'member'
    joined_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(group_id, user_id)
);

-- Courses & Syllabi
CREATE TABLE courses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    group_id UUID REFERENCES study_groups(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    code TEXT,
    exam_date DATE,
    exam_weight INTEGER DEFAULT 100,
    institution TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE syllabi (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    course_id UUID REFERENCES courses(id) ON DELETE CASCADE,
    file_url TEXT,
    file_type TEXT, -- 'pdf', 'image', 'text'
    raw_text TEXT,
    parsed_json JSONB, -- Parsed syllabus structure
    parsing_status TEXT DEFAULT 'pending', -- 'pending', 'processing', 'completed', 'failed'
    parsing_error TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Syllabus Parsed Structure
-- parsed_json: {
--   "topics": [
--     {"id": "t1", "name": "Introduction to ML", "subtopics": [...], "week": 1, "weight": 10, "est_hours": 3},
--     {"id": "t2", "name": "Supervised Learning", "subtopics": [...], "week": 2, "weight": 20, "est_hours": 5}
--   ],
--   "exam_format": {"mcq": 40, "short_answer": 30, "essay": 30},
--   "institution_format": "university_name"
-- }

-- Study Materials (Notes)
CREATE TABLE study_materials (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    topic_id TEXT NOT NULL, -- References syllabi.parsed_json.topics.id
    course_id UUID REFERENCES courses(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    title TEXT,
    content_text TEXT,
    file_url TEXT,
    file_type TEXT, -- 'pdf', 'image', 'text'
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Study Schedule
CREATE TABLE study_schedules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    group_id UUID REFERENCES study_groups(id) ON DELETE CASCADE,
    course_id UUID REFERENCES courses(id) ON DELETE CASCADE,
    topic_id TEXT NOT NULL,
    scheduled_date DATE NOT NULL,
    session_type TEXT DEFAULT 'study', -- 'study', 'exam_session'
    status TEXT DEFAULT 'scheduled', -- 'scheduled', 'in_progress', 'completed', 'skipped'
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Study Sessions
CREATE TABLE study_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    group_id UUID REFERENCES study_groups(id) ON DELETE CASCADE,
    schedule_id UUID REFERENCES study_schedules(id),
    session_type TEXT DEFAULT 'study', -- 'study', 'exam'
    status TEXT DEFAULT 'scheduled', -- 'scheduled', 'check_in', 'in_progress', 'exam_active', 'grading', 'completed'
    scheduled_start TIMESTAMPTZ,
    actual_start TIMESTAMPTZ,
    ended_at TIMESTAMPTZ,
    quorum_required INTEGER DEFAULT 2,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE session_attendance (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES study_sessions(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    checked_in_at TIMESTAMPTZ,
    UNIQUE(session_id, user_id)
);

-- Mock Exams
CREATE TABLE mock_exams (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES study_sessions(id) ON DELETE CASCADE,
    course_id UUID REFERENCES courses(id),
    title TEXT,
    duration_minutes INTEGER,
    total_marks INTEGER,
    questions_json JSONB, -- Full exam structure
    model_answers_json JSONB,
    generation_status TEXT DEFAULT 'pending', -- 'pending', 'generating', 'completed', 'failed'
    generation_error TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Exam Questions Structure
-- questions_json: {
--   "questions": [
--     {"id": "q1", "type": "mcq", "text": "...", "options": [...], "correct": 0, "marks": 5, "topic_id": "t1"},
--     {"id": "q2", "type": "short_answer", "text": "...", "marks": 10, "topic_id": "t1"},
--     {"id": "q3", "type": "essay", "text": "...", "marks": 20, "topic_id": "t2"}
--   ],
--   "instructions": "Answer all questions. Time: 60 minutes."
-- }

-- Exam Attempts (Student Scripts)
CREATE TABLE exam_attempts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    exam_id UUID REFERENCES mock_exams(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    session_id UUID REFERENCES study_sessions(id),
    answers_json JSONB, -- { "q1": "answer", "q2": "answer" }
    anonymous_id TEXT, -- e.g., "Eagle 7"
    started_at TIMESTAMPTZ,
    submitted_at TIMESTAMPTZ,
    time_remaining_seconds INTEGER,
    is_submitted BOOLEAN DEFAULT FALSE,
    total_score DECIMAL(5,2),
    graded_at TIMESTAMPTZ,
    UNIQUE(exam_id, user_id)
);

-- Peer Grading Assignments
CREATE TABLE grading_assignments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    exam_id UUID REFERENCES mock_exams(id) ON DELETE CASCADE,
    grader_id UUID REFERENCES users(id) ON DELETE CASCADE,
    script_id UUID REFERENCES exam_attempts(id) ON DELETE CASCADE,
    assigned_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    is_complete BOOLEAN DEFAULT FALSE,
    UNIQUE(exam_id, grader_id, script_id)
);

-- Grades
CREATE TABLE grades (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    assignment_id UUID REFERENCES grading_assignments(id) ON DELETE CASCADE,
    question_id TEXT NOT NULL,
    marks_awarded DECIMAL(5,2),
    max_marks DECIMAL(5,2),
    comment TEXT,
    is_disputed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Brainstorm Votes
CREATE TABLE brainstorm_votes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    exam_id UUID REFERENCES mock_exams(id) ON DELETE CASCADE,
    question_id TEXT NOT NULL,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    vote_option TEXT, -- The answer text they voted for
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(exam_id, question_id, user_id)
);

-- AI Adjudication
CREATE TABLE ai_adjudications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    exam_id UUID REFERENCES mock_exams(id) ON DELETE CASCADE,
    question_id TEXT NOT NULL,
    ai_answer TEXT,
    ai_explanation TEXT,
    ai_confidence DECIMAL(3,2),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Final Scores & Leaderboard
CREATE TABLE session_scores (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES study_sessions(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    exam_score DECIMAL(5,2),
    grading_bonus INTEGER DEFAULT 0,
    brainstorm_bonus INTEGER DEFAULT 0,
    streak_multiplier DECIMAL(3,2) DEFAULT 1.0,
    total_score DECIMAL(7,2),
    rank INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(session_id, user_id)
);

CREATE TABLE user_streaks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    group_id UUID REFERENCES study_groups(id) ON DELETE CASCADE,
    current_streak INTEGER DEFAULT 0,
    longest_streak INTEGER DEFAULT 0,
    last_session_date DATE,
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, group_id)
);

CREATE TABLE badges (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    group_id UUID REFERENCES study_groups(id) ON DELETE CASCADE,
    badge_type TEXT NOT NULL, -- 'first_blood', 'early_bird', 'hawk_eye', 'grind_season', 'top_of_class'
    earned_at TIMESTAMPTZ DEFAULT NOW(),
    session_id UUID REFERENCES study_sessions(id)
);

-- Notifications
CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    type TEXT NOT NULL, -- 'session_reminder', 'grading_due', 'score_released', 'leaderboard_change'
    title TEXT NOT NULL,
    body TEXT,
    data JSONB,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_study_schedules_group_date ON study_schedules(group_id, scheduled_date);
CREATE INDEX idx_exam_attempts_session ON exam_attempts(session_id);
CREATE INDEX idx_grading_assignments_grader ON grading_assignments(grader_id, is_complete);
CREATE INDEX idx_notifications_user_unread ON notifications(user_id, is_read);
```

---

## 5. API Specification (FastAPI)

### 5.1 Core Endpoints

```
# Authentication
POST   /api/v1/auth/register
POST   /api/v1/auth/login
POST   /api/v1/auth/refresh
POST   /api/v1/auth/logout
GET    /api/v1/auth/me
PUT    /api/v1/auth/me

# Study Groups
POST   /api/v1/groups
GET    /api/v1/groups
GET    /api/v1/groups/{group_id}
PUT    /api/v1/groups/{group_id}
DELETE /api/v1/groups/{group_id}
POST   /api/v1/groups/{group_id}/join/{invite_code}
GET    /api/v1/groups/{group_id}/members
DELETE /api/v1/groups/{group_id}/members/{user_id}

# Courses & Syllabi
POST   /api/v1/groups/{group_id}/courses
GET    /api/v1/groups/{group_id}/courses
GET    /api/v1/courses/{course_id}
PUT    /api/v1/courses/{course_id}
DELETE /api/v1/courses/{course_id}
POST   /api/v1/courses/{course_id}/syllabus
GET    /api/v1/syllabi/{syllabus_id}
POST   /api/v1/syllabi/{syllabus_id}/parse

# Study Materials
POST   /api/v1/courses/{course_id}/topics/{topic_id}/materials
GET    /api/v1/courses/{course_id}/topics/{topic_id}/materials
DELETE /api/v1/materials/{material_id}

# Scheduling
POST   /api/v1/groups/{group_id}/schedule/generate
GET    /api/v1/groups/{group_id}/schedule
GET    /api/v1/users/me/schedule
PUT    /api/v1/schedules/{schedule_id}

# Study Sessions
POST   /api/v1/groups/{group_id}/sessions
GET    /api/v1/groups/{group_id}/sessions
GET    /api/v1/sessions/{session_id}
POST   /api/v1/sessions/{session_id}/check-in
POST   /api/v1/sessions/{session_id}/start
POST   /api/v1/sessions/{session_id}/end

# Mock Exams
POST   /api/v1/sessions/{session_id}/exams/generate
GET    /api/v1/exams/{exam_id}
GET    /api/v1/exams/{exam_id}/questions
POST   /api/v1/exams/{exam_id}/start
POST   /api/v1/exams/{exam_id}/submit
GET    /api/v1/exams/{exam_id}/attempt

# Grading
POST   /api/v1/exams/{exam_id}/grading/assign
GET    /api/v1/exams/{exam_id}/grading/assignments
GET    /api/v1/grading/assignments/{assignment_id}/script
POST   /api/v1/grading/assignments/{assignment_id}/submit
POST   /api/v1/grading/assignments/{assignment_id}/dispute

# Brainstorm & AI Adjudication
POST   /api/v1/exams/{exam_id}/brainstorm/vote
GET    /api/v1/exams/{exam_id}/brainstorm/results
POST   /api/v1/exams/{exam_id}/adjudicate

# Leaderboard & Scores
GET    /api/v1/groups/{group_id}/leaderboard
GET    /api/v1/groups/{group_id}/leaderboard/me
GET    /api/v1/users/me/stats
GET    /api/v1/sessions/{session_id}/scores

# Notifications
GET    /api/v1/notifications
PUT    /api/v1/notifications/{notification_id}/read
PUT    /api/v1/notifications/read-all

# WebSocket Events
WS     /ws/sessions/{session_id}        # Live session updates
WS     /ws/exams/{exam_id}              # Live exam timer, submissions
WS     /ws/grading/{exam_id}            # Live grading progress
WS     /ws/brainstorm/{exam_id}         # Live brainstorm voting
WS     /ws/groups/{group_id}            # Group notifications, presence
```

---

## 6. AI Service Specifications

### 6.1 Syllabus Parser Service

```python
# services/ai/syllabus_parser.py
class SyllabusParser:
    SYSTEM_PROMPT = """
    You are an expert academic syllabus parser. Extract structured data from university course syllabi.
    
    Output JSON schema:
    {
        "course_name": "string",
        "course_code": "string|null",
        "institution": "string|null",
        "topics": [
            {
                "id": "string",           // e.g., "t1", "t2"
                "name": "string",
                "subtopics": ["string"],
                "week": "integer|null",   // Week number in semester
                "weight": "integer",      // Exam weight percentage (0-100)
                "estimated_hours": "float" // Estimated study hours
            }
        ],
        "exam_format": {
            "mcq_percentage": "integer",
            "short_answer_percentage": "integer",
            "essay_percentage": "integer"
        },
        "institution_format": "string|null",
        "total_weeks": "integer",
        "parsing_confidence": "float"     // 0.0-1.0
    }
    """
    
    async def parse(self, file_content: bytes, file_type: str) -> SyllabusParseResult:
        # 1. Extract text from PDF/image/text
        # 2. Call Claude with system prompt + extracted text
        # 3. Validate JSON schema
        # 4. Return structured result with confidence score
```

### 6.2 Mock Exam Generator

```python
# services/ai/exam_generator.py
class ExamGenerator:
    SYSTEM_PROMPT = """
    You are an expert university professor creating mock exams.
    
    Context provided:
    1. Syllabus topics with weights
    2. Student-uploaded notes per topic (RAG context)
    3. Institution exam format guidelines
    4. Course level (Year 1/2/3/Postgrad)
    
    Generate a mock exam as structured JSON:
    {
        "title": "Mock Exam - Machine Learning - Session 3",
        "duration_minutes": 90,
        "total_marks": 100,
        "instructions": "string",
        "questions": [
            {
                "id": "q1",
                "type": "mcq|short_answer|essay",
                "topic_id": "t1",
                "subtopic": "string",
                "text": "string",
                "marks": 10,
                "difficulty": "easy|medium|hard",
                "mcq_options": ["A", "B", "C", "D"] | null,
                "mcq_correct": 0 | null,
                "model_answer": "string",           // For grading reference
                "marking_rubric": "string"          // Key points for grading
            }
        ]
    }
    
    Rules:
    - Distribute questions across topics by weight
    - Match institution's question style
    - Calibrate difficulty to course level
    - Include marking rubrics for peer grading
    """
    
    async def generate(self, context: ExamGenerationContext) -> MockExam:
        # 1. Retrieve syllabus topics + weights
        # 2. Retrieve student notes for relevant topics (RAG)
        # 3. Retrieve institution format guidelines if available
        # 4. Build prompt with all context
        # 5. Call Claude with structured output
        # 6. Validate and store
```

### 6.3 AI Answer Adjudication

```python
# services/ai/adjudicator.py
class AnswerAdjudicator:
    SYSTEM_PROMPT = """
    You are an expert academic adjudicator. Review a disputed exam answer.
    
    Context:
    - Question text and marking rubric
    - Student's answer (anonymous)
    - Peer grader's marks and comment
    - Group brainstorm votes (if any)
    
    Provide:
    {
        "correct_answer": "string",
        "explanation": "string",           // Why this is correct
        "marks_awarded": "float",          // 0 to max_marks
        "confidence": "float",             // 0.0 to 1.0
        "overrides_peer": "boolean"        // True if peer was wrong
    }
    
    Be authoritative but fair. This is the FINAL answer.
    """
```

---

## 7. Mobile App Architecture (Expo + React Native)

### 7.1 Navigation Structure (Expo Router)

```
app/
├── (auth)/
│   ├── _layout.tsx
│   ├── index.tsx           # Welcome / Landing
│   ├── login.tsx
│   ├── register.tsx
│   ├── onboarding/         # Multi-step onboarding
│   │   ├── university.tsx
│   │   ├── courses.tsx
│   │   └── study-habits.tsx
│   └── forgot-password.tsx
│
├── (app)/
│   ├── _layout.tsx         # Tab layout
│   ├── index.tsx           # Dashboard/Home
│   ├── groups/
│   │   ├── index.tsx       # Group list
│   │   ├── create.tsx
│   │   ├── [id]/
│   │   │   ├── index.tsx   # Group dashboard
│   │   │   ├── courses.tsx
│   │   │   ├── members.tsx
│   │   │   ├── settings.tsx
│   │   │   └── invite.tsx
│   ├── schedule/
│   │   ├── index.tsx       # Calendar view
│   │   ├── today.tsx       # Today's tasks
│   │   └── [date].tsx      # Day detail
│   ├── exams/
│   │   ├── index.tsx       # Upcoming/Past exams
│   │   ├── [id]/
│   │   │   ├── index.tsx   # Exam detail
│   │   │   ├── take.tsx    # Taking exam (timer)
│   │   │   ├── grading.tsx # Grading interface
│   │   │   ├── brainstorm.tsx
│   │   │   └── results.tsx
│   ├── leaderboard/
│   │   ├── index.tsx       # Group leaderboard
│   │   ├── [groupId].tsx
│   │   └── me.tsx          # My stats
│   └── profile/
│       ├── index.tsx
│       ├── settings.tsx
│       ├── badges.tsx
│       └── notifications.tsx
│
└── +not-found.tsx
```

### 7.2 State Management

```typescript
// stores/authStore.ts
import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface AuthState {
  user: User | null;
  session: Session | null;
  isLoading: boolean;
  signIn: (email: string, password: string) => Promise<void>;
  signUp: (data: SignUpData) => Promise<void>;
  signOut: () => Promise<void>;
  setUser: (user: User | null) => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      session: null,
      isLoading: true,
      // ... actions
    }),
    { name: 'auth-storage', partialize: (state) => ({ user: state.user }) }
  )
);

// stores/groupStore.ts
interface GroupState {
  currentGroup: StudyGroup | null;
  groups: StudyGroup[];
  schedule: StudySchedule[];
  sessions: StudySession[];
  // ... actions
}

// stores/examSessionStore.ts (ephemeral, not persisted)
interface ExamSessionState {
  currentExam: MockExam | null;
  attempt: ExamAttempt | null;
  timer: { remaining: number; isRunning: boolean };
  answers: Record<string, string>;
  // ... actions
}
```

### 7.3 Key Components

```typescript
// components/exam/ExamTimer.tsx
import { motion, useMotionValue, useSpring } from 'motion/react';

export function ExamTimer({ durationSeconds, onTimeUp }: ExamTimerProps) {
  const time = useMotionValue(durationSeconds);
  const displayTime = useSpring(time, { stiffness: 100, damping: 20 });
  
  // Countdown logic with useEffect
  // Warn at 10 min, 5 min, 1 min with color changes
  // Pulse animation when < 1 minute
}

// components/grading/AnonymousScriptCard.tsx
export function AnonymousScriptCard({ script, onGrade }: ScriptCardProps) {
  // Shows anonymous ID: "Falcon 7"
  // Question-by-question grading interface
  // Mark input + comment + dispute flag
}

// components/leaderboard/LeaderboardCard.tsx
import { motion } from 'motion/react';

export function LeaderboardCard({ user, rank, isCurrentUser }: Props) {
  // Animated rank changes
  // Streak fire animation
  // Badge display
}
```

### 7.4 Design System (Tailwind v4 + Custom)

```css
/* app/global.css */
@import "tailwindcss";

@theme {
  --color-primary: #10B981;      /* Emerald */
  --color-primary-hover: #059669;
  --color-primary-light: #D1FAE5;
  --color-accent: #10B981;
  
  --color-zinc-50: #FAFAFA;
  --color-zinc-100: #F4F4F5;
  --color-zinc-900: #18181B;
  --color-zinc-950: #09090B;
  
  --font-sans: "Geist", system-ui, sans-serif;
  --font-mono: "Geist Mono", monospace;
  
  --radius-sm: 0.375rem;
  --radius-md: 0.5rem;
  --radius-lg: 0.75rem;
  --radius-xl: 1rem;
  --radius-2xl: 1.5rem;
  
  --shadow-soft: 0 2px 8px rgb(0 0 0 / 0.08);
  --shadow-card: 0 4px 16px rgb(0 0 0 / 0.1);
  --shadow-elevated: 0 8px 32px rgb(0 0 0 / 0.12);
}

@layer base {
  * { @apply border-zinc-200 dark:border-zinc-800; }
  body { @apply bg-zinc-50 dark:bg-zinc-950 text-zinc-900 dark:text-zinc-100; }
}
```

```typescript
// lib/motion/variants.ts
export const pageTransition = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0 },
  exit: { opacity: 0, y: -20 },
  transition: { duration: 0.3, ease: [0.16, 1, 0.3, 1] }
};

export const cardHover = {
  whileHover: { y: -4, boxShadow: '0 12px 32px rgb(0 0 0 / 0.12)' },
  whileTap: { scale: 0.98 },
  transition: { type: 'spring', stiffness: 300, damping: 20 }
};

export const examTimerPulse = {
  animate: { scale: [1, 1.02, 1] },
  transition: { duration: 1, repeat: Infinity, ease: 'easeInOut' }
};
```

---

## 8. Real-time Architecture (Supabase Realtime)

### 8.1 Channels & Events

```typescript
// lib/supabase/realtime.ts
export const REALTIME_CHANNELS = {
  session: (sessionId: string) => `session:${sessionId}`,
  exam: (examId: string) => `exam:${examId}`,
  grading: (examId: string) => `grading:${examId}`,
  brainstorm: (examId: string) => `brainstorm:${examId}`,
  group: (groupId: string) => `group:${groupId}`,
  notifications: (userId: string) => `notifications:${userId}`,
} as const;

// Event types
export type RealtimeEvent =
  | { type: 'session.status_changed'; payload: { sessionId: string; status: string } }
  | { type: 'session.check_in'; payload: { sessionId: string; userId: string; userName: string } }
  | { type: 'exam.started'; payload: { examId: string; duration: number } }
  | { type: 'exam.submitted'; payload: { examId: string; userId: string; anonymousId: string } }
  | { type: 'exam.time_warning'; payload: { examId: string; remainingMinutes: number } }
  | { type: 'grading.assigned'; payload: { examId: string; graderId: string; scriptId: string } }
  | { type: 'grading.completed'; payload: { examId: string; scriptId: string; graderId: string } }
  | { type: 'brainstorm.vote_cast'; payload: { examId: string; questionId: string; votes: Record<string, number> } }
  | { type: 'brainstorm.ai_revealed'; payload: { examId: string; questionId: string; answer: AIAdjudication } }
  | { type: 'leaderboard.updated'; payload: { groupId: string; rankings: LeaderboardEntry[] } }
  | { type: 'notification.new'; payload: Notification };
```

### 8.2 Client Hooks

```typescript
// hooks/useRealtimeSession.ts
export function useRealtimeSession(sessionId: string) {
  const [status, setStatus] = useState<SessionStatus>('scheduled');
  const [attendees, setAttendees] = useState<Attendee[]>([]);
  
  useEffect(() => {
    const channel = supabase.channel(REALTIME_CHANNELS.session(sessionId));
    
    channel
      .on('broadcast', { event: 'session.status_changed' }, (payload) => {
        setStatus(payload.payload.status);
      })
      .on('broadcast', { event: 'session.check_in' }, (payload) => {
        setAttendees(prev => [...prev, payload.payload]);
      })
      .subscribe();
    
    return () => { supabase.removeChannel(channel); };
  }, [sessionId]);
  
  return { status, attendees };
}
```

---

## 9. Background Jobs & Scheduling

### 9.1 Job Queue (Celery + Redis)

```python
# tasks/syllabus_tasks.py
@celery.task(bind=True, max_retries=3)
def parse_syllabus_task(self, syllabus_id: str):
    syllabus = db.query(Syllabus).get(syllabus_id)
    try:
        syllabus.parsing_status = 'processing'
        db.commit()
        
        result = await syllabus_parser.parse(syllabus.file_url, syllabus.file_type)
        
        syllabus.parsed_json = result.dict()
        syllabus.parsing_status = 'completed'
        db.commit()
        
        # Trigger schedule generation
        generate_schedule_task.delay(syllabus.course_id)
    except Exception as e:
        syllabus.parsing_status = 'failed'
        syllabus.parsing_error = str(e)
        db.commit()
        raise self.retry(exc=e, countdown=60)

# tasks/exam_tasks.py
@celery.task
def generate_mock_exam_task(exam_id: str):
    exam = db.query(MockExam).get(exam_id)
    context = build_exam_context(exam)
    result = await exam_generator.generate(context)
    exam.questions_json = result.questions_json
    exam.model_answers_json = result.model_answers_json
    exam.generation_status = 'completed'
    db.commit()
    
    # Notify group via realtime
    notify_exam_ready.delay(exam.session_id)

# tasks/notification_tasks.py
@celery.task
def send_session_reminders():
    # 30 min before session
    upcoming = db.query(StudySession).filter(
        StudySession.scheduled_start.between(now, now + 30min),
        StudySession.status == 'scheduled'
    ).all()
    for session in upcoming:
        for member in session.group.members:
            send_push_notification(member.user_id, "Session starting in 30 min!")

@celery.task
def send_grading_reminders():
    # 24 hours after exam
    pending = db.query(GradingAssignment).filter(
        GradingAssignment.is_complete == False,
        GradingAssignment.assigned_at < now - 24hours
    ).all()
    for assignment in pending:
        send_push_notification(assignment.grader_id, "You have scripts to grade!")
```

---

## 10. Implementation Phases

### Phase 1: Foundation (Weeks 1-4) - MVP Core

| Week | Deliverables |
|------|-------------|
| 1 | Project setup (Turborepo, Expo, FastAPI, Supabase), Auth, DB schema, CI/CD |
| 2 | Group creation, invite system, course/syllabus upload, basic parsing |
| 3 | Syllabus parser AI integration, schedule generation algorithm |
| 4 | Study session check-in, basic dashboard, mobile navigation |

**Milestone:** Group can create course, upload syllabus, get schedule, check into sessions

### Phase 2: Exam Engine (Weeks 5-8)

| Week | Deliverables |
|------|-------------|
| 5 | Mock exam generator (MCQ only), exam session UI, timer |
| 6 | Exam submission, anonymous script shuffle, grading assignment |
| 7 | Peer grading interface (marking, comments, dispute flags) |
| 8 | Brainstorm voting, AI adjudication, score calculation |

**Milestone:** Full exam cycle: generate → sit → grade → brainstorm → AI reveal → score

### Phase 3: Gamification & Polish (Weeks 9-12)

| Week | Deliverables |
|------|-------------|
| 9 | Leaderboard, streaks, badges, scoring system |
| 10 | Progress analytics (topic coverage, score trends) |
| 11 | Push notifications, email reminders, onboarding flow |
| 12 | Performance optimization, testing, documentation, beta release |

**Milestone:** Production-ready beta for TestFlight/Play Console internal testing

### Phase 4: Open Source Prep (Weeks 13-16)

| Week | Deliverables |
|------|-------------|
| 13 | Comprehensive README, CONTRIBUTING.md, CODE_OF_CONDUCT.md |
| 14 | API documentation (OpenAPI/Swagger), architecture docs (ADRs) |
| 15 | Docker Compose for local dev, GitHub Actions CI/CD |
| 16 | Demo deployment, contributor onboarding, v1.0 release |

---

## 11. Open Source Documentation Structure

```
docs/
├── README.md                    # Project overview, quick start
├── CONTRIBUTING.md              # Contribution guidelines
├── CODE_OF_CONDUCT.md           # Community standards
├── LICENSE                      # MIT License
├── architecture/
│   ├── ADR-001-tech-stack.md
│   ├── ADR-002-database-design.md
│   ├── ADR-003-realtime-architecture.md
│   ├── ADR-004-ai-integration.md
│   └── ADR-005-mobile-architecture.md
├── api/
│   ├── openapi.yaml             # OpenAPI 3.0 spec
│   └── endpoints/               # Per-endpoint documentation
├── development/
│   ├── getting-started.md       # Local dev setup
│   ├── docker-setup.md
│   ├── database-migrations.md
│   ├── testing-guide.md
│   └── debugging.md
├── deployment/
│   ├── production.md
│   ├── staging.md
│   ├── environment-variables.md
│   └── monitoring.md
├── design/
│   ├── design-system.md         # Colors, typography, components
│   ├── motion-guidelines.md
│   └── accessibility.md
├── features/
│   ├── syllabus-parsing.md
│   ├── exam-generation.md
│   ├── peer-grading.md
│   ├── gamification.md
│   └── realtime-sessions.md
└── contributing/
    ├── code-style.md
    ├── commit-conventions.md
    ├── pr-process.md
    └── issue-templates/
```

---

## 12. CI/CD Pipeline (GitHub Actions)

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  lint-and-typecheck:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: '20', cache: 'npm' }
      - run: npm ci
      - run: npm run lint
      - run: npm run typecheck
      - run: npm run format:check

  test-mobile:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: '20', cache: 'npm' }
      - run: npm ci
      - run: npm run test:mobile -- --ci --coverage
      - uses: codecov/codecov-action@v3

  test-api:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16
        env: { POSTGRES_PASSWORD: test }
        ports: [5432:5432]
      redis:
        image: redis:7
        ports: [6379:6379]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.11' }
      - run: pip install -e ./apps/api[dev]
      - run: alembic upgrade head
      - run: pytest apps/api/tests -v --cov=apps.api

  build-mobile:
    needs: [lint-and-typecheck, test-mobile]
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: macos-latest
    steps:
      - uses: actions/checkout@v4
      - uses: expo/expo-github-action@v8
      - run: eas build --platform ios --profile production --non-interactive
      - run: eas build --platform android --profile production --non-interactive

  deploy-staging:
    needs: [test-api, build-mobile]
    if: github.event_name == 'push' && github.ref == 'refs/heads/develop'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: ./scripts/deploy-staging.sh
```

---

## 13. Environment Variables

```bash
# .env.example (root)

# Supabase
EXPO_PUBLIC_SUPABASE_URL=https://xxx.supabase.co
EXPO_PUBLIC_SUPABASE_ANON_KEY=xxx
SUPABASE_SERVICE_ROLE_KEY=xxx

# API
DATABASE_URL=postgresql://user:pass@localhost:5432/studypack
REDIS_URL=redis://localhost:6379/0
JWT_SECRET=your-super-secret-jwt-key
API_HOST=0.0.0.0
API_PORT=8000

# AI
ANTHROPIC_API_KEY=sk-ant-xxx
CLAUDE_MODEL=claude-3-haiku-20240307  # or sonnet for higher quality

# Expo
EXPO_PUBLIC_API_URL=http://localhost:8000/api/v1
EXPO_PUBLIC_WS_URL=ws://localhost:8000/ws

# Push Notifications
EXPO_PUSH_TOKEN=xxx
FIREBASE_SERVER_KEY=xxx

# Storage
SUPABASE_STORAGE_URL=https://xxx.supabase.co/storage/v1
SUPABASE_BUCKET_SYLLABI=syllabi
SUPABASE_BUCKET_NOTES=notes
SUPABASE_BUCKET_SCRIPTS=scripts

# Feature Flags
ENABLE_AI_GRADING=true
ENABLE_BRAINSTORM=true
ENABLE_LEADERBOARD=true
```

---

## 14. Testing Strategy

### 14.1 Test Pyramid

```
                    E2E Tests (Detox/Maestro)
                   /                         \
              Integration Tests              Integration Tests
             (API + DB)                      (Mobile + API)
            /               \               /               \
       Unit Tests          Unit Tests   Unit Tests        Unit Tests
      (API Services)      (AI Services)  (React Components) (Utils)
```

### 14.2 Key Test Scenarios

```typescript
// Mobile E2E (Maestro)
/*.maestro/flows/
├── login_and_create_group.yaml
├── upload_syllabus_and_generate_schedule.yaml
├── join_session_and_take_exam.yaml
├── grade_peer_script.yaml
├── brainstorm_vote_and_ai_reveal.yaml
└── view_leaderboard.yaml
```

```python
# API Integration Tests
def test_full_exam_cycle(client, db, mock_anthropic):
    # 1. Create group, course, syllabus
    # 2. Parse syllabus
    # 3. Generate schedule
    # 4. Create session
    # 5. Check in members
    # 6. Generate exam
    # 7. Submit answers
    # 8. Assign grading
    # 9. Submit grades
    # 10. Brainstorm vote
    # 11. AI adjudicate
    # 12. Verify scores & leaderboard
    assert final_scores_match_expected()
```

---

## 15. Security Considerations

| Area | Measures |
|------|----------|
| **Auth** | Supabase Auth (OAuth 2.0, JWT, RLS), secure password reset |
| **API** | Rate limiting (100 req/min), input validation (Pydantic), CORS |
| **Database** | Row Level Security (RLS) on all tables, parameterized queries |
| **Files** | Signed URLs for uploads, virus scanning, type validation |
| **AI** | Prompt injection protection, output validation, rate limits |
| **Real-time** | Channel authorization, presence validation |
| **Mobile** | Certificate pinning, secure storage (Keychain/Keystore), biometric auth |
| **Anonymity** | Server-side script shuffling, no client-side ID mapping, organizer key escrow |

---

## 16. Monitoring & Observability

```yaml
# docker-compose.observability.yml
services:
  prometheus:
    image: prom/prometheus
    ports: ["9090:9090"]
    volumes: [./prometheus.yml:/etc/prometheus/prometheus.yml]
  
  grafana:
    image: grafana/grafana
    ports: ["3000:3000"]
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes: [./grafana/dashboards:/etc/grafana/provisioning/dashboards]
  
  loki:
    image: grafana/loki
    ports: ["3100:3100"]
  
  tempo:
    image: grafana/tempo
    ports: ["3200:3200"]
```

**Key Metrics:**
- API latency (p50, p95, p99)
- Exam generation success rate
- Session completion rate
- Grading completion rate
- Push notification delivery rate
- Crash-free sessions (mobile)

---

## 17. Accessibility Checklist

- [ ] WCAG 2.1 AA compliance
- [ ] Semantic HTML/React Native accessibility props
- [ ] Color contrast ratios (4.5:1 text, 3:1 UI)
- [ ] Focus indicators on all interactive elements
- [ ] Screen reader labels (accessibilityLabel)
- [ ] Reduced motion support
- [ ] Dynamic type support (iOS/Android)
- [ ] Touch target minimum 44x44pt
- [ ] Offline state handling

---

## 18. Performance Budgets

| Metric | Target |
|--------|--------|
| App cold start | < 2s |
| Screen transition | < 300ms |
| Exam generation (AI) | < 30s |
| Grading assignment | < 500ms |
| Realtime latency | < 100ms |
| Bundle size (JS) | < 2MB gzipped |
| API response (p95) | < 500ms |
| Database query (p95) | < 100ms |

---

## 19. Risk Mitigation

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| AI hallucination in exam generation | Medium | High | Human review toggle, confidence thresholds, fallback templates |
| Small group anonymity (<4) | High | Medium | Organizer can grade, AI can grade, cross-group pairing (v2) |
| Cheating during exam | Medium | High | Short timers, randomized questions, proctoring hints (v2) |
| Syllabus parsing failure | Medium | High | Manual topic entry fallback, parsing confidence scores |
| Engagement drop-off | High | High | Streaks, notifications, social pressure, streak recovery |
| Supabase cost at scale | Low | Medium | Monitor usage, plan migration path to self-hosted |
| Expo SDK upgrades | Medium | Low | Lock versions, test on preview SDKs, automated upgrades |

---

## 20. Definition of Done (Per Feature)

- [ ] Feature implemented per spec
- [ ] Unit tests > 80% coverage
- [ ] Integration tests passing
- [ ] E2E test added (Maestro)
- [ ] Accessibility audit passed
- [ ] Performance budget met
- [ ] Documentation updated (API + user-facing)
- [ ] Design review approved
- [ ] Code review approved (2 reviewers)
- [ ] Deployed to staging
- [ ] Stakeholder demo completed

---

## 21. Contributor Onboarding

### First-time Contributor Path

1. **Read**: `README.md` → `CONTRIBUTING.md` → `docs/development/getting-started.md`
2. **Setup**: `docker-compose up -d` → `npm install` → `expo start`
3. **First Issue**: Pick `good first issue` label
4. **PR Process**: Fork → Branch → Commit (conventional) → PR → Review → Merge

### Labels for Issues

- `good first issue` - Beginner friendly
- `help wanted` - Community contributions welcome
- `bug` - Something broken
- `feature` - New functionality
- `enhancement` - Improvement to existing
- `documentation` - Docs only
- `design` - UI/UX work
- `ai` - AI/ML related
- `mobile` - React Native specific
- `backend` - FastAPI specific
- `priority:high` / `priority:medium` / `priority:low`

---

## 22. License & Governance

- **License:** MIT (permissive, allows commercial use)
- **Governance:** BDFL (Benevolent Dictator For Now) - Founders have final say
- **Trademark:** "StudyPack" name and logo reserved; forks must rename
- **Security:** Responsible disclosure via `security@studypack.io`

---

## Appendix A: API Response Standards

```json
// Success
{
  "data": { ... },
  "meta": { "timestamp": "2026-04-15T10:30:00Z", "requestId": "req_abc123" }
}

// Error
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input",
    "details": [{ "field": "email", "message": "Invalid email format" }],
    "requestId": "req_abc123"
  }
}

// Paginated
{
  "data": [...],
  "meta": {
    "page": 1,
    "pageSize": 20,
    "totalPages": 5,
    "totalItems": 97
  }
}
```

---

## Appendix B: Conventional Commits

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`, `build`, `ci`

Example:
```
feat(exam): add essay question type support

- Add essay question schema to exam generator
- Update grading interface for essay marking
- Add word count to grading UI

Closes #142
```

---

**End of Implementation Plan**  
*This document is a living specification. Update as implementation progresses.*