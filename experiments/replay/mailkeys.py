"""Measure mentions of project keys in these list samples. No semantic links."""
import argparse
from collections import defaultdict
from email import policy
from email.parser import BytesParser
from pathlib import Path
import re

from flink import notices


KEY = re.compile(rb"\b(?:FLINK|HADOOP|HDFS|YARN|MAPREDUCE)-[0-9]+\b")


def searchable(raw):
    message = BytesParser(policy=policy.default).parsebytes(raw)
    body = message.get_body(preferencelist=("plain",))
    if body is None:
        raise ValueError("No plain text for " + str(message["Message-ID"]))
    return (str(message["Subject"]) + "\n" + body.get_content()).encode()


def records(paths):
    seen = set()
    for path in paths:
        for message, raw in notices(path):
            key = message["Message-ID"]
            if key in seen:
                raise ValueError("Repeated Message-ID " + key)
            seen.add(key)
            yield key, raw


def index(pairs):
    mentions = defaultdict(set)
    for message_id, data in pairs:
        for key in set(KEY.findall(data)):
            mentions[key].add(message_id)
    return mentions


def difference(left, right):
    return sum(len(ids - right.get(key, set())) for key, ids in left.items())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", nargs="+", type=Path)
    args = parser.parse_args()
    raw = index(records(args.archives))
    decoded = index((k, searchable(data)) for k, data in records(args.archives))
    print(len(decoded), "distinct keys")
    print(sum(map(len, decoded.values())), "decoded key and message pairs")
    print(difference(raw, decoded), "raw only")
    print(difference(decoded, raw), "decoded only")
