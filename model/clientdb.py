import os
from supabase import create_client, Client
import logging
import dotenv

# https://supabase.com/docs/reference/python/initializing
url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")
logging.info("starting db client")
supabase: Client = create_client(url, key)
