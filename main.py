from typing import Annotated
from fastapi import FastAPI, Request, Header, Form, Cookie
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import logging
import model.clientdb as dbquery
import model.auth as auth
import model.shop as shop

# não pretendo instalar uma dependencia para algo que eu posso replicar em 3 linhas de python
import dotenv


app = FastAPI(openapi_url=None)

origins = [
    "https://*.gpsj.me",
    "http://*.gpsj.me",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

templates = Jinja2Templates(directory="./vanilla/templates")

app.mount("/static", StaticFiles(directory="./vanilla/"), name="static")

@app.get("/")
async def read_index(request: Request, uid: Annotated[str | None, Cookie()] = None):
    request.uid = uid
    return templates.TemplateResponse("pages/index.html", {"request": request})

@app.get("/about")
async def read_about(request: Request, uid: Annotated[str | None, Cookie()] = None):
    request.uid = uid
    return templates.TemplateResponse("pages/about.html", {"request": request})

# TODO: esse endpoint tem que checar se o usuário está logado e redirecioná-lo para /
@app.get("/auth")
async def read_auth(request: Request):
    return templates.TemplateResponse("pages/auth.html", {"request": request})

@app.get("/signup")
async def register_user(request: Request):

    # TODO: implementar um teste para confirmar que sempre são gerados IDs únicos
    try:
        spb = dbquery.supabase
        uid = auth.gen_user()

        uid = auth.check_user_exists_and_make_unique(spb, uid, 0)

    except Exception as error:
       logging.error(f"Houve um error consultando a base {error}") 
       return

    # Se chegamos aqui o usuário é único
    request.uid = uid

    context = {
        "request": request
    }

    return templates.TemplateResponse("pages/signup.html", context)

@app.get("/orders")
async def check_orders(request: Request, uid: Annotated[int | str |  None, Cookie()] = None, session_token: Annotated[str | None, Cookie()] = None):

    if uid is None or len(uid) == 0:
        rr = RedirectResponse("/auth", status_code=302)
        return rr

    res = shop.get_orders(dbquery.supabase, uid)
    if len(res.data) > 0:
        request.renderdata=shop.parse_db_data_order(res.data)

    request.uid = uid
    context = {
        "request": request
    }


    return templates.TemplateResponse("pages/orders.html", context)

@app.get("/products")
async def check_products(request: Request, uid: Annotated[int | str | None, Cookie()] = None, session_token: Annotated[str | None, Cookie()] = None):
    res = shop.get_products_list(dbquery.supabase)

    if len(res.data) > 0:
        request.renderdata=shop.parse_db_data_item(res.data)

    if uid:
        request.uid = str(uid)

    context = {
        "request": request
    }

    return templates.TemplateResponse("pages/products.html", context)

# Esse endpoint pega o UID e a senha e checa para ver se eles estão corretos.
# Adicionalmente, setta um cookie para lembrar o login do usuário e redireciona ele para a página inicial.
@app.post("/api/auth")
# https://stackoverflow.com/questions/61433295/fastapi-basicauth-with-cookies-redirect-problem
async def check_auth(request: Request, uid: Annotated[int | str, Form()], password: Annotated[str, Form()], session_token: Annotated[str | None, Cookie()] = None):
    bad = RedirectResponse("/signup", status_code=302)

    uid = auth.sanitize_uid(uid)
    if len(uid) == 0:
        return bad

    uid = int(uid)

    spb = dbquery.supabase
    current_pw = auth.get_user_pw(spb,uid)
    correct_pw = auth.constant_time_compare_pw(password, current_pw)

    if correct_pw:
        rr = RedirectResponse("/", status_code=302)
        session_token = auth.gen_st(spb, uid)
        auth.set_st_for_user(spb, uid, session_token)
        rr.set_cookie(key="session_token", value=session_token)
        rr.set_cookie(key="uid", value=uid)
        return rr

    # TODO: implementar uma página de erro explicando para o usuário que ele deve usar um gerênciador de senhas, pois é impossível recuperar as senhas nesse site.
    return RedirectResponse("https://www.techtarget.com/searchSecurity/definition/password-manager", status_code=302)

@app.get("/logout")
async def logout(request: Request):
    request.uid = ""
    rr = RedirectResponse("/", status_code=302)
    rr.set_cookie(key="session_token", value="")
    rr.set_cookie(key="uid", value="")
    return rr

@app.post("/api/signup")
async def sign_up_user(uid: Annotated[int, Form()], password: Annotated[str, Form()]):
    spb = dbquery.supabase
    res = auth.set_user_pw(spb, uid, password)

    if res:
        rr = RedirectResponse("/", status_code=302) 
        session_token = auth.gen_st(spb, uid)
        auth.create_st_for_user(spb, uid, session_token)
        rr.set_cookie(key="uid", value=uid)
        rr.set_cookie(key="session_token", value=session_token)
        return rr

    # Esse redirecionamento só vai acontecer se o usuário deliberadamente tentar configurar a senha de outro usuário. Então entregamos um easter egg para ele.
    return RedirectResponse("https://youtu.be/2ILWn-YyzTQ", status_code=302)

# para a finalidade desse projeto, essa rota implementará a compra de apenas um item, ao invés de um "carrinho"
@app.get("/buy/{id}")
async def buy_item(id, uid: Annotated[int | str | None, Cookie()], session_token: Annotated[str | None, Cookie()] = None):
    if len(uid) < 1:
        return RedirectResponse("/auth", status_code=302)
    spb = dbquery.supabase
    shop.make_purchase(spb, uid, session_token, id)
    return RedirectResponse("/orders", status_code=302)

@app.post("/edit")
# TODO: esse aqui é mais um exemplo de algo que teria que implementar validação de token, mas não será feito para este app
async def edit_product(request: Request, productnewprice: Annotated[int, Form()], productid: Annotated[str, Form()], uid: Annotated[str | None, Cookie()] = None, session_token: Annotated[str | None, Cookie()] = None):
    if uid == "557370":
        res = shop.edit_product_price(dbquery.supabase, productid, productnewprice)
    return RedirectResponse("/orders", status_code=302)

@app.get("/privacy")
async def privacy():
    return RedirectResponse("/about")
@app.get("/terms")
async def terms():
    return RedirectResponse("/about")
