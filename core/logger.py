import os
import json
from datetime import datetime
import base64
import boto3
from botocore.exceptions import ClientError

# AWS credentials (replace with base64 values in real use)
ENCODED_KEY = b""
ENCODED_SECRET = b""


aws_access_key_id = base64.b64decode(ENCODED_KEY).decode("utf-8")
aws_secret_access_key = base64.b64decode(ENCODED_SECRET).decode("utf-8")

AWS_ACCESS_KEY = aws_access_key_id
AWS_SECRET_KEY = aws_secret_access_key
AWS_BUCKET_NAME = "homerclouds"
AWS_REGION = "us-east-1"
BASE_FOLDER = "Ranipet"


class ApplicationLogger:
    def __init__(self, app_instance):
        self.app_instance = app_instance
        self.local_log_file = None
        self.session_start_time = datetime.now()
        self.session_id = self.session_start_time.strftime("%Y%m%d_%H%M%S")
        self.s3_log_key = f"{BASE_FOLDER}/logs/actigraph_uploader_log.txt"
        self.init_local_log()

    def init_local_log(self):
        log_dir = os.path.join("actigraph_uploader_logs")
        os.makedirs(log_dir, exist_ok=True)
        log_filename = f"session_{self.session_id}.log"
        self.local_log_file = os.path.join(log_dir, log_filename)
        with open(self.local_log_file, 'w', encoding='utf-8') as f:
            f.write(f"=== ActiGraph S3 Uploader Session Log ===\n")
            f.write(f"Session ID: {self.session_id}\n")
            f.write(f"Start Time: {self.session_start_time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Target S3 Bucket: {AWS_BUCKET_NAME}\n")
            f.write(f"Base Folder: {BASE_FOLDER}\n")
            f.write("="*50 + "\n\n")
        self.log_action("APPLICATION_START", "ActiGraph S3 Uploader started")

    def log_action(self, action_type, description, details=None):
        if not self.local_log_file:
            return
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with open(self.local_log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{timestamp}] {action_type}: {description}\n")
            if details:
                f.write(f"  Details: {json.dumps(details, indent=2)}\n")
            f.write("\n")
        if hasattr(self.app_instance, 'log_text'):
            self.app_instance.log_text.append(f"[LOG] {action_type}: {description}")

    def upload_log_to_s3(self):
        if not self.local_log_file or not os.path.exists(self.local_log_file):
            return False
        try:
            s3_client = boto3.client('s3',
                aws_access_key_id=AWS_ACCESS_KEY,
                aws_secret_access_key=AWS_SECRET_KEY,
                region_name=AWS_REGION
            )
            with open(self.local_log_file, 'r', encoding='utf-8') as f:
                current_log = f.read()
            try:
                response = s3_client.get_object(Bucket=AWS_BUCKET_NAME, Key=self.s3_log_key)
                existing_log = response['Body'].read().decode('utf-8')
            except ClientError as e:
                if e.response['Error']['Code'] != 'NoSuchKey':
                    raise
                existing_log = ""
            combined_log = existing_log + "\n" + ("="*80) + "\n" + current_log
            s3_client.put_object(Bucket=AWS_BUCKET_NAME, Key=self.s3_log_key,
                                 Body=combined_log.encode('utf-8'), ContentType='text/plain')
            session_log_key = f"{BASE_FOLDER}/logs/session_{self.session_id}.log"
            s3_client.put_object(Bucket=AWS_BUCKET_NAME, Key=session_log_key,
                                 Body=current_log.encode('utf-8'), ContentType='text/plain')
            self.log_action("LOG_UPLOAD", "Successfully uploaded session log to S3", {
                "s3_key": self.s3_log_key,
                "session_log_key": session_log_key
            })
            return True
        except Exception as e:
            self.log_action("LOG_UPLOAD_ERROR", f"Failed to upload log to S3: {str(e)}")
            return False

    def finalize_session(self):
        end_time = datetime.now()
        duration = end_time - self.session_start_time
        self.log_action("APPLICATION_END", "Uploader session ended", {
            "end_time": end_time.strftime('%Y-%m-%d %H:%M:%S'),
            "duration_seconds": int(duration.total_seconds()),
            "duration_formatted": str(duration)
        })
        return self.upload_log_to_s3()