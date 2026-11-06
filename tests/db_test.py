from app.db.database import engine, create_db, SessionFactory, model_to_dict
from app.db.models import User
from sqlalchemy import text, inspect, Table, MetaData, select, update

# create_db()

inspector = inspect(engine)

# print(f"\n\n{inspector.get_table_names()}")

spiderman = User(username="peterparker", hashed_password="hashed302957")

print(f"{'='*50}")

with SessionFactory() as session:
    results = session.scalars(select(User)).all()


for r in results:
    print(model_to_dict(r))


print(f"{'='*50}")

with SessionFactory() as session:
    stmt=update(User).where(User.username=="peterparker").values(disabled=True)
    session.execute(stmt)
    session.flush()
    results = session.scalars(select(User)).all()
    for r in results:
        print(model_to_dict(r))

    session.commit()


print(f"{'='*50}")

with SessionFactory() as session:
    results = session.scalars(select(User)).all()


for r in results:
    print(model_to_dict(r))
