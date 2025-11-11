import model.connectdb as dbquery
from dotenv import *
from model.auth import gen_user as gen_note

def get_products_list(spb, table=CURRENT_ITM_TABLE, columns="*"):
    res = dbquery.query_db(spb, table, columns)
    return res

def parse_db_data_item(data: list):
    parsed = []
    for item in data:
        temp = {}
        print(item)
        temp['id'] = item.get(CURRENT_ITM_ID_COLUMN)
        temp['name'] = item.get(CURRENT_ITM_NAME_COLUMN)
        temp['price'] = item.get(CURRENT_ITM_PRICE_COLUMN)
        temp['path'] = get_image_path(str(temp.get('id')))
        parsed.append(temp)
    return parsed

def get_image_path(id):
    prefix = "/static/assets"
    paths= {
        "1" : f"{prefix}/Coffee_jelly_and_soft_serve_ice_cream_parfait.jpg",
        "2" : f"{prefix}/Coffee_9.jpg",
        "3" : f"{prefix}/Coffee_02.jpg",
    }
    path = paths.get(id)
    if path is not None:
        return path
    return paths["2"]

# em produção, nós validariamos o token de sessão.
def make_purchase(spb, uid, st, productid):
    rcpt = gen_note()

    # em teoria isso aq é uma race condition...
    query_result = dbquery.exists_in(spb, CURRENT_ITM_TABLE, CURRENT_ITM_PRICE_COLUMN, CURRENT_ITM_ID_COLUMN, productid)
    price = query_result.data[0].get(CURRENT_ITM_PRICE_COLUMN)

    from time import gmtime, strftime
    # Isso aqui provavelmente vai ter um problema de conversão de fuso horário
    current = strftime("%Y-%m-%d", gmtime())

    res = dbquery.insert(spb, CURRENT_ORDR_TABLE, {CURRENT_ORDR_CST_COLUMN: uid, CURRENT_ORDR_RCPT_COLUMN: rcpt, CURRENT_ORDR_METHOD_COLUMN: "Monero", CURRENT_ORDR_PRICE_COLUMN: price, CURRENT_ORDR_DATE_COLUMN: current, CURRENT_ORDR_STS_COLUMN: "completed",})

