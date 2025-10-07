from django import forms
from .models import Order

class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            'billing_name', 'billing_address', 'billing_city',
            'billing_state', 'billing_zip', 'billing_phone',
            'billing_email'
        ]
