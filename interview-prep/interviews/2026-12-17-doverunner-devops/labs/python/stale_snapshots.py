#!/usr/bin/env python3
"""List (and optionally delete) EBS snapshots older than N days that no AMI uses.

Usage:
  python3 stale_snapshots.py --region ap-south-1 --days 30            # dry run: report only
  python3 stale_snapshots.py --region ap-south-1 --days 30 --delete   # actually delete
Needs: pip install boto3, and credentials from the usual chain (env, profile, instance/pod role).
"""
import argparse
import datetime as dt
import sys

import boto3
from botocore.exceptions import ClientError


def snapshots_used_by_amis(ec2):
    """Snapshot IDs referenced by AMIs we own: deleting those would break the AMI."""
    used = set()
    for image in ec2.describe_images(Owners=["self"])["Images"]:
        for mapping in image.get("BlockDeviceMappings", []):
            snap = mapping.get("Ebs", {}).get("SnapshotId")
            if snap:
                used.add(snap)
    return used


def stale_snapshots(ec2, days):
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
    used = snapshots_used_by_amis(ec2)
    paginator = ec2.get_paginator("describe_snapshots")       # API returns pages; the paginator walks all of them
    for page in paginator.paginate(OwnerIds=["self"]):
        for snap in page["Snapshots"]:
            if snap["StartTime"] < cutoff and snap["SnapshotId"] not in used:
                yield snap


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", required=True)
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--delete", action="store_true", help="delete instead of only reporting")
    args = ap.parse_args()

    ec2 = boto3.client("ec2", region_name=args.region)
    total_gib = 0
    found = 0
    for snap in stale_snapshots(ec2, args.days):
        found += 1
        total_gib += snap["VolumeSize"]
        age = (dt.datetime.now(dt.timezone.utc) - snap["StartTime"]).days
        print(f"{snap['SnapshotId']}  {snap['VolumeSize']:>5} GiB  {age:>4} days  {snap.get('Description', '')}")
        if args.delete:
            try:
                ec2.delete_snapshot(SnapshotId=snap["SnapshotId"])
            except ClientError as err:                          # e.g. InvalidSnapshot.InUse: report and carry on
                print(f"  could not delete: {err.response['Error']['Code']}", file=sys.stderr)
    action = "deleted" if args.delete else "would delete (dry run)"
    print(f"\n{found} snapshots, {total_gib} GiB {action}")


if __name__ == "__main__":
    main()
