from langchain_openai import ChatOpenAI

from app.core.config import get_settings

settings = get_settings()

llm = ChatOpenAI(
    model=settings.model_name,
    api_key=settings.openai_api_key,
    temperature=0,
)
