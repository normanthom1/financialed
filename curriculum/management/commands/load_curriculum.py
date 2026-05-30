"""Load (or refresh) the preview curriculum from the bundled fixture."""

from __future__ import annotations

import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from curriculum.models import Objective, Strand


class Command(BaseCommand):
    help = "Load the preview NZ Y1-10 financial education curriculum from fixture."

    def handle(self, *args, **options):
        fixture_path = (
            Path(__file__).resolve().parent.parent.parent
            / "fixtures"
            / "curriculum_v1_preview.json"
        )
        data = json.loads(fixture_path.read_text(encoding="utf-8"))

        with transaction.atomic():
            for s_idx, strand_data in enumerate(data["strands"]):
                strand, _ = Strand.objects.update_or_create(
                    code=strand_data["code"],
                    defaults={
                        "name": strand_data["name"],
                        "description": strand_data["description"],
                        "sort_order": strand_data.get("sort_order", s_idx),
                    },
                )
                for o_idx, obj_data in enumerate(strand_data["objectives"]):
                    Objective.objects.update_or_create(
                        code=obj_data["code"],
                        defaults={
                            "strand": strand,
                            "year_level": obj_data["year_level"],
                            "description": obj_data["description"],
                            "sort_order": obj_data.get("sort_order", o_idx),
                        },
                    )

        n_strands = Strand.objects.count()
        n_objectives = Objective.objects.count()
        self.stdout.write(
            self.style.SUCCESS(
                f"Loaded {n_strands} strands and {n_objectives} objectives ({data['version']})."
            )
        )
