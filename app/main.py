import redis
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from src.database import get_db, URLRecord
from src.config import settings
from src.base62 import encode
from pydantic import BaseModel, HttpUrl

app = FastAPI(title="Scalable URL Shortener API")

try:
    redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
    redis_client.ping()
except Exception:
    redis_client = None

class URLCreate(BaseModel):
    target_url: HttpUrl

@app.post("/shorten", status_code=201)
def create_short_url(url_request: URLCreate, db: Session = Depends(get_db)):
    """1. Create record to get ID, 2. Base62 encode ID to get Short URL."""
    # Check if exists
    db_obj = db.query(URLRecord).filter(URLRecord.target_url == str(url_request.target_url)).first()
    if db_obj and db_obj.short_slug:
        return {"short_url": f"{settings.BASE_URL}/{db_obj.short_slug}"}

    # Atomically allocate
    url_record = URLRecord(target_url=str(url_request.target_url))
    db.add(url_record)
    db.commit()
    db.refresh(url_record)
    
    # Generate globally unique base62 string from DB integer PK
    slug = encode(url_record.id)
    url_record.short_slug = slug
    db.commit()
    
    # Store in Redis (Read-through cache warming)
    if redis_client:
        redis_client.setex(f"url:{slug}", settings.CACHE_EXPIRATION_SECONDS, str(url_request.target_url))
        
    return {"short_url": f"{settings.BASE_URL}/{slug}"}

@app.get("/{slug}")
def redirect_to_target(slug: str, db: Session = Depends(get_db)):
    """High-performance redirect. Uses Redis Cache First, falls back to DB."""
    
    # 1. Cache Check O(1)
    if redis_client:
        cached_url = redis_client.get(f"url:{slug}")
        if cached_url:
            # Async queue event for analytics in real world
            return RedirectResponse(cached_url, status_code=307)
            
    # 2. Database Fallback (Cache Miss)
    db_url = db.query(URLRecord).filter(URLRecord.short_slug == slug).first()
    if not db_url:
        raise HTTPException(status_code=404, detail="Short URL not found")
        
    # Increment Click Counter & Re-populate Cache
    db_url.clicks += 1
    db.commit()
    
    if redis_client:
        redis_client.setex(f"url:{slug}", settings.CACHE_EXPIRATION_SECONDS, db_url.target_url)

    return RedirectResponse(db_url.target_url, status_code=307)
    
@app.get("/api/stats/{slug}")
def get_stats(slug: str, db: Session = Depends(get_db)):
    db_url = db.query(URLRecord).filter(URLRecord.short_slug == slug).first()
    if not db_url:
        raise HTTPException(status_code=404, detail="URL not found")
    return {"target_url": db_url.target_url, "clicks": db_url.clicks, "created_at": db_url.created_at}
