
from django import forms
from django.contrib.auth import get_user_model



class LoginUserForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))    

    class Meta:
        model = get_user_model()
        fields = ['username', 'password']
    


class RegistrationUserForm(forms.ModelForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))  
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))  

    class Meta:
        model = get_user_model()
        fields = ['username', 'email', 'password', 'password2']


    def clean_password2(self):
        cd = self.cleaned_data
        if cd['password'] != cd['password2']:
            raise forms.ValidationError('Пароли не совпадают')
        else:
            return cd['password']
        
    def clean_email(self):
        cd = self.cleaned_data
        email = cd['email']
        if get_user_model().objects.filter(email=email).exists():
            raise forms.ValidationError('Такой email уже зарегистрирован')
        else:
            return email
        
    
