from fastapi import FastAPI
app = FastAPI(title='Hospital Analytics Service')
@app.get('/health')
def health():
    return {'status': 'ok'}
# Future analytics must require authenticated service-to-service access.
