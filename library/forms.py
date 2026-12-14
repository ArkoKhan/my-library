from django import forms

from .models import Books


INPUT_CLASSES = (
    "w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm "
    "text-slate-900 outline-none transition placeholder:text-slate-400 "
    "focus:border-emerald-700 focus:ring-4 focus:ring-emerald-900/10"
)


class AddBookForm(forms.ModelForm):
    class Meta:
        model = Books
        fields = ["title", "author", "book_type"]
        labels = {
            "title": "Book title",
            "author": "Author",
            "book_type": "Book type",
        }
        widgets = {
            "title": forms.TextInput(attrs={"class": INPUT_CLASSES, "placeholder": "Enter the book title"}),
            "author": forms.TextInput(attrs={"class": INPUT_CLASSES, "placeholder": "Enter the author's name"}),
            "book_type": forms.Select(attrs={"class": INPUT_CLASSES}),
        }


class LendBookForm(forms.Form):
    lender_serial = forms.CharField(
        label="Member serial",
        max_length=10,
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": "e.g. u001",
                "autocomplete": "off",
            }
        ),
    )
    lender_phone = forms.CharField(
        label="Phone number",
        max_length=20,
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASSES,
                "placeholder": "Member's phone",
                "autocomplete": "tel",
            }
        ),
    )
    book_pk = forms.IntegerField(widget=forms.HiddenInput())



class ShelfItemForm(forms.Form):
    book_serial = forms.CharField(
            label="Book serial",
            max_length=100,
            widget=forms.TextInput(
                attrs={
                    "class": INPUT_CLASSES,
                    "placeholder": "e.g. nv0001",
                    "autocomplete": "off",
                }
            ),
        )