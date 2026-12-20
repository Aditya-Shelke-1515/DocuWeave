"""Kafka ingestion consumer: python -m app.messaging.worker"""
import json
from minio import Minio
from app.core.config import settings
from app.database.connection import SessionLocal
from app.database.models import Document
from app.ingestion.pipeline import process_document

def run():
    from confluent_kafka import Consumer
    consumer=Consumer({"bootstrap.servers":settings.kafka_bootstrap_servers,"group.id":"docuweave-ingestion-workers","auto.offset.reset":"earliest","enable.auto.commit":False})
    consumer.subscribe([settings.kafka_topic])
    store=Minio(settings.minio_endpoint,access_key=settings.minio_access_key,secret_key=settings.minio_secret_key,secure=settings.minio_secure)
    while True:
        message=consumer.poll(1.0)
        if message is None: continue
        if message.error(): print(message.error()); continue
        db=SessionLocal()
        try:
            event=json.loads(message.value()); doc=db.get(Document,event["document_id"])
            if doc and doc.status!="indexed":
                obj=store.get_object(settings.minio_bucket,doc.object_key)
                try: data=obj.read()
                finally: obj.close(); obj.release_conn()
                process_document(db,doc,data)
            consumer.commit(message=message)
        except Exception as exc:
            print(f"Processing failed: {exc}; message left uncommitted for retry")
        finally: db.close()
if __name__=="__main__": run()
