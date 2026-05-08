"""
routers/resources.py
Handles free book/resource library:
  GET  /resources              — public: list all published resources
  POST /admin/resources        — admin: add a new resource
  PUT  /admin/resources/{id}   — admin: update a resource
  DELETE /admin/resources/{id} — admin: delete a resource
"""

import re
import logging
from datetime import datetime
from typing import Optional
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from pydantic import BaseModel, Field

from database import get_db
from routers.admin import require_admin

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Resources"])


# ── Models ───────────────────────────────────────────────────────

class ResourceCreate(BaseModel):
    title:        str = Field(..., min_length=1, max_length=200)
    author:       str = Field(..., min_length=1, max_length=150)
    category:     str = Field(..., min_length=1, max_length=80)
    description:  str = Field(..., min_length=1, max_length=600)
    drive_link:   str = Field(..., min_length=10)   # Google Drive shareable link
    cover_color:  Optional[str] = "#ff6b1a"          # hex colour for card accent
    is_published: bool = True


class ResourceUpdate(BaseModel):
    title:        Optional[str] = None
    author:       Optional[str] = None
    category:     Optional[str] = None
    description:  Optional[str] = None
    drive_link:   Optional[str] = None
    cover_color:  Optional[str] = None
    is_published: Optional[bool] = None


# ── Google Drive link converter ───────────────────────────────────

def convert_drive_link(link: str) -> dict:
    """
    Converts any Google Drive shareable link format to:
    - direct_download: forces browser download (for the download button)
    - preview:         embeds preview in browser
    - file_id:         the raw Drive file ID

    Supported input formats:
    - https://drive.google.com/file/d/{FILE_ID}/view?usp=sharing
    - https://drive.google.com/open?id={FILE_ID}
    - https://docs.google.com/document/d/{FILE_ID}/edit
    """
    file_id = None

    # Format 1: /file/d/{id}/
    match = re.search(r'/file/d/([a-zA-Z0-9_-]+)', link)
    if match:
        file_id = match.group(1)

    # Format 2: ?id={id}
    if not file_id:
        match = re.search(r'[?&]id=([a-zA-Z0-9_-]+)', link)
        if match:
            file_id = match.group(1)

    # Format 3: /d/{id}/ (Docs, Sheets, etc.)
    if not file_id:
        match = re.search(r'/d/([a-zA-Z0-9_-]+)', link)
        if match:
            file_id = match.group(1)

    if not file_id:
        raise ValueError(
            "Could not extract a file ID from the Google Drive link. "
            "Make sure it's a valid shareable link."
        )

    return {
        "file_id":         file_id,
        "direct_download": f"https://drive.google.com/uc?export=download&id={file_id}",
        "preview":         f"https://drive.google.com/file/d/{file_id}/preview",
        "view":            f"https://drive.google.com/file/d/{file_id}/view",
    }


def _serialize(doc: dict) -> dict:
    """Convert ObjectId to string for JSON serialization."""
    doc["id"] = str(doc.pop("_id"))
    return doc


# ── Public endpoint ───────────────────────────────────────────────

@router.get(
    "/resources",
    summary="List all published resources (public)",
)
async def list_resources(
    category: Optional[str] = Query(None, description="Filter by category"),
    search:   Optional[str] = Query(None, description="Search by title or author"),
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """
    Public endpoint — returns all published resources.
    Supports optional filtering by category and text search.
    """
    query: dict = {"is_published": True}

    if category:
        query["category"] = {"$regex": category, "$options": "i"}

    if search:
        query["$or"] = [
            {"title":       {"$regex": search, "$options": "i"}},
            {"author":      {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}},
        ]

    cursor = db.resources.find(query).sort("created_at", -1)
    docs   = await cursor.to_list(length=100)

    return {
        "total":     len(docs),
        "resources": [_serialize(doc) for doc in docs],
    }


# ── Admin endpoints ───────────────────────────────────────────────

@router.get(
    "/admin/resources",
    summary="List ALL resources including drafts (admin)",
)
async def list_all_resources(
    db: AsyncIOMotorDatabase = Depends(get_db),
    _:  str = Depends(require_admin),
):
    """Returns all resources (published + drafts) for the admin dashboard."""
    cursor = db.resources.find({}).sort("created_at", -1)
    docs   = await cursor.to_list(length=200)
    return {
        "total":     len(docs),
        "resources": [_serialize(doc) for doc in docs],
    }


@router.post(
    "/admin/resources",
    status_code=status.HTTP_201_CREATED,
    summary="Add a new resource (admin)",
)
async def create_resource(
    payload: ResourceCreate,
    db:  AsyncIOMotorDatabase = Depends(get_db),
    _:   str = Depends(require_admin),
):
    """
    Admin creates a new resource.
    Accepts a Google Drive shareable link and converts it automatically
    to a direct download URL and preview URL.
    """
    try:
        links = convert_drive_link(payload.drive_link)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    doc = {
        "title":           payload.title.strip(),
        "author":          payload.author.strip(),
        "category":        payload.category.strip(),
        "description":     payload.description.strip(),
        "drive_link":      payload.drive_link,
        "file_id":         links["file_id"],
        "download_url":    links["direct_download"],
        "preview_url":     links["preview"],
        "view_url":        links["view"],
        "cover_color":     payload.cover_color or "#ff6b1a",
        "is_published":    payload.is_published,
        "download_count":  0,
        "created_at":      datetime.utcnow(),
        "updated_at":      datetime.utcnow(),
    }

    result = await db.resources.insert_one(doc)
    doc["id"] = str(result.inserted_id)
    doc.pop("_id", None)

    logger.info(f"Resource created: '{payload.title}' by {payload.author}")
    return {"message": "Resource created successfully", "resource": doc}


@router.put(
    "/admin/resources/{resource_id}",
    summary="Update a resource (admin)",
)
async def update_resource(
    resource_id: str,
    payload: ResourceUpdate,
    db:  AsyncIOMotorDatabase = Depends(get_db),
    _:   str = Depends(require_admin),
):
    try:
        oid = ObjectId(resource_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid resource ID")

    updates: dict = {"updated_at": datetime.utcnow()}

    if payload.title        is not None: updates["title"]        = payload.title.strip()
    if payload.author       is not None: updates["author"]       = payload.author.strip()
    if payload.category     is not None: updates["category"]     = payload.category.strip()
    if payload.description  is not None: updates["description"]  = payload.description.strip()
    if payload.cover_color  is not None: updates["cover_color"]  = payload.cover_color
    if payload.is_published is not None: updates["is_published"] = payload.is_published

    if payload.drive_link is not None:
        try:
            links = convert_drive_link(payload.drive_link)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        updates["drive_link"]   = payload.drive_link
        updates["file_id"]      = links["file_id"]
        updates["download_url"] = links["direct_download"]
        updates["preview_url"]  = links["preview"]
        updates["view_url"]     = links["view"]

    result = await db.resources.update_one({"_id": oid}, {"$set": updates})

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Resource not found")

    return {"message": "Resource updated successfully"}


@router.delete(
    "/admin/resources/{resource_id}",
    summary="Delete a resource (admin)",
)
async def delete_resource(
    resource_id: str,
    db:  AsyncIOMotorDatabase = Depends(get_db),
    _:   str = Depends(require_admin),
):
    try:
        oid = ObjectId(resource_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid resource ID")

    result = await db.resources.delete_one({"_id": oid})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Resource not found")

    return {"message": "Resource deleted successfully"}


@router.post(
    "/resources/{resource_id}/track-download",
    summary="Track a download click (public)",
    include_in_schema=False,
)
async def track_download(
    resource_id: str,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """Increments download_count when a user clicks download. Fire-and-forget."""
    try:
        oid = ObjectId(resource_id)
        await db.resources.update_one({"_id": oid}, {"$inc": {"download_count": 1}})
    except Exception:
        pass
    return {"ok": True}