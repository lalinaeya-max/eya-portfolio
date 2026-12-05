import json
import os

from django.contrib import messages
from django.core.management import call_command
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_POST

from .forms import ContactMessageForm
from .models import Project, ToolkitItem

OWNER_INFO = {
    "name": "Lalina M. Eya",
    "short_name": "Lalina Eya",
    "first_name": "Lalina",
    "address": "Punta Baja, Rizal, Palawan",
    "program": "Bachelor of Science in Computer Science",
    "school": "Palawan State University",
    "focus": "Website and UI design",
    "phone": "09672075799",
    "email": "lalinaeya@gmail.com",
    "intro_paragraphs": [
        (
            "Hi, I'm Lalina M. Eya. I am a Bachelor of Science in Computer Science "
            "student at Palawan State University. I am passionate about technology, "
            "creativity, and learning new things, especially in the field of computer "
            "science and web development."
        ),
        (
            "I enjoy exploring new ideas, improving my skills, and discovering ways "
            "to use technology to create useful and meaningful digital experiences. "
            "My goal is to continue developing my knowledge and skills while building "
            "a future in the world of technology."
        ),
    ],
}

HOBBIES = [
    {
        "id": "bible-study",
        "number": "01",
        "title": "Bible Study",
        "tagline": "Faith, reflection & fellowship",
        "description": (
            "I enjoy Bible study as it strengthens my faith, guides my values, and "
            "brings me peace. I enjoy reading scripture, joining fellowship "
            "discussions, and learning more about spiritual growth and applying "
            "those lessons in daily life."
        ),
    },
    {
        "id": "cooking",
        "number": "02",
        "title": "Cooking",
        "tagline": "Creativity in everyday recipes",
        "description": (
            "Cooking is another hobby I enjoy. I like preparing food, exploring "
            "different recipes, and trying new ways to make delicious meals."
        ),
    },
]

DEFAULT_TOOLKIT = [
    {
        "name": "Figma",
        "slug": "figma",
        "category": ToolkitItem.CATEGORY_DESIGN,
        "subtitle": "UI Systems & Wireframing",
        "proficiency_note": (
            "Component libraries, responsive layout grids, interactive prototypes, "
            "and high-fidelity interface design."
        ),
        "display_order": 1,
    },
    {
        "name": "Photoshop",
        "slug": "photoshop",
        "category": ToolkitItem.CATEGORY_DESIGN,
        "subtitle": "Visual Editing & Compositing",
        "proficiency_note": (
            "Photo retouching, color grading, digital posters, and clean visual "
            "assets tailored for the web."
        ),
        "display_order": 2,
    },
    {
        "name": "Video Editing",
        "slug": "video-editing",
        "category": ToolkitItem.CATEGORY_DESIGN,
        "subtitle": "Motion & Visual Storytelling",
        "proficiency_note": (
            "Rhythmic pacing, transitions, color balance, and short-form digital "
            "stories that keep viewers engaged."
        ),
        "display_order": 3,
    },
    {
        "name": "Django",
        "slug": "django",
        "category": ToolkitItem.CATEGORY_DEV,
        "subtitle": "Python Web Framework",
        "proficiency_note": (
            "Structured MVT architecture, SQLite data modeling, secure forms, "
            "and dependable backend routing."
        ),
        "display_order": 4,
    },
    {
        "name": "JavaScript",
        "slug": "javascript",
        "category": ToolkitItem.CATEGORY_DEV,
        "subtitle": "Interactive Frontend Logic",
        "proficiency_note": (
            "Vanilla ES6+ DOM interactions, smooth scroll reveals, async fetch "
            "forms, and accessible dialog states."
        ),
        "display_order": 5,
    },
    {
        "name": "HTML",
        "slug": "html",
        "category": ToolkitItem.CATEGORY_DEV,
        "subtitle": "Semantic Web Structure",
        "proficiency_note": (
            "Clean, accessible markup with meaningful landmarks, SEO metadata, "
            "and responsive media patterns."
        ),
        "display_order": 6,
    },
    {
        "name": "CSS",
        "slug": "css",
        "category": ToolkitItem.CATEGORY_DEV,
        "subtitle": "Editorial Styling & Motion",
        "proficiency_note": (
            "Modern CSS Grid, Flexbox, custom properties, fluid typography, "
            "and subtle glassmorphic depth."
        ),
        "display_order": 7,
    },
]

DEFAULT_PROJECTS = [
    {
        "title": "PSU Campus Hub",
        "slug": "psu-campus-hub",
        "category": "UI / UX Concept",
        "summary": (
            "A calmer, student-first academic portal concept designed to unify "
            "schedules, announcements, and study resources."
        ),
        "description": (
            "Designed in Figma with a mobile-first layout system, PSU Campus Hub "
            "reimagines how Computer Science students navigate daily timetables, "
            "course announcements, and organization updates without visual clutter."
        ),
        "tech_stack": "Figma, UI Design, Responsive Grid",
        "year": "2026",
        "accent_tone": "sage",
        "display_order": 1,
    },
    {
        "title": "Rizal Coastal Showcase",
        "slug": "rizal-coastal-showcase",
        "category": "Web Design & Frontend",
        "summary": (
            "An editorial web guide celebrating the landscapes, community, and "
            "culture of Punta Baja, Rizal, Palawan."
        ),
        "description": (
            "Built with semantic HTML, custom CSS typography, and lightweight "
            "vanilla JavaScript, this concept pairs generous whitespace with "
            "warm coastal tones to spotlight local destinations and stories."
        ),
        "tech_stack": "HTML, CSS, JavaScript",
        "year": "2026",
        "accent_tone": "clay",
        "display_order": 2,
    },
    {
        "title": "Fellowship & Recipe Journal",
        "slug": "fellowship-recipe-journal",
        "category": "Full-Stack Django App",
        "summary": (
            "A clean personal web app for organizing weekly Bible study notes "
            "alongside favorite home-cooked recipes."
        ),
        "description": (
            "Powered by Django 5.0.4 and SQLite, this personal knowledge space "
            "uses relational models, clean search filtering, and thoughtful reading "
            "typography to bring reflection and everyday creativity together."
        ),
        "tech_stack": "Django, SQLite, HTML, CSS",
        "year": "2026",
        "accent_tone": "forest",
        "display_order": 3,
    },
    {
        "title": "Creative Media Reels",
        "slug": "creative-media-reels",
        "category": "Visual & Video Design",
        "summary": (
            "Curated graphic identity templates and short-form highlight edits "
            "combining Photoshop compositing and video storytelling."
        ),
        "description": (
            "A cohesive media toolkit created with Adobe Photoshop and video "
            "editing workflows—balancing crisp typography, warm color grading, "
            "and intentional pacing for digital storytelling."
        ),
        "tech_stack": "Photoshop, Video Editing, Visual Design",
        "year": "2025",
        "accent_tone": "plum",
        "display_order": 4,
    },
]


def ensure_database_ready() -> None:
    """Ensure SQLite tables exist (including cold starts on Vercel /tmp) and seed defaults."""
    existing_tables = connection.introspection.table_names()
    if "portfolio_toolkititem" not in existing_tables or "portfolio_contactmessage" not in existing_tables:
        call_command("migrate", interactive=False, verbosity=0)

    if ToolkitItem.objects.count() == 0:
        for item in DEFAULT_TOOLKIT:
            ToolkitItem.objects.update_or_create(slug=item["slug"], defaults=item)

    if Project.objects.count() == 0:
        for proj in DEFAULT_PROJECTS:
            Project.objects.update_or_create(slug=proj["slug"], defaults=proj)


@require_GET
def home(request):
    """Render Lalina M. Eya's main portfolio page."""
    ensure_database_ready()
    toolkit_items = list(ToolkitItem.objects.all())
    projects = list(Project.objects.all())
    contact_form = ContactMessageForm()

    context = {
        "owner": OWNER_INFO,
        "hobbies": HOBBIES,
        "toolkit_items": toolkit_items,
        "design_tools": [t for t in toolkit_items if t.category == ToolkitItem.CATEGORY_DESIGN],
        "dev_tools": [t for t in toolkit_items if t.category == ToolkitItem.CATEGORY_DEV],
        "projects": projects,
        "contact_form": contact_form,
    }
    return render(request, "portfolio/index.html", context)


@require_POST
def contact_submit(request):
    """Validate and persist a contact inquiry to SQLite."""
    ensure_database_ready()

    is_ajax = (
        request.headers.get("X-Requested-With") == "XMLHttpRequest"
        or "application/json" in request.headers.get("Accept", "")
        or request.content_type == "application/json"
    )

    if request.content_type == "application/json":
        try:
            payload = json.loads(request.body.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return JsonResponse(
                {"ok": False, "message": "Invalid request payload."},
                status=400,
            )
    else:
        payload = request.POST

    form = ContactMessageForm(payload)
    if form.is_valid():
        saved = form.save()
        success_msg = (
            f"Thank you, {saved.name}! Your message has been received and saved."
        )
        if is_ajax:
            return JsonResponse(
                {"ok": True, "message": success_msg, "id": saved.id},
                status=201,
            )
        messages.success(request, success_msg)
        return redirect("/#contact")

    errors = {
        field: [str(err) for err in err_list]
        for field, err_list in form.errors.items()
    }
    if is_ajax:
        first_error = next(iter(errors.values()), ["Please check the form fields."])[0]
        return JsonResponse(
            {"ok": False, "message": first_error, "errors": errors},
            status=400,
        )

    messages.error(request, "Please check your contact form entries and try again.")
    return redirect("/#contact")


@require_GET
def health_check(request):
    """Lightweight health endpoint verifying Django + SQLite connectivity."""
    ensure_database_ready()
    return JsonResponse(
        {
            "status": "ok",
            "app": "lalina-portfolio",
            "toolkit_count": ToolkitItem.objects.count(),
            "project_count": Project.objects.count(),
            "vercel": bool(os.environ.get("VERCEL")),
        }
    )
