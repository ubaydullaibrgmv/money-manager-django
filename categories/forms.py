from django import forms
from .models import Category

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name_en', 'name_uz', 'name_ru', 'type']
        widgets = {
            'name_en': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Category Name (EN)'}),
            'name_uz': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Category Name (UZ)'}),
            'name_ru': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Category Name (RU)'}),
            'type': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_name_en(self):
        name_en = self.cleaned_data.get('name_en')
        if Category.objects.filter(user=self.user, name_en=name_en).exists():
            raise forms.ValidationError("This category already exists for you.")
        return name_en

    def clean(self):
        cleaned_data = super().clean()
        type = cleaned_data.get('type')
        if type not in ['income', 'expense']:
            raise forms.ValidationError("Category type must be 'income' or 'expense'.")
        return cleaned_data
