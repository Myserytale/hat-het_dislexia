# AI Integration – Dyslexia Project

## 1. Project Objective

The AI module supports students with dyslexia who are
preparing for the Romanian National Evaluation exam.

Its purpose is to improve understanding, accessibility
and independent learning without directly solving
exercises for students.

## 2. Technologies

- Python
- FastAPI
- Pydantic
- Groq API
- GPT-OSS 120B
- React
- Pytest
- SQLAlchemy

## 3. AI Functionalities

### 3.1. Lumi – Educational AI Tutor

- Socratic educational assistance
- Guided questions
- Context-aware conversations
- Conversation history
- Educational knowledge retrieval
- Direct-answer request detection
- Local fallback when Groq is unavailable

### 3.2. Text Simplification

- Accessible Romanian language
- Shorter sentences and paragraphs
- Preservation of important educational terminology
- Keyword extraction
- Original and simplified text switching
- Audio integration
- Original text fallback

### 3.3. Summary Generator

- Maximum 80-word summary
- Maximum five main ideas
- Maximum five keywords
- Memory tip
- Audio support

### 3.4. Quiz Generator

- Five questions per quiz
- Four options per question
- Guided hints
- Answer explanations
- Score calculation
- Quiz regeneration
- Duplicate question and option detection

### 3.5. Conceptual Map Generator

- Interactive tree-based visualization
- Expandable and collapsible branches
- Pastel colors
- Node descriptions
- Audio support

Generation sources:

- Entire lesson
- Specific concept
- Custom educational text

Available map types:

- Simple
- Detailed
- Examples

Structural constraints:

- Unique central node
- Maximum three children per node
- Maximum depth of three below the root
- No disconnected nodes
- No cycles
- Exactly one parent per secondary node

## 4. AI Architecture

The AI module uses:

- Prompt engineering
- Static educational knowledge base
- Database-based educational content retrieval
- In-memory conversation management
- Input and output validation
- JSON-based structured responses
- Retry mechanisms
- Fallback mechanisms
- Shared API error handling

## 5. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/ai/chat | Educational tutor |
| POST | /api/ai/simplify | Text simplification |
| POST | /api/ai/summarize | Lesson summarization |
| POST | /api/ai/generate-quiz | Quiz generation |
| POST | /api/ai/generate-schema | Conceptual map generation |

## 6. Environment Configuration

Create a local .env file inside the backend directory.

Required environment variables:

AI_ENABLED=true
GROQ_API_KEY=your_api_key
GROQ_MODEL=openai/gpt-oss-120b

The .env file must not be committed to Git.

## 7. Testing

Run all automated tests:

python -m pytest -q

Recorded full-suite result:

- 1091 passed
- 16 xfailed
- 13 xpassed
- 0 unexpected failures
- 1 dependency deprecation warning

The AI contribution includes 850 new automated tests.

External AI requests are mocked in the AI unit tests
to avoid API costs and external service dependencies.

## 8. Accessibility

The AI features are designed around:

- Short and clear educational content
- Reduced cognitive load
- Visual information organization
- Text-to-speech support
- Interactive learning
- Guided feedback
- Adjustable learning complexity

## 9. Current Limitations

- AI-generated content may contain educational errors.
- Structural validation does not guarantee semantic accuracy.
- Prompt injection protection is not absolute.
- Conversation history is stored in memory.
- AI processing depends on an external provider.
- Users should not submit sensitive personal information.
- Server-side exam-mode restrictions are not fully enforced.
- Production-level rate limiting is not implemented.
- Formal accessibility compliance has not been certified.
- Additional testing with students and teachers is required.

## 10. Development Status

All five AI functionalities have been implemented
and integrated into the frontend.

The AI module is intended as a functional university
project prototype, not a certified educational product.