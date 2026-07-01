# ============================================================
# beranda.py
# Halaman beranda yang terhubung dari login.
# ============================================================

# menampilkan halaman beranda setelah login berhasil
# untuk menampilkan halaman beranda setelah login berhasil
from fastapi import APIRouter, Depends, Request, HTTPException, UploadFile, File as UploadField
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import os
import uuid
#-------------------------------------------------------------
#-------------------------------------------------------------
from database import get_db
from models import User, TaskFile
#untuk menampilkan halaman beranda, kita perlu membuat router dan template
router = APIRouter()
templates = Jinja2Templates(directory="templates")

# Fungsi ini akan menampilkan halaman beranda untuk user yang sudah login.
@router.get("/beranda/{user_id}", response_class=HTMLResponse)
def home_page(user_id: int, request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")

    files = db.query(TaskFile).filter(TaskFile.owner_id == user_id).order_by(TaskFile.uploaded_at.desc()).all()

    return templates.TemplateResponse(request, "beranda.html", {
        "user": user,
        "files": files
    })


# untuk menerima upload file tugas dari user
@router.post("/beranda/{user_id}/upload", response_class=HTMLResponse)
async def upload_tugas(user_id: int, request: Request, upload: UploadFile = UploadField(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")

    # buat nama file unik dan simpan di folder static/uploads
    ext = os.path.splitext(upload.filename)[1]
    unique_name = f"{uuid.uuid4().hex}{ext}"
    saves_dir = os.path.join("static", "uploads")
    os.makedirs(saves_dir, exist_ok=True)
    save_path_rel = f"static/uploads/{unique_name}"
    save_path_abs = os.path.join(saves_dir, unique_name)

    content = await upload.read()
    with open(save_path_abs, "wb") as f:
        f.write(content)

    # simpan info file ke database (simpan path relatif agar bisa di-serve)
    new_file = TaskFile(filename=upload.filename, saved_path=save_path_rel, owner_id=user_id)
    db.add(new_file)
    db.commit()
    db.refresh(new_file)

    files = db.query(TaskFile).filter(TaskFile.owner_id == user_id).order_by(TaskFile.uploaded_at.desc()).all()

    return templates.TemplateResponse(request, "beranda.html", {"user": user, "message": "File berhasil diupload", "files": files})
