"""
Seed a meaningful demo so the heatmap looks alive on first run.

Creates: one school, one principal, two teachers, three classes, and four
pre-generated demo lessons (no Groq calls — uses canned content).
"""

from __future__ import annotations

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import School, SchoolClass
from curriculum.models import Objective, Strand
from lessons.models import Lesson

User = get_user_model()

CANNED_CONTENT_TEMPLATE = {
    "learning_intentions": ["Demo lesson content for development."],
    "success_criteria": ["I can recognise this is a seeded demo lesson."],
    "lesson_outline": [
        {"name": "Hook", "minutes": 3, "teacher_actions": ["Engage students with the topic."], "student_tasks": ["Brainstorm what they know."]},
        {"name": "Main", "minutes": 35, "teacher_actions": ["Walk through key ideas."], "student_tasks": ["Complete the activity."]},
        {"name": "Wrap", "minutes": 5, "teacher_actions": ["Review key takeaways."], "student_tasks": ["Share one thing learned."]},
    ],
    "worksheet_questions": [
        {"question": "What did we learn today?", "answer": "Concepts from the lesson topic."},
    ],
    "exit_ticket": [{"prompt": "One thing I'll remember", "expected": "Anything topic-relevant"}],
    "differentiation": {"extension": ["Apply to a real scenario."], "support": ["Work in pairs."]},
    "te_reo_glossary": [{"term": "pūtea", "translation": "money / funds", "usage_note": "Common in financial contexts."}],
    "suggested_resources": [
        {"provider": "Sorted in Schools", "title": "Related unit", "why": "Reinforces the topic."}
    ],
    "objectives_covered": [],
}


class Command(BaseCommand):
    help = "Seed a demo school with classes, users, and a few lessons."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset", action="store_true", help="Delete existing demo data first."
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if not Strand.objects.exists():
            self.stdout.write(
                self.style.ERROR("Run `manage.py load_curriculum` first.")
            )
            return

        if options["reset"]:
            School.objects.filter(name="Wellington East Demo School").delete()
            User.objects.filter(email__endswith="@demo.finedstudio.test").delete()

        school, _ = School.objects.get_or_create(
            name="Wellington East Demo School",
            defaults={"region": "Wellington"},
        )

        principal, created = User.objects.get_or_create(
            email="principal@demo.finedstudio.test",
            defaults={
                "username": "demo_principal",
                "display_name": "Demo Principal",
                "school": school,
                "is_principal": True,
            },
        )
        if created:
            principal.set_password("demopassword")
            principal.save()

        teachers = []
        for i, email in enumerate(
            ["teacher.one@demo.finedstudio.test", "teacher.two@demo.finedstudio.test"], start=1
        ):
            t, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "username": f"demo_teacher{i}",
                    "display_name": f"Demo Teacher {i}",
                    "school": school,
                },
            )
            if created:
                t.set_password("demopassword")
                t.save()
            teachers.append(t)

        classes = []
        # Includes a composite Y5/6 room to demonstrate multi-year support.
        for name, years in [("Room 4", [4]), ("Room 5/6", [5, 6]), ("Room 10", [10])]:
            c, _ = SchoolClass.objects.get_or_create(
                school=school, name=name, defaults={"year_levels": years}
            )
            classes.append(c)

        # Seed lessons. Pair each lesson with real objectives from the loaded curriculum.
        demo_lessons = [
            {
                "teacher": teachers[0],
                "school_class": classes[0],
                "year_level": 4,
                "strand_code": "FE.MB",
                "topic": "Needs vs wants at the supermarket",
                "minutes": 45,
                "obj_codes": ["FE.MB.4.1", "FE.MB.4.4"],
            },
            {
                "teacher": teachers[0],
                "school_class": classes[0],
                "year_level": 4,
                "strand_code": "FE.MB",
                "topic": "How EFTPOS works",
                "minutes": 25,
                "obj_codes": ["FE.MB.4.2"],
            },
            {
                "teacher": teachers[1],
                "school_class": classes[1],
                "year_level": 6,
                "strand_code": "FE.MGT",
                "topic": "Spotting online scams",
                "minutes": 45,
                "obj_codes": ["FE.MGT.6.1"],
            },
            {
                "teacher": teachers[1],
                "school_class": classes[2],
                "year_level": 10,
                "strand_code": "FE.FDM",
                "topic": "Reading a payslip",
                "minutes": 60,
                "obj_codes": ["FE.FDM.10.4"],
            },
        ]

        created_count = 0
        for spec in demo_lessons:
            strand = Strand.objects.get(code=spec["strand_code"])
            lesson, was_new = Lesson.objects.get_or_create(
                teacher=spec["teacher"],
                school_class=spec["school_class"],
                topic=spec["topic"],
                defaults={
                    "year_level": spec["year_level"],
                    "strand": strand,
                    "minutes": spec["minutes"],
                    "include_te_reo": True,
                    "generated_content": {
                        **CANNED_CONTENT_TEMPLATE,
                        "objectives_covered": spec["obj_codes"],
                    },
                },
            )
            if was_new:
                lesson.objectives_covered.set(
                    Objective.objects.filter(code__in=spec["obj_codes"])
                )
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo seeded. School: {school.name}\n"
                f"  Principal: {principal.email} / demopassword\n"
                f"  Teachers:  {', '.join(t.email for t in teachers)} / demopassword\n"
                f"  Classes:   {len(classes)}\n"
                f"  New demo lessons created: {created_count}"
            )
        )
