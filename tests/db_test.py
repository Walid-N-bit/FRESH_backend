from app.db.database import engine, create_db, SessionFactory, model_to_dict
from app.db.models import User, File
from sqlalchemy import text, inspect, Table, MetaData, select, update, delete
from sqlalchemy.exc import IntegrityError

# create_db()

# inspector = inspect(engine)

# print(f"{'='*50}")
# print(f"\n\n{inspector.get_table_names()}")
# print(f"{'='*50}")


with SessionFactory() as session:
    # session.execute(delete(File).where(File.filename=="cat.png"))
    # session.commit()

    new_file = File(filename="car.png", size=1000, owner_id=4)
    session.add(new_file)
    # display all users
    results = session.scalars(select(File)).all()
    data = [model_to_dict(r) for r in results]

    try:
        session.commit()
    except IntegrityError:
        session.rollback()


print(f"{'='*50}")
for d in data:
    print(d)
print(f"{'='*50}")
