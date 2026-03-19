"""
RIDP Migration - Infrastructure Mapper
Maps detected project dependencies to RIDP shared infrastructure services.
"""
from dataclasses import dataclass, field
from typing import List, Dict

from .dependencies import DependencyReport
from .stack import StackInfo


@dataclass
class ServiceMapping:
    ridp_service_name: str        # e.g. shared-postgres
    ridp_container: str           # actual container name in shared-infra
    env_var_map: Dict[str, str]   # env var -> RIDP value
    notes: List[str] = field(default_factory=list)


@dataclass
class MappingReport:
    service_mappings: List[ServiceMapping] = field(default_factory=list)
    extra_services: List[Dict] = field(default_factory=list)   # for compose services not in shared-infra
    network_name: str = "ridp_app_network"
    warnings: List[str] = field(default_factory=list)


class InfrastructureMapper:
    """
    Takes a DependencyReport + StackInfo and produces a MappingReport describing
    which RIDP shared-infra services to use and how to wire them.
    """

    def map(self, deps: DependencyReport, stack: StackInfo) -> MappingReport:
        report = MappingReport()

        if deps.uses_postgres:
            report.service_mappings.append(ServiceMapping(
                ridp_service_name="postgres",
                ridp_container="shared-postgres",
                env_var_map={
                    "DB_HOST": "shared-postgres",
                    "DB_PORT": "5432",
                },
                notes=["Uses RIDP shared PostgreSQL. Bootstrap will create isolated DB."],
            ))

        if deps.uses_redis:
            report.service_mappings.append(ServiceMapping(
                ridp_service_name="redis",
                ridp_container="shared-redis",
                env_var_map={
                    "REDIS_URL": "redis://shared-redis:6379/0",
                    "REDIS_HOST": "shared-redis",
                },
            ))

        if deps.uses_mongo:
            report.service_mappings.append(ServiceMapping(
                ridp_service_name="mongo",
                ridp_container="shared-mongo",
                env_var_map={
                    "MONGO_URL": "mongodb://shared-mongo:27017",
                },
            ))

        if deps.uses_s3:
            report.service_mappings.append(ServiceMapping(
                ridp_service_name="s3",
                ridp_container="shared-s3",
                env_var_map={
                    "AWS_ENDPOINT_URL": "http://shared-s3:3900",
                    "S3_ENDPOINT": "http://shared-s3:3900",
                },
                notes=["Uses RIDP shared Garage S3. Set S3_BUCKET in .env."],
            ))

        if deps.uses_mysql:
            report.warnings.append(
                "⚠️  MySQL detected. RIDP does not have a shared MySQL service. "
                "A standalone mysql container will be generated."
            )
            report.extra_services.append({
                "name": "mysql",
                "image": "mysql:8.0",
                "environment": {
                    "MYSQL_ROOT_PASSWORD": "${MYSQL_ROOT_PASSWORD}",
                    "MYSQL_DATABASE": "${DB_NAME}",
                },
                "volumes": ["mysql_data:/var/lib/mysql"],
            })

        if deps.uses_kafka:
            report.warnings.append(
                "⚠️  Kafka detected. RIDP does not have a shared Kafka service. "
                "A standalone Kafka (KRaft) container will be generated."
            )
            report.extra_services.append({
                "name": "kafka",
                "image": "bitnami/kafka:3.7",
                "environment": {
                    "KAFKA_CFG_NODE_ID": "0",
                    "KAFKA_CFG_PROCESS_ROLES": "broker,controller",
                    "KAFKA_CFG_LISTENERS": "PLAINTEXT://:9092,CONTROLLER://:9093",
                    "KAFKA_CFG_ADVERTISED_LISTENERS": "PLAINTEXT://kafka:9092",
                    "KAFKA_CFG_CONTROLLER_QUORUM_VOTERS": "0@kafka:9093",
                    "KAFKA_CFG_CONTROLLER_LISTENER_NAMES": "CONTROLLER",
                },
            })

        if deps.uses_elasticsearch:
            report.warnings.append(
                "⚠️  Elasticsearch detected. A standalone container will be generated."
            )
            report.extra_services.append({
                "name": "elasticsearch",
                "image": "elasticsearch:8.13.0",
                "environment": {
                    "discovery.type": "single-node",
                    "ES_JAVA_OPTS": "-Xms256m -Xmx256m",
                },
                "volumes": ["es_data:/usr/share/elasticsearch/data"],
            })

        return report
