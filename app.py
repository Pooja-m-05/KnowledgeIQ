
import streamlit as st

from database.crud import (
    get_user_by_id,
    get_documents_by_user,
    update_document_status,
    get_chat_history,
    delete_chat_history,
    get_generated_notes,
    delete_generated_notes,
    save_quiz_result,
    get_quiz_results
)


# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="KnowledgeIQ",
    page_icon="",
    layout="wide"
)

CURRENT_USER_ID = 2


# --------------------------------
# APPLICATION HEADER
# --------------------------------

st.title("KnowledgeIQ")

st.subheader(
    "AI-Powered Intelligent Knowledge Management System"
)

st.write(
    "Upload documents, search information, "
    "and get intelligent answers using RAG."
)


# --------------------------------
# CHECK CURRENT USER
# --------------------------------

user = get_user_by_id(CURRENT_USER_ID)

if user is None:
    st.error("User not found. Check your database user ID.")
    st.stop()


# --------------------------------
# SIDEBAR
# --------------------------------

st.sidebar.title("KnowledgeIQ")

st.sidebar.write(
    "Your Personal Knowledge Assistant"
)

st.sidebar.success(
    f"Logged in as: {user.username}"
)


# --------------------------------
# GET USER DOCUMENTS
# --------------------------------

documents = get_documents_by_user(
    CURRENT_USER_ID
)

completed_documents = [
    document for document in documents
    if document.processing_status == "completed"
]


# --------------------------------
# NAVIGATION TABS
# --------------------------------

(
    upload_tab,
    documents_tab,
    ask_tab,
    history_tab,
    notes_tab,
    quiz_tab
) = st.tabs(
    [
        "Upload Documents",
        "My Documents",
        "Ask KnowledgeIQ",
        "Chat History",
        "Auto Notes",
        "Quiz Generator"
    ]
)


# ================================================
# TAB 1: DOCUMENT UPLOAD
# ================================================

with upload_tab:

    st.header("Upload Your Documents")

    st.write(
        "Upload PDF, DOCX or TXT files "
        "to add them to your knowledge base."
    )

    uploaded_files = st.file_uploader(
        "Choose your documents",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

    if uploaded_files:

        for uploaded_file in uploaded_files:
            st.write(f"{uploaded_file.name}")

        if st.button(
            "Upload and Process Documents",
            type="primary"
        ):

            from services.document_service import (
                save_document,
                process_and_store_document
            )

            for uploaded_file in uploaded_files:

                st.divider()

                st.write(
                    f"Processing: **{uploaded_file.name}**"
                )

                document = save_document(
                    uploaded_file,
                    CURRENT_USER_ID
                )

                if document is None:

                    st.error(
                        f"Upload failed: {uploaded_file.name}"
                    )

                    continue

                with st.spinner(
                    f"Processing {uploaded_file.name}..."
                ):

                    success = process_and_store_document(
                        document
                    )

                if success:

                    update_document_status(
                        document.id,
                        "completed"
                    )

                    st.success(
                        f"{uploaded_file.name} processed successfully!"
                    )

                else:

                    update_document_status(
                        document.id,
                        "failed"
                    )

                    st.error(
                        f"Processing failed: {uploaded_file.name}"
                    )

            st.rerun()


# ================================================
# TAB 2: MY DOCUMENTS
# ================================================

with documents_tab:

    st.header("My Documents")

    documents = get_documents_by_user(
        CURRENT_USER_ID
    )

    if not documents:

        st.info("No documents uploaded yet.")

    else:

        st.write(
            f"Total documents: **{len(documents)}**"
        )

        for document in documents:

            with st.container(border=True):

                st.subheader(
                    document.document_name
                )

                col1, col2, col3 = st.columns(3)

                col1.write(
                    f"**Type:** {document.file_type.upper()}"
                )

                col2.write(
                    f"**Size:** {document.file_size / 1024:.2f} KB"
                )

                col3.write(
                    f"**Status:** {document.processing_status}"
                )


# ================================================
# TAB 3: ASK KNOWLEDGEIQ - MULTI-DOCUMENT RAG
# ================================================

with ask_tab:

    st.header("Ask KnowledgeIQ")

    st.write(
        "Ask questions across all your uploaded documents "
        "or select a specific document."
    )

    if not completed_documents:

        st.warning(
            "Please upload and process documents first."
        )

    else:

        document_options = {
            "All Documents": None
        }

        for document in completed_documents:

            document_options[
                f"{document.document_name} (ID: {document.id})"
            ] = document.id

        selected_option = st.selectbox(
            "Choose your search scope",
            options=list(document_options.keys())
        )

        selected_document_id = document_options[
            selected_option
        ]

        question = st.text_input(
            "Enter your question",
            placeholder="Ask something about your documents..."
        )

        top_k = st.slider(
            "Number of passages to retrieve",
            min_value=1,
            max_value=10,
            value=5
        )

        score_threshold = st.slider(
            "Minimum similarity score",
            min_value=0.0,
            max_value=1.0,
            value=0.40,
            step=0.05,
            help="Only passages with a score at or above this value are used."
        )

        st.caption(
            f"Only passages scoring at least {score_threshold:.2f} "
            "will be passed to Gemini."
        )

        if st.button(
            "Generate Answer",
            type="primary"
        ):

            if not question.strip():

                st.warning(
                    "Please enter a question."
                )

            else:

                from services.rag_service import answer_question

                with st.spinner(
                    "Searching documents and generating answer..."
                ):

                    try:

                        result = answer_question(
                            question=question,
                            document_id=selected_document_id,
                            top_k=top_k,
                            score_threshold=score_threshold,
                            user_id=CURRENT_USER_ID
                        )

                        st.session_state.rag_result = result
                        st.session_state.rag_question = question

                    except Exception as error:

                        st.error(
                            f"Unable to generate answer: {error}"
                        )

        if (
            "rag_result" in st.session_state
            and st.session_state.get("rag_question") == question
        ):

            result = st.session_state.rag_result

            st.divider()

            st.subheader("AI Answer")

            st.write(result["answer"])

            st.subheader("Source References")

            sources = result.get("sources", [])

            if sources:

                for source in sources:

                    with st.expander(
                        f"Source {source['source_number']}: "
                        f"{source['document_name']}"
                    ):

                        st.write(
                            f"**Document ID:** {source['document_id']}"
                        )

                        st.write(
                            f"**Chunk:** {source['chunk_index']}"
                        )

                        if source.get("page_number") is not None:

                            st.write(
                                f"**Page:** {source['page_number']}"
                            )

                        st.write(
                            f"**Similarity Score:** "
                            f"{source['similarity_score']:.4f}"
                        )

                        st.write("**Retrieved Content:**")

                        st.write(source["text"])

            else:

                st.info(
                    "No relevant source passages were found."
                )


# ================================================
# TAB 4: CHAT HISTORY
# ================================================

with history_tab:

    st.header("Chat History")

    st.write(
        "View your previous questions and AI-generated answers."
    )

    chat_history = get_chat_history(
        CURRENT_USER_ID
    )

    if not chat_history:

        st.info(
            "No chat history available yet. "
            "Ask your first question in KnowledgeIQ!"
        )

    else:

        st.write(
            f"Total conversations: **{len(chat_history)}**"
        )

        for chat in chat_history:

            with st.container(border=True):

                col1, col2 = st.columns([5, 1])

                with col1:

                    st.markdown(
                        f"**Question:** {chat.search_query}"
                    )

                with col2:

                    if st.button(
                        "Delete",
                        key=f"delete_chat_{chat.id}"
                    ):

                        deleted = delete_chat_history(
                            chat.id,
                            CURRENT_USER_ID
                        )

                        if deleted:

                            st.success(
                                "Conversation deleted successfully!"
                            )

                            st.rerun()

                        else:

                            st.error(
                                "Unable to delete conversation."
                            )

                if chat.created_at:

                    st.caption(
                        f"Date: {chat.created_at.strftime('%d-%m-%Y %I:%M %p')}"
                    )

                st.write(
                    f"**Retrieved sources:** {chat.results_count}"
                )

                with st.expander(
                    "View AI Answer",
                    expanded=False
                ):

                    st.write(
                        chat.generated_answer
                        or "No answer available."
                    )


# ================================================
# TAB 5: AUTO NOTES GENERATION
# ================================================

with notes_tab:

    st.header("Auto Notes Generation")

    st.write(
        "Generate structured study notes from your uploaded documents "
        "using Gemini AI. Your notes will be saved in MySQL."
    )

    if not completed_documents:

        st.warning(
            "Please upload and process a document first."
        )

    else:

        note_document_options = {
            f"{document.document_name} (ID: {document.id})": document.id
            for document in completed_documents
        }

        selected_note_document = st.selectbox(
            "Select a document to generate notes",
            options=list(note_document_options.keys()),
            key="notes_document_selection"
        )

        selected_note_document_id = note_document_options[
            selected_note_document
        ]

        if st.button(
            "Generate Study Notes",
            type="primary",
            key="generate_notes_button"
        ):

            from services.notes_service import (
                generate_document_notes
            )

            with st.spinner(
                "Reading document and generating study notes..."
            ):

                try:

                    result = generate_document_notes(
                        document_id=selected_note_document_id,
                        user_id=CURRENT_USER_ID
                    )

                    if result is None:

                        st.error(
                            "Unable to generate notes. "
                            "Please check whether the document contains text."
                        )

                    elif result["saved"]:

                        st.success(
                            "Study notes generated and saved successfully!"
                        )

                        st.rerun()

                    else:

                        st.warning(
                            "Notes were generated but could not be saved to MySQL."
                        )

                        st.markdown(result["notes"])

                except Exception as error:

                    st.error(
                        f"Notes generation failed: {error}"
                    )

        st.divider()

        st.subheader("Your Saved Notes")

        saved_notes = get_generated_notes(
            user_id=CURRENT_USER_ID,
            document_id=selected_note_document_id
        )

        if not saved_notes:

            st.info(
                "No saved notes for this document yet. "
                "Click Generate Study Notes to create your first notes."
            )

        else:

            st.write(
                f"Total saved notes: **{len(saved_notes)}**"
            )

            for note in saved_notes:

                with st.container(border=True):

                    col1, col2 = st.columns([5, 1])

                    with col1:

                        st.markdown(
                            f"**{note.note_title}**"
                        )

                        if note.created_at:

                            st.caption(
                                "Created: "
                                f"{note.created_at.strftime('%d-%m-%Y %I:%M %p')}"
                            )

                    with col2:

                        if st.button(
                            "Delete",
                            key=f"delete_note_{note.id}"
                        ):

                            deleted = delete_generated_notes(
                                note.id,
                                CURRENT_USER_ID
                            )

                            if deleted:

                                st.success(
                                    "Note deleted successfully!"
                                )

                                st.rerun()

                            else:

                                st.error(
                                    "Unable to delete note."
                                )

                    with st.expander(
                        "View Study Notes",
                        expanded=False
                    ):

                        st.markdown(
                            note.note_content
                        )


# ================================================
# TAB 6: QUIZ GENERATOR
# ================================================

with quiz_tab:

    st.header("AI Quiz Generator")

    st.write(
        "Generate multiple-choice questions from your uploaded documents "
        "and test your understanding using Gemini AI."
    )

    if not completed_documents:

        st.warning(
            "Please upload and process a document first."
        )

    else:

        # --------------------------------
        # SELECT DOCUMENT
        # --------------------------------

        quiz_document_options = {
            f"{document.document_name} (ID: {document.id})": document.id
            for document in completed_documents
        }

        selected_quiz_document = st.selectbox(
            "Select a document",
            options=list(quiz_document_options.keys()),
            key="quiz_document_selection"
        )

        selected_quiz_document_id = quiz_document_options[
            selected_quiz_document
        ]

        # --------------------------------
        # QUIZ SETTINGS
        # --------------------------------

        col1, col2 = st.columns(2)

        with col1:

            quiz_difficulty = st.selectbox(
                "Select difficulty",
                options=["Easy", "Medium", "Hard"],
                index=1,
                key="quiz_difficulty"
            )

        with col2:

            quiz_question_count = st.selectbox(
                "Number of questions",
                options=[5, 10, 15],
                index=0,
                key="quiz_question_count"
            )

        # --------------------------------
        # GENERATE QUIZ
        # --------------------------------

        if st.button(
            "Generate Quiz",
            type="primary",
            key="generate_quiz_button"
        ):

            # Clear previous quiz answers.
            for key in list(st.session_state.keys()):

                if key.startswith("quiz_answer_"):
                    del st.session_state[key]

            st.session_state.pop("quiz_data", None)
            st.session_state.pop("quiz_submitted", None)
            st.session_state.pop("quiz_score", None)
            st.session_state.pop("quiz_saved", None)
            st.session_state.pop("quiz_user_answers", None)

            from services.quiz_service import (
                generate_document_quiz
            )

            with st.spinner(
                "Reading document and generating your quiz..."
            ):

                try:

                    quiz = generate_document_quiz(
                        document_id=selected_quiz_document_id,
                        user_id=CURRENT_USER_ID,
                        num_questions=quiz_question_count,
                        difficulty=quiz_difficulty
                    )

                    st.session_state.quiz_data = quiz
                    st.session_state.quiz_submitted = False
                    st.session_state.quiz_saved = False

                    st.success(
                        "Your quiz has been generated successfully!"
                    )

                except Exception as error:

                    st.error(
                        f"Quiz generation failed: {error}"
                    )

        # --------------------------------
        # DISPLAY GENERATED QUIZ
        # --------------------------------

        if st.session_state.get("quiz_data"):

            quiz = st.session_state.quiz_data

            st.divider()

            st.subheader("Your Quiz")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Document",
                quiz["document_name"]
            )

            col2.metric(
                "Difficulty",
                quiz["difficulty"]
            )

            col3.metric(
                "Questions",
                quiz["total_questions"]
            )

            st.info(
                "Select one answer for each question. "
                "Correct answers will be shown after submission."
            )

            # --------------------------------
            # QUIZ QUESTIONS
            # --------------------------------

            for question in quiz["questions"]:

                question_number = question["question_number"]

                st.markdown(
                    f"### Question {question_number}"
                )

                st.write(
                    question["question"]
                )

                answer_key = (
                    f"quiz_answer_{quiz['document_id']}_"
                    f"{question_number}"
                )

                st.radio(
                    "Choose your answer:",
                    options=["A", "B", "C", "D"],
                    format_func=lambda option, q=question: (
                        f"{option}. {q['options'][option]}"
                    ),
                    key=answer_key,
                    index=None,
                    disabled=st.session_state.get(
                        "quiz_submitted", False
                    ),
                    label_visibility="collapsed"
                )

                st.divider()

            # --------------------------------
            # SUBMIT QUIZ
            # --------------------------------

            if not st.session_state.get("quiz_submitted", False):

                if st.button(
                    "Submit Quiz",
                    type="primary",
                    key="submit_quiz_button"
                ):

                    correct_answers = 0
                    user_answers = {}

                    for question in quiz["questions"]:

                        question_number = question["question_number"]

                        answer_key = (
                            f"quiz_answer_{quiz['document_id']}_"
                            f"{question_number}"
                        )

                        selected_answer = st.session_state.get(
                            answer_key
                        )

                        user_answers[question_number] = selected_answer

                        if (
                            selected_answer
                            == question["correct_answer"]
                        ):

                            correct_answers += 1

                    total_questions = quiz["total_questions"]

                    score = (
                        correct_answers / total_questions
                    ) * 100

                    st.session_state.quiz_score = {
                        "correct_answers": correct_answers,
                        "total_questions": total_questions,
                        "score": score
                    }

                    st.session_state.quiz_user_answers = user_answers

                    # Save quiz result to MySQL.
                    try:

                        saved_result = save_quiz_result(
                            user_id=CURRENT_USER_ID,
                            document_id=quiz["document_id"],
                            total_questions=total_questions,
                            correct_answers=correct_answers
                        )

                        st.session_state.quiz_saved = (
                            saved_result is not None
                        )

                    except Exception as error:

                        st.session_state.quiz_saved = False

                        st.error(
                            f"Unable to save quiz result: {error}"
                        )

                    st.session_state.quiz_submitted = True

                    st.rerun()

            # --------------------------------
            # DISPLAY QUIZ RESULTS
            # --------------------------------

            if st.session_state.get("quiz_submitted", False):

                st.divider()

                st.header("Quiz Results")

                result = st.session_state.quiz_score

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Correct Answers",
                    f"{result['correct_answers']} / {result['total_questions']}"
                )

                col2.metric(
                    "Wrong / Unanswered",
                    result["total_questions"] - result["correct_answers"]
                )

                col3.metric(
                    "Final Score",
                    f"{result['score']:.2f}%"
                )

                st.progress(
                    result["score"] / 100
                )

                if result["score"] >= 80:

                    st.success(
                        "Excellent work! You have a strong understanding "
                        "of this document."
                    )

                elif result["score"] >= 50:

                    st.info(
                        "Good effort! Review the explanations to improve."
                    )

                else:

                    st.warning(
                        "Keep practising! Review the document and try again."
                    )

                if st.session_state.get("quiz_saved"):

                    st.success(
                        "Your quiz result has been saved in MySQL."
                    )

                else:

                    st.warning(
                        "Your score is displayed, but the result "
                        "could not be saved in MySQL."
                    )

                # --------------------------------
                # ANSWER REVIEW
                # --------------------------------

                st.subheader("Answer Review")

                user_answers = st.session_state.quiz_user_answers

                for question in quiz["questions"]:

                    question_number = question["question_number"]

                    selected_answer = user_answers.get(
                        question_number
                    )

                    correct_answer = question["correct_answer"]

                    st.markdown(
                        f"**Question {question_number}: "
                        f"{question['question']}**"
                    )

                    if selected_answer == correct_answer:

                        st.success(
                            f"Your answer: {selected_answer} — Correct!"
                        )

                    elif selected_answer is None:

                        st.warning(
                            f"You did not answer this question. "
                            f"Correct answer: {correct_answer}"
                        )

                    else:

                        st.error(
                            f"Your answer: {selected_answer} — Incorrect. "
                            f"Correct answer: {correct_answer}"
                        )

                    st.write(
                        f"**Correct option:** "
                        f"{correct_answer}. "
                        f"{question['options'][correct_answer]}"
                    )

                    st.write(
                        f"**Explanation:** {question['explanation']}"
                    )

                    st.divider()

                # --------------------------------
                # TRY ANOTHER QUIZ
                # --------------------------------

                if st.button(
                    "Generate Another Quiz",
                    key="another_quiz_button"
                ):

                    for key in list(st.session_state.keys()):

                        if key.startswith("quiz_answer_"):
                            del st.session_state[key]

                    st.session_state.pop("quiz_data", None)
                    st.session_state.pop("quiz_submitted", None)
                    st.session_state.pop("quiz_score", None)
                    st.session_state.pop("quiz_saved", None)
                    st.session_state.pop("quiz_user_answers", None)

                    st.rerun()

        # --------------------------------
        # QUIZ HISTORY
        # --------------------------------

        st.divider()

        st.subheader("Previous Quiz Results")

        try:

            quiz_history = get_quiz_results(
                user_id=CURRENT_USER_ID
            )

            if not quiz_history:

                st.info(
                    "No previous quiz attempts available yet."
                )

            else:

                st.write(
                    f"Total quiz attempts: **{len(quiz_history)}**"
                )

                document_names = {
                    document.id: document.document_name
                    for document in documents
                }

                for attempt in quiz_history:

                    with st.container(border=True):

                        st.markdown(
                            f"**Document:** "
                            f"{document_names.get(attempt.document_id, 'Document unavailable')}"
                        )

                        col1, col2, col3 = st.columns(3)

                        col1.metric(
                            "Correct Answers",
                            f"{attempt.correct_answers} / {attempt.total_questions}"
                        )

                        col2.metric(
                            "Score",
                            f"{attempt.score:.2f}%"
                        )

                        col3.write(
                            "**Completed:**"
                        )

                        if attempt.completed_at:

                            col3.write(
                                attempt.completed_at.strftime(
                                    "%d-%m-%Y %I:%M %p"
                                )
                            )

        except Exception as error:

            st.error(
                f"Unable to load quiz history: {error}"
            )


# --------------------------------
# FOOTER
# --------------------------------

st.sidebar.divider()

st.sidebar.caption(
    "KnowledgeIQ | Powered by RAG and Generative AI"
)
