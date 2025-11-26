"""
AI service with OpenAI integration and mock fallback
"""

from config import config
import streamlit as st

class AIService:
    """AI service for content generation with OpenAI or mock fallback"""

    def __init__(self):
        self.use_mock = not config.is_openai_configured() or config.USE_MOCK_DATA

        if not self.use_mock:
            try:
                # Check OpenAI library version
                import openai
                version_parts = openai.__version__.split('.')
                major_version = int(version_parts[0])

                if major_version < 1:
                    st.error(f"OpenAI library version {openai.__version__} is outdated. Please run: pip install --upgrade openai")
                    self.use_mock = True
                    return

                from openai import OpenAI
                self.client = OpenAI(
                    api_key=config.OPENAI_API_KEY,
                    timeout=30.0
                )
                # Test API key
                self.client.models.list()
                print(f"[AI] OpenAI initialized successfully (v{openai.__version__})")
            except Exception as e:
                error_msg = str(e)
                if 'proxies' in error_msg:
                    st.warning("OpenAI library version incompatibility detected. Run: pip install --upgrade openai")
                else:
                    st.warning(f"OpenAI API key validation failed: {error_msg}. Using mock data.")
                self.use_mock = True

    def generate_lecture_summary(self, content, filename):
        """Generate lecture summary from uploaded content"""
        if self.use_mock:
            print("[AI] Using mock lecture data")
            return self._generate_mock_lecture(filename)
        else:
            try:
                # Limit content to 10,000 characters
                truncated_content = content[:10000]
                if len(content) > 10000:
                    print(f"[AI] Content truncated from {len(content)} to 10,000 characters")

                print(f"[AI] Generating lecture summary with {config.OPENAI_MODEL} for: {filename}")
                response = self.client.chat.completions.create(
                    model=config.OPENAI_MODEL,
                    messages=[
                        {"role": "system", "content": "You are a helpful teaching assistant that creates clear, concise lecture summaries in Markdown format."},
                        {"role": "user", "content": f"Create a structured lecture summary with key points and detailed notes from this content:\n\n{truncated_content}"}
                    ],
                    max_tokens=1500,
                    temperature=0.7
                )
                result = response.choices[0].message.content
                print(f"[AI] Successfully generated lecture summary ({len(result)} characters)")
                return result
            except Exception as e:
                print(f"[AI] OpenAI API error: {str(e)}")
                st.error(f"OpenAI API error: {str(e)}. Using fallback data.")
                return self._generate_mock_lecture(filename)

    def generate_flashcards(self, content, filename):
        """Generate flashcards from uploaded content"""
        if self.use_mock:
            print("[AI] Using mock flashcard data")
            return self._generate_mock_flashcards()
        else:
            try:
                # Limit content to 10,000 characters
                truncated_content = content[:10000]
                if len(content) > 10000:
                    print(f"[AI] Content truncated from {len(content)} to 10,000 characters")

                print(f"[AI] Generating flashcards with {config.OPENAI_MODEL} for: {filename}")
                response = self.client.chat.completions.create(
                    model=config.OPENAI_MODEL,
                    messages=[
                        {"role": "system", "content": "You are a helpful teaching assistant that creates effective study flashcards. Return ONLY valid JSON in this exact format with no additional text: [{\"question\": \"...\", \"answer\": \"...\"}]. Create 5-8 flashcards."},
                        {"role": "user", "content": f"Create flashcards from this content:\n\n{truncated_content}"}
                    ],
                    max_tokens=1000,
                    temperature=0.7
                )
                return self._parse_flashcards_json(response.choices[0].message.content)
            except Exception as e:
                print(f"[AI] OpenAI API error: {str(e)}")
                st.error(f"OpenAI API error: {str(e)}. Using fallback data.")
                return self._generate_mock_flashcards()

    def generate_quiz(self, content, filename):
        """Generate quiz questions from uploaded content"""
        if self.use_mock:
            print("[AI] Using mock quiz data")
            return self._generate_mock_quiz()
        else:
            try:
                # Limit content to 10,000 characters
                truncated_content = content[:10000]
                if len(content) > 10000:
                    print(f"[AI] Content truncated from {len(content)} to 10,000 characters")

                print(f"[AI] Generating quiz with {config.OPENAI_MODEL} for: {filename}")
                response = self.client.chat.completions.create(
                    model=config.OPENAI_MODEL,
                    messages=[
                        {"role": "system", "content": "You are a helpful teaching assistant that creates multiple choice quizzes. Return ONLY valid JSON in this exact format with no additional text: [{\"question\": \"...\", \"options\": [\"A\", \"B\", \"C\", \"D\"], \"correct\": 0}]. The 'correct' field should be the index (0-3) of the right answer. Create 5 questions."},
                        {"role": "user", "content": f"Create a multiple choice quiz from this content:\n\n{truncated_content}"}
                    ],
                    max_tokens=1200,
                    temperature=0.7
                )
                return self._parse_quiz_json(response.choices[0].message.content)
            except Exception as e:
                print(f"[AI] OpenAI API error: {str(e)}")
                st.error(f"OpenAI API error: {str(e)}. Using fallback data.")
                return self._generate_mock_quiz()

    def _generate_mock_lecture(self, filename):
        """Generate mock lecture summary"""
        return f"""# {filename}

## Summary

This is a mock lecture summary generated as a fallback. In production with a valid OpenAI API key, this will be an AI-generated summary based on your uploaded content.

## Key Points

- **Concept 1**: Important foundational concept from the material
- **Concept 2**: Another crucial element to understand
- **Concept 3**: Advanced application or theory
- **Concept 4**: Practical implications and use cases

## Detailed Notes

### Introduction
The material covers essential topics that form the foundation of understanding this subject area. This mock content demonstrates the structure that will be used for actual AI-generated summaries.

### Main Content
Key theories and concepts are explored in depth, providing both theoretical background and practical applications. The content is structured to facilitate learning and retention.

### Conclusion
Understanding these concepts provides a solid foundation for further study and practical application in real-world scenarios.
"""

    def _generate_mock_flashcards(self):
        """Generate mock flashcards"""
        return [
            {'question': 'What is the main concept covered in this material?',
             'answer': 'This is a mock answer. With a valid OpenAI API key, answers will be generated from your actual content.'},
            {'question': 'How does this concept apply in practice?',
             'answer': 'Real-world applications will be extracted from your uploaded materials by AI.'},
            {'question': 'What are the key principles to remember?',
             'answer': 'AI will identify and highlight the most important principles from your content.'},
            {'question': 'What is an example of this in action?',
             'answer': 'Concrete examples will be provided based on the content you upload.'},
            {'question': 'Why is this concept important?',
             'answer': 'The significance and relevance will be explained based on your study materials.'},
        ]

    def _generate_mock_quiz(self):
        """Generate mock quiz questions"""
        return [
            {
                'question': 'Which statement best describes the main concept?',
                'options': ['Option A - Placeholder answer', 'Option B - Another possibility',
                           'Option C - Correct answer (mock)', 'Option D - Alternative view'],
                'correct': 2
            },
            {
                'question': 'How would you apply this concept?',
                'options': ['Application A', 'Application B', 'Application C', 'Application D'],
                'correct': 1
            },
            {
                'question': 'What is the relationship between these elements?',
                'options': ['They are independent', 'They are directly related',
                           'They are inversely related', 'They have no connection'],
                'correct': 1
            },
            {
                'question': 'Which of the following is an example?',
                'options': ['Example A', 'Example B', 'Example C', 'Example D'],
                'correct': 0
            },
            {
                'question': 'What is the key takeaway?',
                'options': ['Takeaway A', 'Takeaway B', 'Takeaway C', 'Takeaway D'],
                'correct': 3
            },
        ]

    def _parse_flashcards_json(self, response_text):
        """Parse flashcards from OpenAI JSON response"""
        try:
            import json
            import re

            # Try to extract JSON from response (in case there's extra text)
            json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                flashcards = json.loads(json_str)

                # Validate structure
                valid_cards = []
                for card in flashcards:
                    if isinstance(card, dict) and 'question' in card and 'answer' in card:
                        valid_cards.append({
                            'question': str(card['question']),
                            'answer': str(card['answer'])
                        })

                if len(valid_cards) >= 3:
                    print(f"[AI] Successfully parsed {len(valid_cards)} flashcards from JSON")
                    return valid_cards
                else:
                    print(f"[AI] Only got {len(valid_cards)} valid flashcards, trying text parser")
                    return self._parse_flashcards(response_text)
            else:
                print("[AI] No JSON found in response, trying text parser")
                return self._parse_flashcards(response_text)

        except Exception as e:
            print(f"[AI] JSON parsing failed: {str(e)}, trying text parser")
            return self._parse_flashcards(response_text)

    def _parse_quiz_json(self, response_text):
        """Parse quiz from OpenAI JSON response"""
        try:
            import json
            import re

            # Try to extract JSON from response
            json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                questions = json.loads(json_str)

                # Validate structure
                valid_questions = []
                for q in questions:
                    if (isinstance(q, dict) and
                        'question' in q and
                        'options' in q and
                        'correct' in q and
                        isinstance(q['options'], list) and
                        len(q['options']) == 4 and
                        isinstance(q['correct'], int) and
                        0 <= q['correct'] <= 3):
                        valid_questions.append({
                            'question': str(q['question']),
                            'options': [str(opt) for opt in q['options']],
                            'correct': int(q['correct'])
                        })

                if len(valid_questions) >= 3:
                    print(f"[AI] Successfully parsed {len(valid_questions)} quiz questions from JSON")
                    return valid_questions
                else:
                    print(f"[AI] Only got {len(valid_questions)} valid questions, trying text parser")
                    return self._parse_quiz(response_text)
            else:
                print("[AI] No JSON found in response, trying text parser")
                return self._parse_quiz(response_text)

        except Exception as e:
            print(f"[AI] JSON parsing failed: {str(e)}, trying text parser")
            return self._parse_quiz(response_text)

    def _parse_flashcards(self, response_text):
        """Parse flashcards from OpenAI response
        Expected format: Q: [question]\nA: [answer]\n---
        """
        try:
            flashcards = []
            cards = response_text.strip().split('---')

            for card in cards:
                card = card.strip()
                if not card:
                    continue

                lines = card.split('\n')
                question = None
                answer = None

                for line in lines:
                    line = line.strip()
                    if line.startswith('Q:'):
                        question = line[2:].strip()
                    elif line.startswith('A:'):
                        answer = line[2:].strip()

                if question and answer:
                    flashcards.append({
                        'question': question,
                        'answer': answer
                    })

            # Return parsed flashcards if we got at least 3, otherwise fallback
            if len(flashcards) >= 3:
                return flashcards
            else:
                print(f"[AI] Warning: Only parsed {len(flashcards)} flashcards, using mock data")
                return self._generate_mock_flashcards()

        except Exception as e:
            print(f"[AI] Error parsing flashcards: {str(e)}")
            return self._generate_mock_flashcards()

    def _parse_quiz(self, response_text):
        """Parse quiz questions from OpenAI response
        Expected format: Q: [question]\nA) [option]\nB) [option]\nC) [option]\nD) [option]\nCorrect: [A/B/C/D]\n---
        """
        try:
            questions = []
            quiz_blocks = response_text.strip().split('---')

            for block in quiz_blocks:
                block = block.strip()
                if not block:
                    continue

                lines = block.split('\n')
                question_text = None
                options = []
                correct_letter = None

                for line in lines:
                    line = line.strip()
                    if line.startswith('Q:'):
                        question_text = line[2:].strip()
                    elif line.startswith('A)'):
                        options.append(line[2:].strip())
                    elif line.startswith('B)'):
                        options.append(line[2:].strip())
                    elif line.startswith('C)'):
                        options.append(line[2:].strip())
                    elif line.startswith('D)'):
                        options.append(line[2:].strip())
                    elif line.startswith('Correct:'):
                        correct_letter = line.split(':')[1].strip().upper()

                # Convert letter to index (A=0, B=1, C=2, D=3)
                correct_index = None
                if correct_letter in ['A', 'B', 'C', 'D']:
                    correct_index = ord(correct_letter) - ord('A')

                if question_text and len(options) == 4 and correct_index is not None:
                    questions.append({
                        'question': question_text,
                        'options': options,
                        'correct': correct_index
                    })

            # Return parsed questions if we got at least 3, otherwise fallback
            if len(questions) >= 3:
                return questions
            else:
                print(f"[AI] Warning: Only parsed {len(questions)} quiz questions, using mock data")
                return self._generate_mock_quiz()

        except Exception as e:
            print(f"[AI] Error parsing quiz: {str(e)}")
            return self._generate_mock_quiz()

# Create AI service instance
ai_service = AIService()
