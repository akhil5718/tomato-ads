"""Streamlit ASGI launcher. Keep all routes on the same origin."""
from pathlib import Path
import json
import streamlit as st
from starlette.routing import Route
from starlette.responses import JSONResponse, FileResponse
from starlette.concurrency import run_in_threadpool
from analyst import ask, query

BASE=Path(__file__).resolve().parent

async def api(request):
    body=bytearray()
    async for chunk in request.stream():
        if len(body)+len(chunk)>4096:
            return JSONResponse({'error':'Question too long'},status_code=400)
        body.extend(chunk)
    try:
        question=json.loads(body)['question']
        if not isinstance(question,str) or not question.strip() or len(question)>512:
            raise ValueError
        question.encode('utf8')
    except (ValueError,KeyError,TypeError,RecursionError):
        return JSONResponse({'error':'Provide a question of 1–512 characters'},status_code=400)
    return JSONResponse(await run_in_threadpool(ask,question))

def health(request):
    return JSONResponse({'ok':bool(query('select 1 from summary limit 1'))})

def report(request):
    return FileResponse(BASE/'Boost-Executive-Report.pdf',media_type='application/pdf')

app=st.App(str(BASE/'streamlit_app.py'),routes=[
    Route('/api/ask',api,methods=['POST']),
    Route('/healthz',health,methods=['GET']),
    Route('/Boost-Executive-Report.pdf',report,methods=['GET']),
])
