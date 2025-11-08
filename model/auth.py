# literalmente um exemplo da documentação do secrets. https://docs.python.org/3/library/secrets.html#module-secrets
import string
import secrets
import model.connectdb as dbquery

CURRENT_CLIENT_TABLE = "cliente"
CURRENT_UID_COLUMN = "ID_GERADO"

def gen_user() -> int:
   alphabet = string.digits
   uid = ''.join(secrets.choice(alphabet) for i in range(10))
   return int(uid) 

def check_user_exists_and_make_unique(spb, uid, count):
   res = is_existing_user(spb, uid)

   if count == 4:
       print("too many database queries")

   if res:
       count += 1
       uid = gen_user()
       print("recurred once")
       uid = check_user_exists_and_make_unique(spb, uid, count)

   if count == 0:
       print("gacha result: got a unique user on my first try! sweet!")

   return uid


def is_existing_user(spb, uid):
   res = dbquery.exists_in(spb, CURRENT_CLIENT_TABLE, CURRENT_UID_COLUMN, CURRENT_UID_COLUMN, uid)

   if len(res.data) == 0:
       return False
   print(uid == res.data[0].get(CURRENT_UID_COLUMN))
   return True
