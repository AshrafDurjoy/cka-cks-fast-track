"""Copy complete local checkpoints to S3, manifest last, skipping steps already uploaded.
Status: not run. On the M1, S3 is LocalStack (localstack.yaml).

  S3_ENDPOINT=http://localstack.ai-train-01:4566 AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test \
    python3 s3_sync.py --dir /ckpt --bucket ckpts --prefix run-1
LocalStack accepts any credentials; "test" is its documented dummy value (not checked).
"""

import argparse
import os

import checkpoint as ck


def _uploaded_manifests(s3, bucket, prefix):
    resp = s3.list_objects_v2(Bucket=bucket, Prefix=prefix + "/")
    return {o["Key"] for o in resp.get("Contents", []) if o["Key"].endswith("MANIFEST.json")}


def sync(s3, root, bucket, prefix):
    """Upload each complete step not yet in S3. Returns the steps uploaded."""
    done = _uploaded_manifests(s3, bucket, prefix)
    uploaded = []
    for step in ck.steps(root):
        step_dir = f"step-{step:08d}"
        manifest_key = f"{prefix}/{step_dir}/MANIFEST.json"
        if manifest_key in done or ck.latest_complete_at(root, step) is None:
            continue
        for name in ck.read(root, step):
            s3.upload_file(ck.shard_path(root, step, name), bucket, f"{prefix}/{step_dir}/{name}.bin")
        s3.upload_file(os.path.join(root, step_dir, "MANIFEST.json"), bucket, manifest_key)
        uploaded.append(step)
    return uploaded


def main():
    import boto3  # only needed for a real run

    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="/ckpt")
    ap.add_argument("--bucket", default="ckpts")
    ap.add_argument("--prefix", default="run-1")
    args = ap.parse_args()
    s3 = boto3.client("s3", endpoint_url=os.environ.get("S3_ENDPOINT"))
    print("uploaded steps:", sync(s3, args.dir, args.bucket, args.prefix))


if __name__ == "__main__":
    main()
