
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Float,
    Boolean,
    ForeignKey,
    func
)

from sqlalchemy.orm import declarative_base, relationship


# Create the SQLAlchemy Base class
Base = declarative_base()


# =====================================
# 1. USERS TABLE
# =====================================
class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)

    username = Column(String(100), nullable=False)

    email = Column(String(150), unique=True, nullable=False)

    password_hash = Column(String(255), nullable=True)

    created_at = Column(DateTime, server_default=func.now())

    documents = relationship("Document", back_populates="user")


# =====================================
# 2. DOCUMENTS TABLE
# =====================================
class Document(Base):

    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    document_name = Column(String(255), nullable=False)

    file_type = Column(String(50))

    file_path = Column(String(500))

    file_size = Column(Integer)

    processing_status = Column(String(50), default="pending")

    uploaded_at = Column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="documents")

    chunks = relationship(
        "DocumentChunk",
        back_populates="document",
        cascade="all, delete-orphan"
    )


# =====================================
# 3. DOCUMENT CHUNKS TABLE
# =====================================
class DocumentChunk(Base):

    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, autoincrement=True)

    document_id = Column(
        Integer,
        ForeignKey("documents.id"),
        nullable=False
    )

    chunk_index = Column(Integer, nullable=False)

    chunk_text = Column(Text, nullable=False)

    page_number = Column(Integer)

    qdrant_point_id = Column(String(100))

    created_at = Column(DateTime, server_default=func.now())

    document = relationship("Document", back_populates="chunks")


# =====================================
# 4. SEARCH HISTORY TABLE
# =====================================
class SearchHistory(Base):

    __tablename__ = "search_history"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    search_query = Column(Text, nullable=False)

    generated_answer = Column(Text, nullable=True)

    results_count = Column(Integer, default=0)

    created_at = Column(DateTime, server_default=func.now())


# =====================================
# 5. QUIZ RESULTS TABLE
# =====================================
class QuizResult(Base):

    __tablename__ = "quiz_results"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    document_id = Column(
        Integer,
        ForeignKey("documents.id"),
        nullable=True
    )

    total_questions = Column(Integer, default=0)

    correct_answers = Column(Integer, default=0)

    score = Column(Float, default=0.0)

    completed_at = Column(DateTime, server_default=func.now())


# =====================================
# 6. REVISION HISTORY TABLE
# =====================================
class RevisionHistory(Base):

    __tablename__ = "revision_history"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    document_id = Column(
        Integer,
        ForeignKey("documents.id"),
        nullable=True
    )

    topic = Column(String(255), nullable=False)

    revision_status = Column(String(50), default="pending")

    scheduled_at = Column(DateTime)

    completed_at = Column(DateTime)


# =====================================
# 7. GENERATED NOTES TABLE
# =====================================
class GeneratedNote(Base):

    __tablename__ = "generated_notes"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    document_id = Column(
        Integer,
        ForeignKey("documents.id"),
        nullable=False
    )

    note_title = Column(String(255), nullable=False)

    note_content = Column(Text, nullable=False)

    created_at = Column(
        DateTime,
        server_default=func.now()
    )


print("KnowledgeIQ database models loaded successfully!")
