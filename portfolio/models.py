from django.db import models


class ToolkitItem(models.Model):
    """Represents a design or development tool in Lalina's toolkit."""

    CATEGORY_DESIGN = "design"
    CATEGORY_DEV = "development"
    CATEGORY_CHOICES = [
        (CATEGORY_DESIGN, "Design Tools"),
        (CATEGORY_DEV, "Development Tools"),
    ]

    name = models.CharField(max_length=80)
    slug = models.SlugField(unique=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    subtitle = models.CharField(max_length=120)
    proficiency_note = models.TextField()
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]

    def __str__(self) -> str:
        return f"{self.name} ({self.get_category_display()})"


class Project(models.Model):
    """Represents a featured academic or UI design project."""

    title = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    category = models.CharField(max_length=80)
    summary = models.CharField(max_length=240)
    description = models.TextField()
    tech_stack = models.CharField(max_length=200)
    year = models.CharField(max_length=10, default="2026")
    accent_tone = models.CharField(max_length=30, default="sage")
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["display_order", "-created_at"]

    def tech_list(self) -> list[str]:
        return [item.strip() for item in self.tech_stack.split(",") if item.strip()]

    def __str__(self) -> str:
        return self.title


class ContactMessage(models.Model):
    """Stores contact form inquiries submitted by visitors."""

    name = models.CharField(max_length=120)
    email = models.EmailField(max_length=254)
    subject = models.CharField(max_length=160, blank=True)
    message = models.TextField(max_length=2500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.name} <{self.email}>"
