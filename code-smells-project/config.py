import os

DATABASE = os.getenv("SHOP_DB", "loja.db")
SECRET_KEY = os.getenv("SECRET_KEY")
PORT = int(os.getenv("PORT", "5000"))
