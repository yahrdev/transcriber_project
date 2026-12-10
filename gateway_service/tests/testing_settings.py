"""
test_settings.py

Creates isolated temporary settings for use in tests.
"""

from urllib.parse import urljoin
import tempfile
import os


class TestSettings:
    @staticmethod
    def generate():
        """
        Creates test settings with isolated temporary folders.
        """

        class _Settings:
            settings_name = "testing_settings"
            host = "localhost"
            port = 8000

            downloader_host = "localhost"
            converter_host = "localhost"
            transcriber_host = "localhost"

            downloader_port = 8001
            converter_port = 8002
            transcriber_port = 8003

            downloader_path = "/download"
            converter_path = "/convert"
            transcriber_path = "/transcribe"

            storage_type = "local"
            tools_folder = "tools"

            mongo_url = "mongodb://admin:test_password@localhost:27017/?authSource=admin"
            db_name = "test_gateway_db"
            collection_name = "test_jobs"
            max_upload_mb = 100

            downloader_output_dir = tempfile.mkdtemp()
            converter_output_dir = tempfile.mkdtemp()
            transcriber_output_dir = tempfile.mkdtemp()
            uploaded_files_dir = tempfile.mkdtemp()
            test_folder = os.path.join(
                                        os.path.dirname(os.path.abspath(__file__)),
                                        "files"
                                    )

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

        return _Settings()