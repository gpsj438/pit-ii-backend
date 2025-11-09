import os
import logging
from supabase import create_client, Client

# https://supabase.com/docs/reference/python/initializing
url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")
logging.info("starting db client")
supabase: Client = create_client(url, key)

# equivale a um SELECT "algo", se você quiser um SELECT "algo" WHERE "outro", veja: exists_in
def query_db(spb: Client, tablename: str, select: str):

    response = (
        spb.table(tablename)
        .select(select)
        .execute()
    )

    return response

# https://supabase.com/docs/reference/python/eq
def exists_in(spb: Client, tablename: str, select: str, column: str,  value: str):

    logging.info("querying db")
    response = (
        spb.table(tablename)
        .select(select)
        .eq(column, value)
        .execute()
    )

    return response

# https://supabase.com/docs/reference/python/select "Query referenced tables through a join table"
def join_in(spb: Client, basetable: str, select_columns: str):
    response = (
        supabase.table(basetable)
        .select(select_columns)
        .execute()
    )

    return response

def insert(spb: Client, tablename: str, what: dict):

    response = (
        spb.table(tablename)
        .insert(what)
        .execute()
    )

    return response
