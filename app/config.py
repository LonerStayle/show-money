from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://show:show@db:5432/showmoney"

    # Cycle 3 — DART OpenAPI key (없으면 어댑터 skip).
    dart_api_key: str | None = None

    # Cycle 4 — 정부24 / 공공데이터포털 청년 정책 OpenAPI key (없으면 어댑터 skip).
    gov24_api_key: str | None = None

    # Cycle 5 — RSS 피드 목록 (raw). 형식: url|category|source_id_suffix, 콤마 구분.
    # 빈 문자열이면 RssAdapter silent skip. 파싱은 RssAdapter._parse_feeds() 가 담당.
    rss_feeds: str = ""

    # Cycle 3 — CORS 화이트리스트 origin (콤마 구분).
    allowed_origins: str = "http://localhost:6993"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def allowed_origins_list(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


settings = Settings()
