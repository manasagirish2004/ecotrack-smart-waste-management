from django import forms

from .models import Complaint, PickupRequest


class PickupRequestForm(forms.ModelForm):
    class Meta:
        model = PickupRequest
        fields = ('category', 'description', 'address', 'area', 'preferred_date', 'photo')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Describe the waste to be collected'}),
            'preferred_date': forms.DateInput(attrs={'type': 'date'}),
        }


class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ('complaint_type', 'related_bin', 'description', 'location', 'photo')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }
