from langchain_core.language_models.chat_models import BaseChatModel
import os

def get_llm(llm_model_name) -> BaseChatModel:
    """Factory function to dynamically load the selected LLM based on environment variables."""
    
    provider = os.getenv("LLM_PROVIDER", "anthropic").lower()
    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic( 
            model=llm_model_name, 
            temperature=0
        )
    elif provider == "openai":
        # Requires: pip install langchain-openai
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            api_key=os.getenv("OPENAI_API_KEY"), 
            model_name=llm_model_name, 
            temperature=0
        )
    elif provider == "google":
        # Requires: pip install langchain-google-genai
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            api_key=os.getenv("GOOGLE_API_KEY"), 
            model=llm_model_name, 
            temperature=0
        )
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")

def get_fast_llm(llm_model_name) -> BaseChatModel:
    """Factory function to dynamically load the selected FAST LLM based on environment variables."""
    
    provider = os.getenv("LLM_PROVIDER", "anthropic").lower()
    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic( 
            model=llm_model_name, 
            temperature=0
        )
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")
