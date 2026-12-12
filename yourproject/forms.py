from django import forms
from captcha.fields import CaptchaField
from yourproject.models import Question


class QuestionForm(forms.ModelForm):
    captcha = CaptchaField()

    QUESTION_1_CHOICES = (
        ('', 'Sélectionnez une option'),
        ('Application web', 'Application web'),
        ('Application Mobile', 'Application Mobile'),
        ('Site e-commerce', 'Site e-commerce'),
        ('Market_place', 'Place de marché'),
        ('Site Vitrine', 'Site Vitrine'),
        ('Automatisation', 'Automatisation et maintenance'),
        ('Autre', 'Autre'),
    )
    QUESTION_2_CHOICES = (
        ('', 'Sélectionnez une option'),
        ('- 2 000 €', 'Moins de 2 000 €'),
        ('2 000 - 5 000 €', '2 000 - 5 000 €'),
        ('5 000 - 10 000 €', '5 000 - 10 000 €'),
        ('10 000 - 15 000 €', '10 000 - 15 000 €'),
        ('15 000 - 20 000 €', '15 000 - 20 000 €'),
        ('+ de 20 000€', '+ de 20 000€')
    )
    QUESTION_3_CHOICES = (
        ('', 'Sélectionnez une option'),
        ('Dès que possible', 'Dès que possible'),
        ('- de un mois', 'Dans moins d’un mois'),
        ('+ de 1 mois', 'Dans plus d’un mois'),
    )

    questions_1 = forms.ChoiceField(choices=QUESTION_1_CHOICES, widget=forms.Select(attrs={'class': 'form-control'}))
    questions_2 = forms.ChoiceField(choices=QUESTION_2_CHOICES, widget=forms.Select(attrs={'class': 'form-control'}))
    questions_3 = forms.ChoiceField(choices=QUESTION_3_CHOICES, widget=forms.Select(attrs={'class': 'form-control'}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for key, label in {
            'questions_1': 'Quel est votre besoin ?', 'questions_2': 'Quel budget envisagez-vous ?',
            'questions_3': 'Quand souhaitez-vous démarrer ?', 'author': 'Nom',
            'telephone': 'Téléphone', 'email': 'Adresse e-mail',
        }.items():
            self.fields[key].label = label

    class Meta:
        model = Question
        fields = ('questions_1', 'questions_2', 'questions_3', 'description', 'author', 'entreprise', 'email',
                  'telephone')

        widgets = {
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Description du projet'}),
            'author': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du contact'}),
            'entreprise': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de l\'entreprise'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Telephone'}),
        }






