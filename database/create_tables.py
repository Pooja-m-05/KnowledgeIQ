
from database.connection import engine
from database.models import Base

def create_tables():

    try:
        Base.metadata.create_all(bind=engine)

        print("KnowledgeIQ Tables Created Successfully!")
        print("----------------------------------------")

        for table_name in Base.metadata.tables:
            print(f"Table created: {table_name}")

        print("----------------------------------------")

    except Exception as error:
        print("Error creating tables:", error)


if __name__ == "__main__":
    create_tables()
