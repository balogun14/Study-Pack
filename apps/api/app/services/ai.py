import json
from dataclasses import dataclass
from typing import Optional

import instructor
from anthropic import Anthropic
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.schemas import SyllabusParsed, ExamQuestion


@dataclass
class SyllabusParseResult:
    success: bool
    parsed: Optional[SyllabusParsed] = None
    error: Optional[str] = None
    confidence: float = 0.0


@dataclass
class ExamGenerationResult:
    success: bool
    title: str = ""
    questions: list[ExamQuestion] = []
    model_answers: dict = {}
    duration_minutes: int = 60
    total_marks: int = 100
    instructions: str = ""
    error: Optional[str] = None


@dataclass
class AdjudicationResult:
    success: bool
    correct_answer: str = ""
    explanation: str = ""
    marks_awarded: float = 0.0
    confidence: float = 0.0
    overrides_peer: bool = False
    error: Optional[str] = None


class SyllabusParser:
    SYSTEM_PROMPT = """You are an expert academic syllabus parser. Extract structured data from university course syllabi.

Output MUST be valid JSON matching this exact schema:
{
    "course_name": "string",
    "course_code": null,
    "institution": null,
    "topics": [
        {
            "id": "string (e.g., t1, t2)",
            "name": "string",
            "subtopics": ["string"],
            "week": null,
            "weight": 10,
            "estimated_hours": 3.0
        }
    ],
    "exam_format": {
        "mcq_percentage": 40,
        "short_answer_percentage": 30,
        "essay_percentage": 30
    },
    "institution_format": null,
    "total_weeks": 14,
    "parsing_confidence": 0.85
}

Rules:
- Distribute weights so all topics sum to 100
- Estimate hours per topic based on complexity and weight
- If exam format is not specified, use 40/30/30 split
- Set parsing_confidence based on quality of input (0.0-1.0)
"""

    def __init__(self):
        self.client = instructor.from_anthropic(Anthropic(api_key=settings.ANTHROPIC_API_KEY))

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=30))
    async def parse(self, text: str, file_type: str) -> SyllabusParseResult:
        try:
            response = self.client.messages.create(
                model=settings.ANTHROPIC_MODEL,
                max_tokens=4096,
                system=self.SYSTEM_PROMPT,
                messages=[
                    {"role": "user", "content": f"Parse this syllabus ({file_type}):\n\n{text[:15000]}"},
                ],
                response_model=SyllabusParsed,
            )

            return SyllabusParseResult(
                success=True,
                parsed=response,
                confidence=response.parsing_confidence,
            )
        except Exception as e:
            return SyllabusParseResult(
                success=False,
                error=str(e),
                confidence=0.0,
            )


class ExamGenerator:
    SYSTEM_PROMPT = """You are an expert university professor creating high-quality mock exams.

Generate a mock exam based on:
1. Syllabus topics with weights (exam should proportionally cover topics)
2. Student-uploaded notes per topic
3. Institution exam format
4. Course level (Year)

Rules:
- Distribute questions proportionally to topic weights
- Match difficulty to year level
- Include clear marking rubrics for peer grading
- Output VALID JSON matching the schema exactly
"""

    def __init__(self):
        self.client = instructor.from_anthropic(Anthropic(api_key=settings.ANTHROPIC_API_KEY))

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=30))
    async def generate(
        self,
        topics: list[dict],
        notes: dict[str, str],
        institution_format: Optional[str] = None,
        year_level: int = 1,
    ) -> ExamGenerationResult:
        try:
            topic_summary = json.dumps(topics, indent=2)
            notes_summary = json.dumps(
                {k: v[:2000] for k, v in notes.items()}, indent=2
            )

            prompt = f"""Generate a mock exam for Year {year_level} students.

Syllabus topics:
{topic_summary}

Student notes by topic:
{notes_summary}

Institution format: {institution_format or "standard university"}

Generate exam with the response_model schema."""

            response = self.client.messages.create(
                model=settings.ANTHROPIC_MODEL,
                max_tokens=8192,
                system=self.SYSTEM_PROMPT,
                messages=[{"role": "user", "content": prompt}],
                response_model=ExamCreation,
            )

            return ExamGenerationResult(
                success=True,
                title=response.title,
                questions=response.questions,
                model_answers={
                    q.id: q.model_answer for q in response.questions if q.model_answer
                },
                duration_minutes=response.duration_minutes,
                total_marks=response.total_marks,
                instructions=response.instructions,
            )
        except Exception as e:
            return ExamGenerationResult(success=False, error=str(e))


class AnswerAdjudicator:
    SYSTEM_PROMPT = """You are an expert academic adjudicator. Review a disputed exam answer and provide the FINAL authoritative judgment.

Context provided:
- Question text and marking rubric
- Student's answer (anonymous)
- Peer grader's marks and comment
- Group brainstorm votes (if any)

Provide the correct answer with explanation. You override any incorrect peer grading."""

    def __init__(self):
        self.client = instructor.from_anthropic(Anthropic(api_key=settings.ANTHROPIC_API_KEY))

    @retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def adjudicate(
        self,
        question: dict,
        student_answer: str,
        peer_marks: float,
        peer_comment: str = "",
        max_marks: float = 10.0,
    ) -> AdjudicationResult:
        try:
            prompt = f"""Review this disputed exam answer:

Question: {question.get("text")}
Marking Rubric: {question.get("marking_rubric", "No rubric provided")}
Maximum Marks: {max_marks}

Student's Answer: {student_answer}

Peer Grader's Marks: {peer_marks}/{max_marks}
Peer Grader's Comment: {peer_comment or "No comment"}

Provide the final adjudication."""

            response = self.client.messages.create(
                model=settings.ANTHROPIC_MODEL,
                max_tokens=2048,
                system=self.SYSTEM_PROMPT,
                messages=[{"role": "user", "content": prompt}],
                response_model=AdjudicationResponse,
            )

            return AdjudicationResult(
                success=True,
                correct_answer=response.correct_answer,
                explanation=response.explanation,
                marks_awarded=response.marks_awarded,
                confidence=response.confidence,
                overrides_peer=abs(response.marks_awarded - peer_marks) > 0.5,
            )
        except Exception as e:
            return AdjudicationResult(success=False, error=str(e))


from pydantic import BaseModel, Field


class ExamCreation(BaseModel):
    title: str
    duration_minutes: int = Field(default=60, ge=5, le=300)
    total_marks: int = Field(default=100, ge=1)
    instructions: str = ""
    questions: list[ExamQuestion]


class AdjudicationResponse(BaseModel):
    correct_answer: str
    explanation: str
    marks_awarded: float = Field(ge=0)
    confidence: float = Field(ge=0, le=1)


syllabus_parser = SyllabusParser()
exam_generator = ExamGenerator()
answer_adjudicator = AnswerAdjudicator()
