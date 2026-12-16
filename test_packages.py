
import streamlit
import google.genai
import sentence_transformers
import qdrant_client
import sqlalchemy
import mysql.connector
import torch

print("KnowledgeIQ Package Verification")
print("--------------------------------")

print("Streamlit:", streamlit.__version__)
print("Gemini SDK: Working")
print("Sentence Transformers: Working")
print("Qdrant Client: Working")
print("SQLAlchemy: Working")
print("MySQL Connector: Working")
print("PyTorch:", torch.__version__)

print("--------------------------------")
print("All important packages imported successfully!")
