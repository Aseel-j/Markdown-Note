from fastapi import FastAPI
from app.controllers.auth_controller import router as auth_router
from app.controllers.notes_controller import router as notes_router
from app.controllers.folder_controller import router as folder_router
from app.controllers.render_controller import router as render_router
from app.controllers.grammar_controller import router as grammar_router
from app.controllers.revision_controller import router as revision_router

app = FastAPI()

#auth_router
app.include_router(auth_router)
#notes_router
app.include_router(notes_router)
#folder_router
app.include_router(folder_router)
#render_router
app.include_router(render_router)
#revision_router
app.include_router(revision_router)
#grammar_router
app.include_router(grammar_router)

@app.get("/")
def root():
    return {"message": "API is running 🚀"}