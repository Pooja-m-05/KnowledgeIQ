
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError

from database.connection import engine

from database.models import (
    User,
    Document,
    SearchHistory,
    GeneratedNote,
    QuizResult
)


# =====================================
# DATABASE SESSION
# =====================================

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# =====================================
# 1. USER OPERATIONS
# =====================================

def create_user(username, email):
    session = SessionLocal()

    try:
        user = User(
            username=username,
            email=email
        )

        session.add(user)
        session.commit()
        session.refresh(user)

        print("User created successfully!")
        return user

    except SQLAlchemyError as error:
        session.rollback()
        print("Error creating user:", error)
        return None

    finally:
        session.close()


def get_user_by_id(user_id):
    session = SessionLocal()

    try:
        return session.query(User).filter(
            User.id == user_id
        ).first()

    finally:
        session.close()


def get_user_by_email(email):
    session = SessionLocal()

    try:
        return session.query(User).filter(
            User.email == email
        ).first()

    finally:
        session.close()


# =====================================
# 2. DOCUMENT OPERATIONS
# =====================================

def create_document(
    user_id,
    document_name,
    file_type,
    file_path,
    file_size
):
    session = SessionLocal()

    try:
        document = Document(
            user_id=user_id,
            document_name=document_name,
            file_type=file_type,
            file_path=file_path,
            file_size=file_size,
            processing_status="pending"
        )

        session.add(document)
        session.commit()
        session.refresh(document)

        print("Document saved successfully!")
        return document

    except SQLAlchemyError as error:
        session.rollback()
        print("Error saving document:", error)
        return None

    finally:
        session.close()


def get_documents_by_user(user_id):
    session = SessionLocal()

    try:
        return session.query(Document).filter(
            Document.user_id == user_id
        ).all()

    finally:
        session.close()


def get_document_by_id(document_id):
    session = SessionLocal()

    try:
        return session.query(Document).filter(
            Document.id == document_id
        ).first()

    finally:
        session.close()


def update_document_status(document_id, status):
    session = SessionLocal()

    try:
        document = session.query(Document).filter(
            Document.id == document_id
        ).first()

        if document is None:
            print("Document not found!")
            return False

        document.processing_status = status
        session.commit()

        print("Document status updated successfully!")
        return True

    except SQLAlchemyError as error:
        session.rollback()
        print("Error updating document:", error)
        return False

    finally:
        session.close()


def delete_document(document_id):
    session = SessionLocal()

    try:
        document = session.query(Document).filter(
            Document.id == document_id
        ).first()

        if document is None:
            print("Document not found!")
            return False

        session.delete(document)
        session.commit()

        print("Document deleted successfully!")
        return True

    except SQLAlchemyError as error:
        session.rollback()
        print("Error deleting document:", error)
        return False

    finally:
        session.close()


# =====================================
# 3. CHAT HISTORY OPERATIONS
# =====================================

def save_chat_history(
    user_id,
    search_query,
    generated_answer,
    results_count=0
):
    session = SessionLocal()

    try:
        history = SearchHistory(
            user_id=user_id,
            search_query=search_query,
            generated_answer=generated_answer,
            results_count=results_count
        )

        session.add(history)
        session.commit()
        session.refresh(history)

        print("Chat history saved successfully!")
        return history

    except SQLAlchemyError as error:
        session.rollback()
        print("Error saving chat history:", error)
        return None

    finally:
        session.close()


def get_chat_history(user_id):
    session = SessionLocal()

    try:
        return session.query(SearchHistory).filter(
            SearchHistory.user_id == user_id
        ).order_by(
            SearchHistory.created_at.desc()
        ).all()

    finally:
        session.close()


def get_chat_by_id(chat_id, user_id):
    session = SessionLocal()

    try:
        return session.query(SearchHistory).filter(
            SearchHistory.id == chat_id,
            SearchHistory.user_id == user_id
        ).first()

    finally:
        session.close()


def delete_chat_history(chat_id, user_id):
    session = SessionLocal()

    try:
        history = session.query(SearchHistory).filter(
            SearchHistory.id == chat_id,
            SearchHistory.user_id == user_id
        ).first()

        if history is None:
            print("Chat history not found!")
            return False

        session.delete(history)
        session.commit()

        print("Chat history deleted successfully!")
        return True

    except SQLAlchemyError as error:
        session.rollback()
        print("Error deleting chat history:", error)
        return False

    finally:
        session.close()


# =====================================
# 4. GENERATED NOTES OPERATIONS
# =====================================

def save_generated_notes(
    user_id,
    document_id,
    note_title,
    note_content
):
    session = SessionLocal()

    try:
        note = GeneratedNote(
            user_id=user_id,
            document_id=document_id,
            note_title=note_title,
            note_content=note_content
        )

        session.add(note)
        session.commit()
        session.refresh(note)

        print("Generated notes saved successfully!")
        return note

    except SQLAlchemyError as error:
        session.rollback()
        print("Error saving generated notes:", error)
        return None

    finally:
        session.close()


def get_generated_notes(user_id, document_id=None):
    session = SessionLocal()

    try:
        query = session.query(GeneratedNote).filter(
            GeneratedNote.user_id == user_id
        )

        if document_id is not None:
            query = query.filter(
                GeneratedNote.document_id == document_id
            )

        return query.order_by(
            GeneratedNote.created_at.desc()
        ).all()

    finally:
        session.close()


def delete_generated_notes(note_id, user_id):
    session = SessionLocal()

    try:
        note = session.query(GeneratedNote).filter(
            GeneratedNote.id == note_id,
            GeneratedNote.user_id == user_id
        ).first()

        if note is None:
            print("Generated note not found!")
            return False

        session.delete(note)
        session.commit()

        print("Generated notes deleted successfully!")
        return True

    except SQLAlchemyError as error:
        session.rollback()
        print("Error deleting generated notes:", error)
        return False

    finally:
        session.close()


# =====================================
# 5. QUIZ RESULT OPERATIONS
# =====================================

def save_quiz_result(
    user_id,
    document_id,
    total_questions,
    correct_answers
):
    session = SessionLocal()

    try:

        if total_questions <= 0:
            raise ValueError(
                "Total questions must be greater than zero."
            )

        if not 0 <= correct_answers <= total_questions:
            raise ValueError(
                "Correct answers must be between zero and total questions."
            )

        score = (
            correct_answers / total_questions
        ) * 100

        result = QuizResult(
            user_id=user_id,
            document_id=document_id,
            total_questions=total_questions,
            correct_answers=correct_answers,
            score=score
        )

        session.add(result)
        session.commit()
        session.refresh(result)

        print("Quiz result saved successfully!")
        print("Total questions:", total_questions)
        print("Correct answers:", correct_answers)
        print("Score:", round(score, 2), "%")

        return result

    except (SQLAlchemyError, ValueError) as error:
        session.rollback()
        print("Error saving quiz result:", error)
        return None

    finally:
        session.close()


def get_quiz_results(user_id, document_id=None):
    session = SessionLocal()

    try:

        query = session.query(QuizResult).filter(
            QuizResult.user_id == user_id
        )

        if document_id is not None:
            query = query.filter(
                QuizResult.document_id == document_id
            )

        return query.order_by(
            QuizResult.completed_at.desc()
        ).all()

    finally:
        session.close()


print("KnowledgeIQ CRUD operations loaded successfully!")
