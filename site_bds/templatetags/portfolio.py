from html import escape
from html.parser import HTMLParser
from pathlib import Path

from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def preview_url(field):
    """Use a current WebP preview when available, otherwise keep the original."""
    try:
        source = Path(field.path)
        preview = source.with_name(source.name + '.webp')
        if preview.stat().st_mtime_ns >= source.stat().st_mtime_ns:
            return field.storage.url(field.name + '.webp')
    except (OSError, NotImplementedError):
        pass
    return field.url


class CardMarkup(HTMLParser):
    """Keep simple formatting without nesting links inside the card link."""
    tags = {'p', 'br', 'strong', 'b', 'em', 'i', 'u', 's', 'mark', 'ul', 'ol', 'li', 'code'}

    def __init__(self, inline=False):
        super().__init__()
        self.blocks = {'p', 'ul', 'ol', 'li'} if inline else set()
        self.parts = []
        self.hidden = False

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style'):
            self.hidden = True
        elif tag in self.tags and tag not in self.blocks:
            self.parts.append(f'<{tag}>')

    def handle_endtag(self, tag):
        if tag in ('script', 'style'):
            self.hidden = False
        elif tag in self.blocks:
            self.parts.append(' ')
        elif tag in self.tags and tag != 'br':
            self.parts.append(f'</{tag}>')
        elif tag in ('div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            self.parts.append(' ')

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(escape(data, quote=False))


@register.filter
def card_markup(value, mode=None):
    parser = CardMarkup(inline=mode == 'inline')
    parser.feed(str(value))
    parser.close()
    return mark_safe(''.join(parser.parts).strip())
