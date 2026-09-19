from pydantic_settings import BaseSettings,SettingsConfigDict
class Settings(BaseSettings):
    openai_api_key:str
    openai_model:str="gpt-5.4"
    embedding_model:str="text-embedding-3-small"
    database_url:str="postgresql+asyncpg://rag:rag@localhost:5432/rag"
    redis_url:str="redis://localhost:6379/0"
    model_config=SettingsConfigDict(env_file=".env",extra="ignore")
settings=Settings()
