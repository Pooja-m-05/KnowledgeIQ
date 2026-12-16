
from sqlalchemy import text
from database.connection import engine


def update_chat_history_table():

    try:
        with engine.begin() as connection:

            # Check whether the column already exists
            result = connection.execute(
                text("""
                    SELECT COUNT(*)
                    FROM information_schema.columns
                    WHERE table_schema = DATABASE()
                    AND table_name = 'search_history'
                    AND column_name = 'generated_answer'
                """)
            )

            column_exists = result.scalar()

            if column_exists:
                print("generated_answer column already exists!")

            else:
                # Add the new column
                connection.execute(
                    text("""
                        ALTER TABLE search_history
                        ADD COLUMN generated_answer TEXT NULL
                    """)
                )

                print("generated_answer column added successfully!")

        print("Chat History database update completed!")

    except Exception as error:
        print("Database update failed!")
        print("Error:", error)


if __name__ == "__main__":
    update_chat_history_table()
