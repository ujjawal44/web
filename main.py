from fastapi import FastAPI, Depends, Query
from sqlalchemy.orm import Session
from .database import engine, Base, get_db
from .models import Product
from .scraper import scrape_books

app = FastAPI(title="Book Scraper API")

Base.metadata.create_all(bind=engine)

@app.post("/scrape")
def scrape_and_store(db: Session = Depends(get_db)):
    books = scrape_books()
    db.query(Product).delete()
    db.commit()

    for book in books:
        db.add(Product(title=book["title"], price=book["price"]))

    db.commit()
    return {"message": f"{len(books)} books scraped and stored."}

@app.get("/products")
def get_products(
    search: str = Query(None),
    min_price: float = Query(None),
    max_price: float = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Product)

    if search:
        query = query.filter(Product.title.contains(search))

    results = query.all()

    filtered = []
    for item in results:
        price_value = float(item.price.replace("£", ""))
        if min_price and price_value < min_price:
            continue
        if max_price and price_value > max_price:
            continue
        filtered.append({
            "title": item.title,
            "price": item.price
        })

    return filtered
