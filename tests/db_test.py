from app.db.database import engine, create_db, SessionFactory, model_to_dict
from app.db.models import DbUser, DbFile, DbTransmissionMetric
from sqlalchemy import text, inspect, Table, MetaData, select, update, delete
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone

# create_db()

# inspector = inspect(engine)

# print(f"{'='*50}")
# print(f"\n\n{inspector.get_table_names()}")
# print(f"{'='*50}")


# with SessionFactory() as session:
#     metric = DbTransmissionMetric(
#         size=123456,
#         send_time=datetime.now(),
#         recv_time=datetime.now(),
#         rtt=12.8,
#     )

#     session.add(metric)
#     session.commit()

print(f"{'='*50}")

with SessionFactory() as session:
    users = session.scalars(select(DbFile)).all()
    for u in users:
        print(model_to_dict(u))


# print(f"{'='*50}")
# for d in data:
#     print(d)
# print(f"{'='*50}")
