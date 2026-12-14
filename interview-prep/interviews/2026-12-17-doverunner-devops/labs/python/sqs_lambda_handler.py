"""Lambda function triggered by SQS (event source mapping), with partial batch responses.

Lambda polls the queue and calls handler() with up to `BatchSize` messages. If one message fails, we report only
that message, so the others are deleted and only the failed one returns to the queue (and to the DLQ after
maxReceiveCount attempts). Needs "ReportBatchItemFailures" turned on in the event source mapping.
"""
import json
import logging

log = logging.getLogger()
log.setLevel(logging.INFO)


def process(job):
    """The real work, e.g. seal one uploaded app. Raises on bad input."""
    if "app_id" not in job:
        raise ValueError("missing app_id")
    return f"sealed {job['app_id']}"


def handler(event, context):
    failures = []
    for record in event["Records"]:                    # one record per SQS message
        try:
            job = json.loads(record["body"])
            log.info(process(job))
        except Exception as err:                       # one bad message must not fail the whole batch
            log.error("message %s failed: %s", record["messageId"], err)
            failures.append({"itemIdentifier": record["messageId"]})
    return {"batchItemFailures": failures}             # empty list = every message succeeded
