import random
from datetime import datetime, timedelta, timezone

from app.db.database import SessionFactory, engine
from app.db.models import DbUser, DbFile, DbTransmissionMetric, Base

from app.api.utils import hash_password

Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)


def seed_database():
    with SessionFactory() as session:
        # Clear existing test data
        session.query(DbTransmissionMetric).delete()
        session.query(DbFile).delete()
        session.query(DbUser).delete()

        users_data = [
            ("narutouzumaki", "naruto@konoha.com", "rasengan"),
            ("frodobaggins", "frodo@shire.com", "whydidnttheeagles"),
            ("walterwhite", "walter@albuquerque.com", "saymyname"),
        ]

        transmission_paths = ["5G", "4G", "NB-IoT", "LTE-M"]

        for username, email, password in users_data:
            user = DbUser(
                username=username,
                email=email,
                hashed_password=hash_password(password),
                disabled=False,
            )

            session.add(user)
            session.flush()

            # Exactly 2 files per user
            for i in range(2):
                file = DbFile(
                    filename=f"{username}_file_{i + 1}.dat",
                    size=random.randint(1024, 100_000_000),
                    owner_id=user.id,
                )

                session.add(file)
                session.flush()

                
                send_time = datetime.now(timezone.utc) - timedelta(
                    days=random.randint(0, 7),
                    minutes=random.randint(0, 1440),
                )

                rtt = round(random.uniform(1, 250), 2)

                metric = DbTransmissionMetric(
                    size=file.size,
                    send_time=send_time,
                    recv_time=send_time + timedelta(milliseconds=rtt/2),
                    rtt=rtt,
                    transmission_path=random.choice(transmission_paths),
                    file_id=file.id,
                )

                session.add(metric)

        session.commit()
        print("Database successfully seeded!")


if __name__ == "__main__":
    seed_database()
