from langchain_google_genai import ChatGoogleGenerativeAI
from src.graph.state import CalendarState
from dotenv import load_dotenv
import os

load_dotenv()

# Initialize Gemini 2.0 Flash
llm = ChatGoogleGenerativeAI(
    model="gemini-3-flash-preview", api_key=os.getenv("GOOGLE_API_KEY")
)


def extract_text(response):
    if hasattr(response, "content"):
        content = response.content
        if isinstance(content, list):
            return "".join(
                [item.get("text", "") for item in content if isinstance(item, dict)]
            )
        return str(content)
    return str(response)


def strategy_node(state: CalendarState):
    print("[DEBUG] Running Strategy Agent...")
    prompt = f"Create a content strategy and target audience for: {state['topic']}"
    response = llm.invoke(prompt)
    return {"strategy": extract_text(response)}


def drafting_node(state: CalendarState):
    print("[DEBUG] Running Drafting Agent...")

    topic = state.get("topic")
    strategy = state.get("strategy")
    feedback = state.get("feedback")

    if not topic or not strategy:
        raise ValueError("Missing required fields: topic or strategy")

    prompt = f"""
    Write a blog post for: {topic}
    Strategy to follow: {strategy}
    """

    if feedback:
        prompt += f"""
        Your last draft was rejected.
        Feedback to incorporate: {feedback}
        """

    response = llm.invoke(prompt)

    draft_content = extract_text(response)

    return {"draft": draft_content}


def quality_gate_node(state: CalendarState):
    print("[DEBUG] Running Quality Gate...")
    draft = state.get("draft", "")

    # Example logic: Draft must be longer than 500 characters
    if len(draft) < 500:
        return {
            "is_approved": False,
            "feedback": "The draft is too short. Please expand on the technical details.",
        }

    return {"is_approved": True, "feedback": "Approved!"}


def graphics_node(state: CalendarState):
    print("[DEBUG] Running Graphics Agent...")
    prompt = f"Create a DALL-E image prompt for this article: {state['draft']}"
    response = llm.invoke(prompt)
    return {"graphics": extract_text(response)}


def seo_node(state: CalendarState):
    print("[DEBUG] Running SEO Agent...")
    prompt = f"Generate 5 keywords and a meta description for: {state['draft']}"
    response = llm.invoke(prompt)
    return {"seo": extract_text(response)}
