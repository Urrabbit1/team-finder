from urllib.parse import urlparse

from django import forms

from .models import Project

WWW_PREFIX_LENGTH = 4


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ["name", "description", "github_url", "status"]

    def clean_github_url(self):
        url = self.cleaned_data.get("github_url")
        if not url:
            return url

        host = urlparse(url).netloc.lower()
        if host.startswith("www."):
            host = host[WWW_PREFIX_LENGTH:]

        if host != "github.com":
            raise forms.ValidationError(
                "Ссылка должна вести именно на GitHub."
            )

        return url
