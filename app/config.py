from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Where to store/load the scraped catalogue
    CATALOGUE_PATH: str = "data/shl_catalogue.csv"
    # Default recommendations
    DEFAULT_TOP_K: int = 10
    # If query is a URL, max characters to keep from scraped JD
    MAX_JD_CHARS: int = 12000

    # Optional LLM integration (Gemini). If not provided, app falls back to heuristics.
    GEMINI_API_KEY: str | None = None
    GEMINI_MODEL: str = "gemini-1.5-flash"

settings = Settings()
