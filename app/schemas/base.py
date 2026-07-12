@app.post("/users", response_model=UserRead, status_code=201)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    try:
        return User.register(db, user)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))