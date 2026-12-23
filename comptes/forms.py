from django import forms
from django.contrib.auth.forms import UserCreationForm

from regles.creation import CHOIX_CLASSES
from regles.races import CHOIX_RACES

from .models import Personnage


class InscriptionForm(UserCreationForm):
    """Création du compte et de son unique personnage en une fois."""

    nom = forms.CharField(label="Nom du personnage", max_length=30)
    race = forms.ChoiceField(choices=CHOIX_RACES)
    classe = forms.ChoiceField(choices=CHOIX_CLASSES)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from carte.models import Partie

        partie = Partie.en_cours()
        if partie:  # seules les races ouvertes de la partie en cours (ch. 4)
            self.fields["race"].choices = [(c, n) for c, n in CHOIX_RACES if c in partie.races]

    def clean_nom(self):
        nom = self.cleaned_data["nom"].strip()
        if Personnage.objects.filter(nom__iexact=nom).exists():
            raise forms.ValidationError("Ce nom est déjà pris.")
        return nom


class DemandeAccordForm(forms.Form):
    motif = forms.CharField(
        label="Pourquoi plusieurs comptes jouent-ils depuis cette connexion ?",
        widget=forms.Textarea(attrs={"rows": 4}),
        help_text="Ex. : deux frères dans la même maison, colocation, internat…",
    )
