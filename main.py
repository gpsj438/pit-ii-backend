from typing import Annotated
from fastapi import FastAPI, Request, Header, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware

import logging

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
async def read_index(request: Request):
    return templates.TemplateResponse("pages/index.html", {"request": request})

@app.get("/about")
async def read_about(request: Request):
    return templates.TemplateResponse("pages/about.html", {"request": request})

# TODO: esse endpoint tem que checar se o usuário está logado e redirecioná-lo para /
@app.get("/auth")
async def read_auth(request: Request):
    return templates.TemplateResponse("pages/auth.html", {"request": request})

@app.get("/signup")
async def register_user(request: Request):

    if request.headers.get("referer") == "jorge":
        return {"message": "Hello World"}

    import model.connectdb as dbquery
    import model.auth as auth

    # TODO: implementar um teste para confirmar que sempre são gerados IDs únicos
    try:
        logging.info("starting db client")
        spb = dbquery.init_client()
        uid = auth.gen_user()

        logging.info("querying db")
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
async def check_auth(request: Request):
    return RedirectResponse("/", status_code=302)

@app.get("/products")
async def check_auth(request: Request):
    return RedirectResponse("/", status_code=302)

# Esse endpoint pega o UID e a senha e checa para ver se eles estão corretos.
# Adicionalmente, setta um cookie para lembrar o login do usuário e redireciona ele para a página inicial.
@app.post("/api/auth")
async def check_auth(request: Request):
    return RedirectResponse("/", status_code=302)

@app.post("/api/signup")
async def check_auth(uid: Annotated[int, Form()], password: Annotated[str, Form()]):
    return RedirectResponse("/", status_code=302)
