from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
import json
import random
import asyncio

with open("quotes.json", "r", encoding="utf-8") as file:
    quotes_db = json.load(file)


app = FastAPI()

class Quote(BaseModel):
    author: str
    text: str

@app.get("/")
async def welcome_message():
    await asyncio.sleep(0.1)
    return "Welcome to FastAPI project"

@app.get("/quotes")
async def get_list_of_quotes() -> list[Quote]:
    return quotes_db

@app.get("/quotes/random")
async def get_random_quote() -> Quote:
    return random.choice(quotes_db)

@app.get("/quotes/search")
async def search_authors_quotes(author_name: str) -> list[Quote]:
    result = []
    for item in quotes_db:
        if author_name.lower() in item["author"].lower():
            result.append(item)
    return result

@app.get("/quotes/{quote_id}")
async def get_quote_by_id(quote_id: int) -> Quote:
    if 0 <= quote_id < len(quotes_db):
        return quotes_db[quote_id]
    else:
        raise HTTPException(status_code=404, detail=f"Quote with ID {quote_id} not found.")


if __name__ == "__main__":
    uvicorn.run("api:app", reload=True)