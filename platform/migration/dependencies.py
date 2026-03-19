"""
RIDP Migration - Dependency Analyzer
Parses dependency files to identify databases, caches, queues, and external services.
"""
from dataclasses import dataclass, field
from typing import List

from .scanner import ProjectScan


@dataclass
class DependencyReport:
    uses_postgres: bool = False
    uses_redis: bool = False
    uses_mongo: bool = False
    uses_mysql: bool = False
    uses_kafka: bool = False
    uses_s3: bool = False
    uses_celery: bool = False
    uses_elasticsearch: bool = False
    # Raw service hints (for things we can't fully map)
    unknown_services: List[str] = field(default_factory=list)


# Keyword maps for each supported service
_SERVICE_KEYWORDS = {
    "uses_postgres":       ["psycopg2", "psycopg", "asyncpg", "sqlalchemy", "postgres", "pg8000", "databases[postgresql]"],
    "uses_redis":          ["redis", "aioredis", "celery"],
    "uses_mongo":          ["pymongo", "motor", "mongoengine", "mongoose", "mongodb"],
    "uses_mysql":          ["mysqlclient", "pymysql", "mysql2", "mysql-connector"],
    "uses_kafka":          ["kafka-python", "confluent-kafka", "kafkajs", "faust"],
    "uses_s3":             ["boto3", "botocore", "s3", "minio", "aws-sdk", "s3.client"],
    "uses_celery":         ["celery"],
    "uses_elasticsearch":  ["elasticsearch", "elastic-apm"],
}


class DependencyAnalyzer:
    """
    Inspects all available dependency sources from a ProjectScan and
    returns a DependencyReport about what external services are used.
    """

    def analyze(self, scan: ProjectScan) -> DependencyReport:
        report = DependencyReport()

        combined_text = self._collect_text(scan)
        combined_lower = combined_text.lower()

        for field_name, keywords in _SERVICE_KEYWORDS.items():
            if any(kw in combined_lower for kw in keywords):
                setattr(report, field_name, True)

        return report

    def _collect_text(self, scan: ProjectScan) -> str:
        parts = []

        # Python deps
        if scan.requirements_txt_content:
            parts.append(scan.requirements_txt_content)
        if scan.pyproject_toml_content:
            parts.append(scan.pyproject_toml_content)

        # Node deps
        if scan.package_json:
            import json
            parts.append(json.dumps(scan.package_json))

        # Cargo
        if scan.cargo_toml_content:
            parts.append(scan.cargo_toml_content)

        # Also scan all source files for common patterns (env var references, import statements)
        for path in scan.files:
            if path.suffix in (".py", ".js", ".ts", ".go", ".rs", ".java"):
                try:
                    parts.append(path.read_text(errors="replace"))
                except Exception:
                    pass

        return "\n".join(parts)
