import os
import logging
import dotenv
from supabase import Client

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

# ex: clientes {"pw_HASH": "012kdaso213"}
def insert(spb: Client, tablename: str, what: dict):

    response = (
        spb.table(tablename)
        .insert(what)
        .execute()
    )

    return response

# ex: spb, cliente, {"PW_HASH": "abc123"}, "ID_CLIENTE", "420"
def update(spb, tablename: str, contents: dict, column: str, what):
    response = (
        spb.table(tablename)
        .update(contents)
        .eq(column , what)
        .execute()
    )
