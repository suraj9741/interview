"""Offline unit test with a fake EC2 client (no AWS account needed): pip install boto3 pytest; pytest -q"""
import datetime as dt

import stale_snapshots

NOW = dt.datetime.now(dt.timezone.utc)


class FakePaginator:
    def __init__(self, pages):
        self.pages = pages

    def paginate(self, **_):
        return iter(self.pages)


class FakeEC2:
    """Returns snapshots in TWO pages, to prove the paginator loop reads every page."""

    def describe_images(self, Owners):
        return {"Images": [{"BlockDeviceMappings": [{"Ebs": {"SnapshotId": "snap-ami"}}]}]}

    def get_paginator(self, name):
        assert name == "describe_snapshots"
        return FakePaginator([
            {"Snapshots": [{"SnapshotId": "snap-old", "StartTime": NOW - dt.timedelta(days=90), "VolumeSize": 8}]},
            {"Snapshots": [
                {"SnapshotId": "snap-new", "StartTime": NOW - dt.timedelta(days=2), "VolumeSize": 8},
                {"SnapshotId": "snap-ami", "StartTime": NOW - dt.timedelta(days=200), "VolumeSize": 8},
            ]},
        ])


def test_only_old_unused_snapshots_are_stale():
    ids = {s["SnapshotId"] for s in stale_snapshots.stale_snapshots(FakeEC2(), 30)}
    assert ids == {"snap-old"}   # snap-new is too young; snap-ami backs an AMI
