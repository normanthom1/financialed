from __future__ import annotations

from django import forms

from accounts.models import SchoolClass
from curriculum.models import Strand

from .models import Lesson

YEAR_CHOICES = [(y, f"Year {y}") for y in range(1, 11)]
MINUTES_CHOICES = [(15, "15 min"), (25, "25 min"), (45, "45 min"), (60, "60 min")]


class LessonCreateForm(forms.ModelForm):
    year_level = forms.TypedChoiceField(choices=YEAR_CHOICES, coerce=int)
    minutes = forms.TypedChoiceField(choices=MINUTES_CHOICES, coerce=int, initial=45)
    strand = forms.ModelChoiceField(queryset=Strand.objects.all(), empty_label="Choose a strand")
    school_class = forms.ModelChoiceField(
        queryset=SchoolClass.objects.none(),
        required=False,
        empty_label="No class (just for me)",
        label="Class",
    )

    class Meta:
        model = Lesson
        fields = (
            "year_level",
            "strand",
            "school_class",
            "topic",
            "minutes",
            "class_context",
            "prior_knowledge",
            "include_te_reo",
        )
        widgets = {
            "topic": forms.TextInput(attrs={"placeholder": "e.g. needs vs wants, compound interest"}),
            "class_context": forms.Textarea(attrs={"rows": 2, "placeholder": "Mixed ability, 24 students, urban..."}),
            "prior_knowledge": forms.Textarea(attrs={"rows": 2, "placeholder": "Last week we touched on saving goals..."}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user and user.school_id:
            self.fields["school_class"].queryset = SchoolClass.objects.filter(school=user.school)
        else:
            self.fields["school_class"].queryset = SchoolClass.objects.none()
            self.fields["school_class"].widget.attrs["disabled"] = "disabled"
            self.fields["school_class"].help_text = "Join a school to tag lessons against classes."
