"""
views.py — All API endpoints for the College Helpdesk Chatbot

Endpoints
─────────
POST  /api/chat/            → Chatbot response
GET   /api/faqs/            → List all FAQs
POST  /api/faqs/add/        → Add a new FAQ
DELETE /api/faqs/<id>/      → Delete an FAQ
GET   /api/unanswered/      → List unanswered queries
PATCH /api/unanswered/<id>/resolve/ → Mark query as resolved
POST  /api/seed/            → Seed default FAQs (dev helper)
"""

import json
from django.http      import JsonResponse
from django.views     import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .models       import FAQ, UnansweredQuery
from .chatbot_logic import get_response


# ── Helper ────────────────────────────────────────────────────────────────────
def json_body(request):
    try:
        return json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return {}


# ── 1. Chat endpoint ──────────────────────────────────────────────────────────
@method_decorator(csrf_exempt, name="dispatch")
class ChatView(View):
    def post(self, request):
        data       = json_body(request)
        user_input = data.get("message", "").strip()

        if not user_input:
            return JsonResponse({"error": "Message cannot be empty."}, status=400)

        result = get_response(user_input)

        return JsonResponse({
            "user_message": user_input,
            "bot_reply":    result["answer"],
            "matched":      result["matched"],
            "faq_id":       result["faq_id"],
        })


# ── 2. FAQs list ──────────────────────────────────────────────────────────────
@method_decorator(csrf_exempt, name="dispatch")
class FAQListView(View):
    def get(self, request):
        faqs = [f.to_dict() for f in FAQ.objects]
        return JsonResponse({"faqs": faqs, "count": len(faqs)})


# ── 3. Add FAQ ────────────────────────────────────────────────────────────────
@method_decorator(csrf_exempt, name="dispatch")
class AddFAQView(View):
    def post(self, request):
        data = json_body(request)

        question = data.get("question", "").strip()
        answer   = data.get("answer",   "").strip()
        keywords = data.get("keywords", [])
        category = data.get("category", "general").strip()

        if not question or not answer:
            return JsonResponse({"error": "question and answer are required."}, status=400)

        # Auto-generate keywords from question if none supplied
        if not keywords:
            import re
            keywords = [w for w in re.sub(r"[^a-z0-9\s]", "", question.lower()).split()
                        if len(w) > 2]

        faq = FAQ(
            question=question,
            answer=answer,
            keywords=keywords,
            category=category,
        )
        faq.save()

        return JsonResponse({"message": "FAQ added successfully.", "faq": faq.to_dict()}, status=201)


# ── 4. Delete FAQ ─────────────────────────────────────────────────────────────
@method_decorator(csrf_exempt, name="dispatch")
class DeleteFAQView(View):
    def delete(self, request, faq_id):
        try:
            faq = FAQ.objects.get(id=faq_id)
            faq.delete()
            return JsonResponse({"message": "FAQ deleted successfully."})
        except FAQ.DoesNotExist:
            return JsonResponse({"error": "FAQ not found."}, status=404)


# ── 5. Unanswered queries list ────────────────────────────────────────────────
@method_decorator(csrf_exempt, name="dispatch")
class UnansweredListView(View):
    def get(self, request):
        queries = [q.to_dict() for q in UnansweredQuery.objects(is_resolved=False)]
        return JsonResponse({"queries": queries, "count": len(queries)})


# ── 6. Resolve an unanswered query ────────────────────────────────────────────
@method_decorator(csrf_exempt, name="dispatch")
class ResolveQueryView(View):
    def patch(self, request, query_id):
        try:
            q = UnansweredQuery.objects.get(id=query_id)
            q.is_resolved = True
            q.save()
            return JsonResponse({"message": "Query marked as resolved."})
        except UnansweredQuery.DoesNotExist:
            return JsonResponse({"error": "Query not found."}, status=404)


# ── 7. Seed default FAQs ──────────────────────────────────────────────────────
@method_decorator(csrf_exempt, name="dispatch")
class SeedFAQsView(View):
    """
    POST /api/seed/
    Inserts a default set of FAQs so the chatbot works out-of-the-box.
    Call this once after first run.
    """
    DEFAULT_FAQS = [
        {
            "question": "What is the admission process?",
            "answer": (
                "🎓 Admission Process:\n"
                "1. Fill the online application form on our website.\n"
                "2. Submit your 10th & 12th mark sheets.\n"
                "3. Appear for the entrance counselling.\n"
                "4. Pay the registration fee to confirm your seat.\n"
                "For more details, contact the admissions office."
            ),
            "keywords": ["admission", "apply", "application", "enroll", "enrollment", "join", "register"],
            "category": "admissions",
        },
        {
            "question": "What are the fee details?",
            "answer": (
                "💰 Fee Structure:\n"
                "• B.E / B.Tech: ₹75,000 – ₹1,20,000 per year\n"
                "• MBA: ₹60,000 – ₹90,000 per year\n"
                "• MCA: ₹55,000 per year\n"
                "Scholarships available for merit and SC/ST students.\n"
                "Contact accounts@college.edu for exact breakdowns."
            ),
            "keywords": ["fee", "fees", "tuition", "cost", "payment", "scholarship", "price"],
            "category": "finance",
        },
        {
            "question": "What is the exam timetable?",
            "answer": (
                "📅 Exam Timetable:\n"
                "• Internal Assessment: Every 6 weeks\n"
                "• Mid-semester Exams: October & March\n"
                "• End-semester Exams: November & April\n"
                "Download the latest timetable from the student portal: portal.college.edu"
            ),
            "keywords": ["exam", "exams", "timetable", "schedule", "test", "assessment", "semester"],
            "category": "academics",
        },
        {
            "question": "Tell me about placement information",
            "answer": (
                "🏢 Placement Info:\n"
                "• Average Package: ₹4.5 LPA\n"
                "• Highest Package: ₹18 LPA\n"
                "• Top Recruiters: TCS, Infosys, Wipro, HCL, Zoho, Cognizant\n"
                "• Placement Rate: 92% (last batch)\n"
                "Visit the placement cell at Block C or email placements@college.edu"
            ),
            "keywords": ["placement", "job", "recruit", "recruit", "company", "package", "salary", "career"],
            "category": "placement",
        },
        {
            "question": "What are the hostel facilities?",
            "answer": (
                "🏠 Hostel Facilities:\n"
                "• Separate hostels for boys and girls\n"
                "• 24/7 Wi-Fi and security\n"
                "• Mess with 3 meals/day (veg & non-veg)\n"
                "• Monthly fee: ₹8,000 – ₹12,000\n"
                "Apply through hostel@college.edu"
            ),
            "keywords": ["hostel", "accommodation", "stay", "room", "dorm", "dormitory", "mess"],
            "category": "facilities",
        },
        {
            "question": "What library facilities are available?",
            "answer": (
                "📚 Library:\n"
                "• Over 50,000 books and 200+ journals\n"
                "• Digital library with access to IEEE, Springer, Elsevier\n"
                "• Open: Mon–Sat, 8 AM – 8 PM\n"
                "• Students can borrow up to 3 books for 14 days"
            ),
            "keywords": ["library", "books", "journal", "resource", "read", "digital"],
            "category": "facilities",
        },
        {
            "question": "How do I contact the college?",
            "answer": (
                "📞 Contact Us:\n"
                "• Phone: +91-98765-43210\n"
                "• Email: info@college.edu\n"
                "• Address: Sri Eshwar College, Coimbatore – 641202\n"
                "• Office Hours: Mon–Fri, 9 AM – 5 PM"
            ),
            "keywords": ["contact", "phone", "email", "address", "reach", "call", "location"],
            "category": "general",
        },
        {
            "question": "What sports and extracurricular activities are available?",
            "answer": (
                "⚽ Sports & Activities:\n"
                "• Sports: Cricket, Football, Basketball, Volleyball, Chess\n"
                "• Clubs: Coding Club, Robotics, Drama, Music, NSS\n"
                "• Annual cultural fest: ESHWAR FEST (every February)\n"
                "• National-level hackathons and tech competitions"
            ),
            "keywords": ["sport", "sports", "club", "extracurricular", "activity", "fest", "event", "cultural"],
            "category": "activities",
        },
    ]

    def post(self, request):
        if FAQ.objects.count() > 0:
            return JsonResponse({"message": "FAQs already exist. Skipping seed."})

        inserted = 0
        for faq_data in self.DEFAULT_FAQS:
            FAQ(**faq_data).save()
            inserted += 1

        return JsonResponse({"message": f"Seeded {inserted} default FAQs successfully."}, status=201)
