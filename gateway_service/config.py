"""
config.py

This module reads and provides application configuration settings.
"""
import os
from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from urllib.parse import urljoin


# BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# def abs_path(value: str) -> str:
#     return value if os.path.isabs(value) else os.path.join(BASE_DIR, value)

class Settings(BaseSettings):

    """
    Field names are snake_case (PEP 8).
    Environment variables are matched without case, so in .env they are written in UPPER_CASE
    (for example DOWNLOADER_PATH for downloader_path).
    """

    settings_name: str = "prod_settings"
    max_upload_mb: int = 100
    downloader_path: str  # endpoint path, for example /download
    converter_path: str
    transcriber_path: str
    host: str
    port: int
    downloader_port: int
    converter_port: int
    transcriber_port: int
    downloader_host: str
    converter_host: str
    transcriber_host: str
    storage_type: str = "local"   # Directory where files are currently saved
    tools_folder: str  # The folder for saving executables like ffmpeg for converting
    mongo_url: str
    db_name: str
    collection_name: str
    downloader_output_dir: str
    converter_output_dir: str
    transcriber_output_dir: str
    uploaded_files_dir: str
    redis_url: str


    model_config = ConfigDict(env_file = ".env")

    @property
    def http_base(self) -> str:
        return f"http://{self.host}:{self.port}"

    @property
    def downloader_url(self) -> str:
        base = f"http://{self.downloader_host}:{self.downloader_port}"
        return urljoin(base, self.downloader_path)

    @property
    def converter_url(self) -> str:
        base = f"http://{self.converter_host}:{self.converter_port}"
        return urljoin(base, self.converter_path)

    @property
    def transcriber_url(self) -> str:
        base = f"http://{self.transcriber_host}:{self.transcriber_port}"
        return urljoin(base, self.transcriber_path)

settings = Settings()