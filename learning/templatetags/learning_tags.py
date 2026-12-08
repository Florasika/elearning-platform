import markdown as md
from django import template
from django.template.loader import render_to_string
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


ART_KEYS = {"hello", "lists", "files", "objects", "api", "tables", "charts", "scrape", "model", "segments"}


@register.simple_tag
def course_art(key):
    """L'illustration d'un cours (un petit SVG de templates/learning/art/). Une clé inconnue donne le cahier par défaut."""
    return mark_safe(render_to_string(f"learning/art/{key if key in ART_KEYS else 'default'}.html"))
