from django import forms

class CheckoutForm(forms.Form):
    customer_name = forms.CharField(label='Name', max_length=100)
    customer_address = forms.CharField(label='Address', widget=forms.Textarea)
    customer_phone = forms.CharField(label='Phone', max_length=20)