import model.connectdb as dbquery
from dotenv import *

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

