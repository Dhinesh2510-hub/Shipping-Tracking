from supabase import create_client, Client
import os
from typing import Optional, BinaryIO
from app.config import settings

class StorageService:
    def __init__(self):
        self.supabase_url = settings.SUPABASE_URL
        self.supabase_key = settings.SUPABASE_SERVICE_ROLE_KEY
        self.client: Optional[Client] = None
        
        if self.supabase_url and self.supabase_key:
            self.client = create_client(self.supabase_url, self.supabase_key)

    def ensure_bucket(self, bucket_name: str, public: bool = False):
        """Ensure the storage bucket exists, create if not."""
        if not self.client:
            return False
            
        try:
            # Check if bucket exists
            buckets = self.client.storage.list_buckets()
            exists = any(b.name == bucket_name for b in buckets)
            
            if not exists:
                self.client.storage.create_bucket(bucket_name, options={"public": public})
                return True
            return True
        except Exception as e:
            print(f"Error ensuring bucket {bucket_name}: {e}")
            return False

    def upload_file(self, bucket_name: str, file_path: str, file_content: BinaryIO, content_type: str = "application/octet-stream"):
        """Upload a file to a specific bucket."""
        if not self.client:
            return None
            
        try:
            response = self.client.storage.from_(bucket_name).upload(
                path=file_path,
                file=file_content,
                file_options={"content-type": content_type, "x-upsert": "true"}
            )
            return response
        except Exception as e:
            print(f"Error uploading file to {bucket_name}/{file_path}: {e}")
            return None

    def get_public_url(self, bucket_name: str, file_path: str):
        """Get the public URL for a file."""
        if not self.client:
            return None
        return self.client.storage.from_(bucket_name).get_public_url(file_path)

    def list_files(self, bucket_name: str, path: str = ""):
        """List files in a bucket path."""
        if not self.client:
            return []
        try:
            return self.client.storage.from_(bucket_name).list(path)
        except Exception as e:
            print(f"Error listing files in {bucket_name}: {e}")
            return []

storage_service = StorageService()
