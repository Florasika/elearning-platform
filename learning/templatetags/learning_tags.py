import markdown as md
from django import template
from django.utils.safestring import mark_safe

from learning.ui import badge_for, group_for

register = template.Library()


@register.filter
def markdown(text):
    """Le contenu vient de l'admin (toi) : on le rend tel quel en HTML."""
    return mark_safe(md.markdown(text or "", extensions=["fenced_code", "tables", "sane_lists", "toc"]))


@register.filter
def badge(subject):
    return badge_for(subject)


@register.filter
def group(subject):
    return group_for(subject)
