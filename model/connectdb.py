import os
from supabase import create_client, Client

def init_client():
    url: str = os.environ.get("SUPABASE_URL")
    key: str = os.environ.get("SUPABASE_KEY")
    supabase: Client = create_client(url, key)
    return supabase

def query_db(spb: Client, tablename: str, select: str):

    response = (
        spb.table(tablename)
        .select(select)
        .execute()
    )

    return response

def exists_in(spb: Client, tablename: str, select: str, column: str,  value: str):

    response = (
        spb.table(tablename)
        .select(select)
        .eq(column, value)
        .execute()
    )

    return response
