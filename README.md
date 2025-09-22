# ActiGraph S3 Uploader

A GUI application for uploading ActiGraph files to AWS S3 with subject name mapping functionality.

## Features

- Select and scan folders containing ActiGraph files
- Automatic subject name extraction from files
- AWS S3 integration with configurable credentials
- Subject name mapping for new subjects
- Progress tracking and detailed upload logs
- Background upload processing

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd actigraph-uploader
```

2. Create a virtual environment and activate it:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the project root with your AWS credentials:
```
AWS_BUCKET_NAME=your-bucket-name
AWS_ACCESS_KEY=your-access-key
AWS_SECRET_KEY=your-secret-key
AWS_REGION=your-region
```

## Usage

1. Run the application:
```bash
python -m actigraph_uploader
```

2. Using the application:
   - Click "Browse Folder" to select a folder containing ActiGraph files
   - Enter your AWS S3 configuration if not set in the .env file
   - Click "Start Upload" to begin the upload process
   - If new subjects are found, you'll be prompted to map them to existing S3 folders
   - Monitor the upload progress in the log window

## Requirements

- Python 3.8+
- PySide6
- boto3
- python-dotenv

## License

MIT License 