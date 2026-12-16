
from database.connection import engine
from database.models import Base, GeneratedNote


def create_notes_table():

    try:
        GeneratedNote.__table__.create(
            bind=engine,
            checkfirst=True
        )

        print("Generated Notes table created successfully!")

        with engine.connect() as connection:
            result = connection.exec_driver_sql(
                "SHOW TABLES LIKE 'generated_notes'"
            )

            if result.fetchone():
                print("MySQL verification successful!")
                print("Table name: generated_notes")

    except Exception as error:
        print("Table creation failed!")
        print("Error:", error)


if __name__ == "__main__":
    create_notes_table()
