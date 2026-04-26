"""
MongoDB Models using MongoEngine
Collections:
  - faq            : Stores FAQs (question + answer + keywords)
  - unanswered_query : Stores queries the bot couldn't answer
"""

import mongoengine as me
from datetime import datetime


class FAQ(me.Document):
    """
    Stores a frequently asked question and its answer.
    'keywords' is a list of words used for matching.
    """
    question  = me.StringField(required=True)
    answer    = me.StringField(required=True)
    keywords  = me.ListField(me.StringField())   # e.g. ["admission", "apply", "enroll"]
    category  = me.StringField(default="general")
    created_at = me.DateTimeField(default=datetime.utcnow)

    meta = {
        "collection": "faq",
        "ordering": ["-created_at"],
    }

    def to_dict(self):
        return {
            "id":        str(self.pk),
            "question":  self.question,
            "answer":    self.answer,
            "keywords":  self.keywords,
            "category":  self.category,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        }


class UnansweredQuery(me.Document):
    """
    Stores queries the chatbot could not answer.
    Admin can review these and create new FAQs.
    """
    query_text  = me.StringField(required=True)
    timestamp   = me.DateTimeField(default=datetime.utcnow)
    is_resolved = me.BooleanField(default=False)

    meta = {
        "collection": "unanswered_query",
        "ordering": ["-timestamp"],
    }

    def to_dict(self):
        return {
            "id":          str(self.pk),
            "query_text":  self.query_text,
            "timestamp":   self.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "is_resolved": self.is_resolved,
        }
