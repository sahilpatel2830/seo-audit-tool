from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "SEO Audit Tool"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Crawl settings
    MAX_PAGES: int = 50
    CRAWL_TIMEOUT: int = 10
    MAX_PAGE_SIZE_KB: int = 2048

    # SEO rules
    TITLE_MIN: int = 30
    TITLE_MAX: int = 65
    META_DESC_MIN: int = 70
    META_DESC_MAX: int = 160

    # Storage
    STORAGE_PATH: str = "./data"

    class Config:
        env_file = ".env"


settings = Settings()
