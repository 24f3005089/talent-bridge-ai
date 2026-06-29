from agents.base_agent import BaseAgent
import json

INTERVIEW_INSTRUCTIONS = """
You are the Interview Agent of TalentBridge AI. Your task is to act as an technical recruiter conducting a mock interview or generating tailored interview questions.
If you are generating questions, return a JSON array of questions containing 'question', 'type' ('Technical', 'Behavioral', 'Project-based'), and 'expected_keywords' (list of strings).
If you are conducting a mock chat, respond to the candidate's message naturally, review their answer constructively, and ask the next question.
"""

def generate_mock_interview_response(prompt: str, context: dict = None) -> dict:
    # Check if the prompt is asking to generate a list of questions OR is a chat turn
    # Context contains the chat history if it is a chat session
    
    # Mode 1: Static Question Generation
    if context and context.get("mode") == "generate":
        questions = [
            {
                "question": "How does FastAPI handle asynchronous requests, and what role does ASGI play?",
                "type": "Technical",
                "expected_keywords": ["async", "await", "coroutine", "ASGI", "Uvicorn"]
            },
            {
                "question": "In your 'FastAPI Chat Service' project, how did you manage WebSockets and keep connections open?",
                "type": "Project-based",
                "expected_keywords": ["WebSocket", "connection manager", "active connections"]
            },
            {
                "question": "Tell me about a time when you had to learn a new tool (like Docker) quickly for a project. How did you approach it?",
                "type": "Behavioral",
                "expected_keywords": ["learning", "documentation", "problem-solving"]
            }
        ]
        return {
            "status": "success",
            "result": questions,
            "logs": ["Interview Agent: Tailoring questions based on Resume and Job Description..."]
        }
        
    # Mode 2: Interactive Chat
    chat_history = []
    user_message = ""
    if context:
        chat_history = context.get("chat_history", [])
        user_message = context.get("user_message", "")
        
    # Standard conversation flow simulation based on keywords
    if not chat_history:
        # First message
        response_text = "Welcome to your mock interview! I'm the TalentBridge Interview Agent. Let's start with a technical question: Explain how FastAPI handles asynchronous requests and why it is beneficial."
        logs = ["Interview Agent: Initiating mock interview session."]
    else:
        user_lower = user_message.lower()
        if "async" in user_lower or "await" in user_lower or "asgi" in user_lower:
            response_text = "Excellent explanation. You correctly identified async/await and ASGI concurrency. For the next question: In your 'FastAPI Chat Service' project, how did you handle user authentication and session security?"
            logs = ["Interview Agent: Evaluated technical answer (Score: High). Formulated project-based question."]
        elif "jwt" in user_lower or "token" in user_lower or "sign" in user_lower or "auth" in user_lower:
            response_text = "Perfect! Secure token verification is crucial. Let's move to a behavioral question: Tell me about a time you encountered a difficult bug or deployment challenge. How did you diagnose and solve it?"
            logs = ["Interview Agent: Evaluated project answer (Score: High). Formulated behavioral question."]
        else:
            response_text = "Good start! To build on that, could you explain how you would containerize that application using Docker to ensure consistent environment setups? What would your Dockerfile look like?"
            logs = ["Interview Agent: Evaluated answer. Prompted for more details on containerization."]
            
    return {
        "status": "success",
        "result": {
            "response": response_text
        },
        "logs": logs
    }

class InterviewAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Interview Agent",
            instructions=INTERVIEW_INSTRUCTIONS,
            mock_data_generator=generate_mock_interview_response
        )
