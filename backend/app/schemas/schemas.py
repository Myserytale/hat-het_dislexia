from datetime import datetime
from typing import Annotated, List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field

# Lesson Schemas
class QuickQuiz(BaseModel):
    question: str
    options: List[str]
    correct_index: int
    hint: str
    explanation: str

class LessonChunk(BaseModel):
    chunk_index: int
    title: str
    content: str
    audio_text: str
    highlight_keywords: List[str] = []
    visual_clue: Optional[str] = None
    quick_quiz: Optional[QuickQuiz] = None

class VisualSchemeNode(BaseModel):
    id: str
    label: str
    color: str
    description: Optional[str] = None

class VisualSchemeEdge(BaseModel):
    from_node: str
    to_node: str
    relation: str

class VisualScheme(BaseModel):
    title: str
    nodes: List[VisualSchemeNode] = []
    edges: List[VisualSchemeEdge] = []

class LessonBase(BaseModel):
    id: str
    title: str
    category: str
    difficulty: str = "Standard"
    order: int = 1
    summary: str
    audio_summary: Optional[str] = None
    tags: List[str] = []

class LessonDetail(LessonBase):
    chunks: List[LessonChunk]
    visual_scheme: Optional[VisualScheme] = None

# Exam Schemas
class ReadingText(BaseModel):
    title: str
    author: Optional[str] = None
    source: Optional[str] = None
    paragraphs: List[str]
    audio_text: str

class ExamQuestion(BaseModel):
    id: str
    section: str  # "Subiectul I - A", "Subiectul I - B", "Subiectul II"
    order: int
    points: float
    prompt: str
    type: str  # "multiple_choice", "short_answer", "essay"
    options: Optional[List[str]] = None
    correct_answer: Optional[str] = None  # kept secret from client in exam mode
    rubric_explanation: str
    related_lesson_id: str
    topic: str
    audio_prompt: Optional[str] = None
    # essay only: groups of word stems, a group is satisfied if any stem appears (kept secret in exam mode)
    essay_keywords: Optional[List[List[str]]] = None
    # short_answer only: extra accepted spellings/variants (kept secret in exam mode)
    accepted_answers: Optional[List[str]] = None

class ExamSummary(BaseModel):
    id: str
    title: str
    year: int
    description: Optional[str] = None
    standard_duration_minutes: int = 120
    accommodated_duration_minutes: int = 180

class ExamDetail(ExamSummary):
    reading_text: ReadingText
    questions: List[ExamQuestion]

# Exam Submission & Results
class ExamSubmissionRequest(BaseModel):
    exam_id: str = Field(max_length=100)
    student_name: str = Field(default="Elev", max_length=100)
    # question_id -> user answer string (an essay is at most ~20k characters)
    answers: Dict[str, Annotated[str, Field(max_length=20000)]]
    duration_seconds: Optional[int] = Field(default=None, ge=0, le=24 * 3600)
    # CES accommodations the student actually used, e.g. {"extra_time_minutes": 60, "audio": true}
    accommodations_used: Dict[str, Any] = {}

class MistakeItem(BaseModel):
    question_id: str
    section: str
    prompt: str
    user_answer: str
    correct_answer: str
    points_lost: float
    rubric_explanation: str
    related_lesson_id: str
    topic: str
    encouraging_tip: str

class RecommendedLesson(BaseModel):
    lesson_id: str
    title: str
    category: str
    reason: str

class ExamResultResponse(BaseModel):
    result_id: str
    exam_id: str
    student_name: str
    total_score: float
    max_score: float = 100.0
    passed: bool
    mistakes_count: int
    mistakes: List[MistakeItem]
    recommendations: List[RecommendedLesson]
    feedback_message: str
    student_id: Optional[str] = None
    duration_seconds: Optional[int] = None
    accommodations_used: Dict[str, Any] = {}
    created_at: Optional[datetime] = None


class ExamAttemptSummary(BaseModel):
    result_id: str
    exam_id: str
    student_id: Optional[str] = None
    student_name: str
    total_score: float
    max_score: float
    passed: bool
    mistakes_count: int
    duration_seconds: Optional[int] = None
    created_at: datetime


class ExamHistoryStats(BaseModel):
    attempts: int
    best_score: Optional[float] = None
    average_score: Optional[float] = None
    latest_score: Optional[float] = None
    first_score: Optional[float] = None
    improvement: Optional[float] = None  # latest - first


class ExamHistoryResponse(BaseModel):
    attempts: List[ExamAttemptSummary]
    stats: ExamHistoryStats


# Student profiles & lesson progress
class StudentProfileCreate(BaseModel):
    display_name: str = Field(default="Elev", min_length=1, max_length=100)


class StudentProfile(BaseModel):
    id: str
    display_name: str
    created_at: datetime


class LessonProgressUpdate(BaseModel):
    completed_chunks: List[Annotated[int, Field(ge=1, le=100)]] = Field(default=[], max_length=100)
    quiz_scores: Dict[str, bool] = {}  # chunk_index -> answered correctly
    completed: bool = False


class LessonProgress(LessonProgressUpdate):
    lesson_id: str
    updated_at: Optional[datetime] = None


class ProgressOverview(BaseModel):
    student_id: str
    items: List[LessonProgress]
    completed_lessons: int
    total_lessons: int
    percent_complete: float
    recommended_lessons: List[str]  # from the latest exam result
    recommended_completed: int

# Accessibility Preferences
class UserPreferences(BaseModel):
    font_family: Literal[
        "OpenDyslexic",
        "Lexend",
        "Atkinson",
        "System",
        "Sans"
    ] = "OpenDyslexic"

    font_size: int = Field(default=19, ge=14, le=32)
    letter_spacing: float = Field(default=0.08, ge=0.0, le=0.3)
    line_height: float = Field(default=1.85, ge=1.2, le=2.5)

    color_theme: Literal[
        "pastel-cream",
        "pastel-mint",
        "pastel-peach",
        "pastel-sky",
        "pastel-dark"
    ] = "pastel-cream"

    reading_ruler_enabled: bool = True
    tts_speed: float = Field(default=0.9, ge=0.5, le=1.5)
    syllable_highlight: bool = False
    extra_time_minutes: int = Field(default=60, ge=0, le=60)

# AI Assistant
class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)


class AIAssistantRequest(BaseModel):
    message: str
    context_type: str = "lesson"  # "lesson", "essay_planning", "grammar_help"; "exam" is refused (CES)
    context_id: Optional[str] = None  # lesson_id the student is reading -> grounding
    current_topic: Optional[str] = None
    session_id: Optional[str] = None
    # Last turns of the conversation (oldest first); only the last 8 are used.
    history: List[ChatTurn] = Field(default=[], max_length=50)

class AIAssistantResponse(BaseModel):
    reply: str
    guiding_questions: List[str] = []
    encouragement: str

class TextSimplificationRequest(BaseModel):
    text: str


class TextSimplificationResponse(BaseModel):
    original_text: str
    simplified_text: str
    key_words: List[str]
    success: bool

class SummaryRequest(BaseModel):
    lesson_id: str


class SummaryResponse(BaseModel):
    summary: str
    main_ideas: List[str]
    key_words: List[str]
    memory_tip: str
    success: bool

class QuizGenerationRequest(BaseModel):
    lesson_id: str


class GeneratedQuizQuestion(BaseModel):
    question: str
    options: List[str]
    correct_index: int
    hint: str
    explanation: str


class QuizGenerationResponse(BaseModel):
    title: str
    questions: List[GeneratedQuizQuestion]
    success: bool

class SchemaGenerationRequest(BaseModel):
    lesson_id: Optional[str] = None
    mode: str = "lesson"
    schema_type: str = "detailed"
    concept: Optional[str] = None
    custom_text: Optional[str] = None

class GeneratedSchemaNode(BaseModel):
    id: str
    label: str
    color: str
    description: str


class GeneratedSchemaEdge(BaseModel):
    from_node: str
    to_node: str
    relation: str


class SchemaGenerationResponse(BaseModel):
    title: str
    nodes: List[GeneratedSchemaNode]
    edges: List[GeneratedSchemaEdge]
    success: bool


class EssayFeedbackRequest(BaseModel):
    result_id: str = Field(max_length=64)
    question_id: Optional[str] = Field(default=None, max_length=50)  # default: the exam's first essay


class EssayFeedbackResponse(BaseModel):
    result_id: str
    question_id: str
    word_count: int
    paragraphs: int
    lexical_diversity: float
    keyword_coverage: float
    strengths: List[str]
    improvements: List[str]
    next_steps: List[str]
    source: Literal["llm", "heuristic"]
