import string
import secrets
import model.connectdb as dbquery

CURRENT_CLIENT_TABLE = "cliente"
CURRENT_UID_COLUMN = "ID_GERADO"
# Em um ambiente real isso seria um hash, com salt e talvez pepper. Mas para essa demo eu não pretendo adicionar complexidade.
CURRENT_PWD_COLUMN = "PW_HASH"

# literalmente um exemplo da documentação do secrets. https://docs.python.org/3/library/secrets.html#module-secrets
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

def get_user_pw(spb, uid: int):
   pw_c = CURRENT_PWD_COLUMN
   res = dbquery.exists_in(spb, CURRENT_CLIENT_TABLE, pw_c , CURRENT_UID_COLUMN, uid)
   if len(res.data) == 0:
       return None
   current_pw = res.data[0].get(pw_c)

   return current_pw

# https://docs.python.org/3/library/secrets.html#secrets.compare_digest
def constant_time_compare_pw(pw1, pw2):
   pw1 = bytes(pw1, "UTF-8")
   pw2 = bytes(pw2, "UTF-8")

   return secrets.compare_digest(pw1, pw2)

def gen_st(spb, uid: int):
   alphabet = string.ascii_letters + string.digits
   token = ''.join(secrets.choice(alphabet) for i in range(32))

   return token

def set_user_pw(spb, uid: int, pw: str):
    pw_c = get_user_pw(spb, uid)

    # nao tem senha settada, então o usuário não existe!
    if pw_c is None:
        dbquery.insert(spb, CURRENT_CLIENT_TABLE, {CURRENT_UID_COLUMN: uid, CURRENT_PWD_COLUMN: pw})
        return True
    return False

