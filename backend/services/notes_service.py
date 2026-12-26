"""
File: backend/services/notes_service.py
"""

from typing import Dict

from core.logger import logger

from prompts.notes_prompts import (
    CHEAT_SHEET_PROMPT,
    CONCEPT_EXPLANATION_PROMPT,
    DETAILED_NOTES_PROMPT,
    EXAM_PREPARATION_PROMPT,
    FAQ_PROMPT,
    FLASHCARD_PROMPT,
    INTERVIEW_QUESTIONS_PROMPT,
    MCQ_PROMPT,
    MINDMAP_PROMPT,
    NOTES_PROMPT,
    REVISION_PROMPT,
    SHORT_NOTES_PROMPT,
    VIVA_PROMPT,
)

from services.llm_service import llm_service
from services.retrieval_service import retrieval_service


class NotesService:
    """
    Study Notes Generation Service.
    """

    def __init__(self):

        self.llm = llm_service
        self.retriever = retrieval_service

    # ------------------------------------------------------------------

    def _generate(
        self,
        filename: str,
        user_id: int,
        prompt_template: str,
        system_prompt: str = "You are an AI Tutor and Research Assistant.",
    ) -> str:
        """
        Generic notes generator.
        """

        logger.info(
            f"Generating notes for document: {filename}"
        )

        context = self.retriever.get_document_context(
            filename, user_id
        )

        if not context.strip():

            raise ValueError(
                f"No content found for '{filename}'."
            )

        prompt = prompt_template.format(
            context=context
        )

        return self.llm.invoke(
            system_prompt=system_prompt,
            user_prompt=prompt,
        )

    # ------------------------------------------------------------------

    def generate_notes(
        self,
        filename: str,
        user_id: int,
    ) -> Dict:

        notes = self._generate(
            filename,
            user_id,
            NOTES_PROMPT,
        )

        return {
            "filename": filename,
            "notes": notes,
        }

    # ------------------------------------------------------------------

    def short_notes(
        self,
        filename: str,
        user_id: int,
    ) -> str:

        return self._generate(
            filename,
            user_id,
            SHORT_NOTES_PROMPT,
        )

    # ------------------------------------------------------------------

    def detailed_notes(
        self,
        filename: str,
        user_id: int,
    ) -> str:

        return self._generate(
            filename,
            user_id,
            DETAILED_NOTES_PROMPT,
        )

    # ------------------------------------------------------------------

    def flashcards(
        self,
        filename: str,
        user_id: int,
    ) -> str:

        return self._generate(
            filename,
            user_id,
            FLASHCARD_PROMPT,
        )

    # ------------------------------------------------------------------

    def interview_questions(
        self,
        filename: str,
        user_id: int,
    ) -> str:

        return self._generate(
            filename,
            user_id,
            INTERVIEW_QUESTIONS_PROMPT,
        )

    # ------------------------------------------------------------------

    def viva_questions(
        self,
        filename: str,
        user_id: int,
    ) -> str:

        return self._generate(
            filename,
            user_id,
            VIVA_PROMPT,
        )

    # ------------------------------------------------------------------

    def mcqs(
        self,
        filename: str,
        user_id: int,
    ) -> str:

        return self._generate(
            filename,
            user_id,
            MCQ_PROMPT,
        )

    # ------------------------------------------------------------------

    def revision_notes(
        self,
        filename: str,
        user_id: int,
    ) -> str:

        return self._generate(
            filename,
            user_id,
            REVISION_PROMPT,
        )

    # ------------------------------------------------------------------

    def cheat_sheet(
        self,
        filename: str,
        user_id: int,
    ) -> str:

        return self._generate(
            filename,
            user_id,
            CHEAT_SHEET_PROMPT,
        )

    # ------------------------------------------------------------------

    def mind_map(
        self,
        filename: str,
        user_id: int,
    ) -> str:

        return self._generate(
            filename,
            user_id,
            MINDMAP_PROMPT,
        )

    # ------------------------------------------------------------------

    def faqs(
        self,
        filename: str,
        user_id: int,
    ) -> str:

        return self._generate(
            filename,
            user_id,
            FAQ_PROMPT,
        )

    # ------------------------------------------------------------------

    def exam_preparation(
        self,
        filename: str,
        user_id: int,
    ) -> str:

        return self._generate(
            filename,
            user_id,
            EXAM_PREPARATION_PROMPT,
        )

    # ------------------------------------------------------------------

    def concept_explanation(
        self,
        filename: str,
        user_id: int,
    ) -> str:

        return self._generate(
            filename,
            user_id,
            CONCEPT_EXPLANATION_PROMPT,
        )

    # ------------------------------------------------------------------

    def generate_by_type(
        self,
        filename: str,
        user_id: int,
        note_type: str,
    ) -> Dict:
        """
        Generate notes based on note type.
        """

        note_type = note_type.lower()

        mapping = {

            "short": self.short_notes,

            "detailed": self.detailed_notes,

            "flashcards": self.flashcards,

            "interview": self.interview_questions,

            "viva": self.viva_questions,

            "mcq": self.mcqs,

            "revision": self.revision_notes,

            "cheatsheet": self.cheat_sheet,

            "mindmap": self.mind_map,

            "faq": self.faqs,

            "exam": self.exam_preparation,

            "concept": self.concept_explanation,

        }

        if note_type not in mapping:

            raise ValueError(
                f"Unsupported note type: {note_type}"
            )

        return {
            "filename": filename,
            "note_type": note_type,
            "content": mapping[note_type](filename, user_id),
        }

    # ------------------------------------------------------------------

    def generate_all(
        self,
        filename: str,
        user_id: int,
    ) -> Dict:
        """
        Generate every note type.
        """

        logger.info(
            f"Generating complete study package for {filename}"
        )

        return {

            "filename": filename,

            "short_notes":
                self.short_notes(filename, user_id),

            "detailed_notes":
                self.detailed_notes(filename, user_id),

            "flashcards":
                self.flashcards(filename, user_id),

            "interview_questions":
                self.interview_questions(filename, user_id),

            "viva_questions":
                self.viva_questions(filename, user_id),

            "mcqs":
                self.mcqs(filename, user_id),

            "revision_notes":
                self.revision_notes(filename, user_id),

            "cheat_sheet":
                self.cheat_sheet(filename, user_id),

            "mind_map":
                self.mind_map(filename, user_id),

            "faqs":
                self.faqs(filename, user_id),

            "exam_preparation":
                self.exam_preparation(filename, user_id),

            "concept_explanation":
                self.concept_explanation(filename, user_id),

        }

    # ------------------------------------------------------------------

    def health_check(self):

        return {

            "service": "Notes Service",

            "model": self.llm.get_model_name(),

            "status": "Running",

        }


notes_service = NotesService()