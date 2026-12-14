from sqs_lambda_handler import handler


def test_only_the_bad_message_is_reported():
    event = {"Records": [
        {"messageId": "m1", "body": '{"app_id": "com.bank.app"}'},
        {"messageId": "m2", "body": '{"wrong": 1}'},
        {"messageId": "m3", "body": "not json"},
    ]}
    assert handler(event, None) == {"batchItemFailures": [{"itemIdentifier": "m2"}, {"itemIdentifier": "m3"}]}
