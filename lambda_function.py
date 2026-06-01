from mangum import Mangum
from app.main import app

asgi_handler = Mangum(app)

def lambda_handler(event, context):
    return asgi_handler(event, context)