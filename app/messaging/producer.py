import json
from confluent_kafka import Producer
from app.core.config import settings
def publish_document_uploaded(document_id: str):
    producer=Producer({"bootstrap.servers":settings.kafka_bootstrap_servers})
    producer.produce(settings.kafka_topic,key=document_id,value=json.dumps({"event":"document.uploaded","document_id":document_id}))
    producer.flush(10)
