from django import template
import string
register = template.Library()

@register.filter
def get_percentage_one(dictionary, key):
    return dictionary.get(key)

@register.filter
def get_percentage_hundred(dictionary, key):
    aux = dictionary.get(key)
    return int(aux*100)

@register.filter
def percentage_to_hundred(i):
    return int(i*100)