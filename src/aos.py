import hashlib
import json
import re
from contextlib import closing
from dataclasses import dataclass, field
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

from files import AOS_COVER_BACKGROUND


SKIP = {'head', 'script', 'style', 'noscript', 'iframe', 'object', 'template'}
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link',
        'meta', 'param', 'source', 'track', 'wbr'}
LINES = {'div', 'p', 'br', 'li', 'td', 'tr', 'h1', 'h2', 'h3', 'h4'}
PICTURES = {'.png': 'image/png', '.jpeg': 'image/jpeg', '.jpg': 'image/jpeg', '.jfif': 'image/jpeg',
            '.gif': 'image/gif', '.webp': 'image/webp', '.svg': 'image/svg+xml'}


@dataclass
class Element:
    tag: str
    attributes: dict = field(default_factory=dict)
    children: list = field(default_factory=list)

    def walk(self):
        if self.tag == 'object':
            yield self
            return
        if self.tag in SKIP:
            return
        yield self
        for child in self.children:
            if isinstance(child, Element):
                yield from child.walk()

    def text(self):
        if self.tag in SKIP:
            return ''
        value = ''.join(child.text() if isinstance(child, Element) else child for child in self.children)
        if self.tag == 'img':
            value = self.attributes.get('alt') or ''
        return '\n' + value + '\n' if self.tag in LINES else value

    def has_class(self, name):
        return name in (self.attributes.get('class') or '').split()


class FrameParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Element('document')
        self.stack = [self.root]
        self.interactive = False

    def handle_starttag(self, tag, attributes):
        element = Element(tag, dict(attributes))
        self.stack[-1].children.append(element)
        if tag == 'script' and re.search(r'vin_(radio|check|order|drag|spin)\.js',
                                         element.attributes.get('src') or '', re.I):
            self.interactive = True
        if tag not in VOID:
            self.stack.append(element)

    def handle_startendtag(self, tag, attributes):
        self.handle_starttag(tag, attributes)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def tidy(text):
    parts = [' '.join(line.split()) for line in text.splitlines()]
    return '\n'.join(part for part in parts if part)


def decoded_html(path):
    raw = path.read_bytes()
    if b'windows-1251' in raw[:5000].lower():
        return raw.decode('cp1251', errors='replace')
    try:
        return raw.decode('utf-8-sig')
    except UnicodeDecodeError:
        return raw.decode('cp1251', errors='replace')


def picture_paths(nodes, page, boundary):
    found = set()
    for node in nodes:
        if node.tag not in ('img', 'object'):
            continue
        source = node.attributes.get('src') or node.attributes.get('data') or ''
        try:
            url = urlsplit(source)
            if url.scheme or url.netloc or not url.path or url.path.startswith(('/', '\\')):
                continue
            image = (page.parent / unquote(url.path)).resolve()
            if (image.name.casefold() == AOS_COVER_BACKGROUND or image in found
                    or not image.is_relative_to(boundary) or image.suffix.lower() not in PICTURES
                    or not image.is_file() or image.stat().st_size > 8_000_000):
                continue
        except (OSError, ValueError):
            continue
        found.add(image)
        yield image


def parse_frame(page, boundary):
    parser = FrameParser()
    parser.feed(decoded_html(page))
    nodes = list(parser.root.walk())
    body = next((node for node in nodes if node.tag == 'body'), parser.root)
    question = next((tidy(node.text()) for node in nodes if node.has_class('control_question_text')), '')
    headings = [tidy(node.text()) for node in nodes if node.tag in ('h1', 'h2')]
    controls = tuple(node for node in nodes if node.has_class('area_box'))
    options = list(dict.fromkeys(tidy(node.text()).replace('\n', ' ') for node in controls))
    options = [value for value in options if value]
    activity = bool(question or parser.interactive or any(node.has_class('control_header') for node in nodes))
    test = question or ('Опишите решение задания и обоснуйте ответ.' if activity else '')
    choice = ('multiple' if any(node.attributes.get('type') == 'checkbox' for node in nodes)
              else 'single' if any(node.attributes.get('type') == 'radio' for node in nodes) else '')
    content = tidy(body.text())
    if options and activity:
        content = '' if choice and 2 <= len(options) <= 12 else (
            'Варианты ответа\n\n' + '\n'.join(f'{index}. {value}' for index, value in enumerate(options, 1)))
    assets = list(picture_paths(nodes, page, boundary))[:12]
    if not content and not test and not assets:
        return None
    title = next((item for item in reversed(headings) if item), '') or question or page.parent.name
    relative = page.relative_to(boundary).as_posix()
    key = hashlib.sha256(relative.encode()).hexdigest()[:22]
    words = {lang: {'title': '', 'body': '', 'prompt': ''} for lang in ('ru', 'en', 'zh')}
    words['ru'] = {'title': title[:150], 'body': content[:30000], 'prompt': test[:2000]}
    lesson = {'key': key, 'kind': 'open' if activity else 'read', 'words': words,
              'correct': None, 'picture': '', 'lecture': '', 'illustrations': len(assets),
              'legacy_options': [value[:300] for value in options] if 2 <= len(options) <= 12 else [],
              'legacy_choice': choice if activity else ''}
    return lesson, assets


def html_groups(folder):
    groups = {}
    for page in folder.rglob('index.html'):
        if page.resolve().is_relative_to(folder) and re.fullmatch(r'frame\s*\d+', page.parent.name, re.I):
            groups.setdefault(page.parent.parent, []).append(page)
    if not groups and (folder / 'index.html').is_file():
        groups[folder] = [folder / 'index.html']
    return groups


def import_courses(folder, path):
    from server import connect, initialize

    folder = folder.resolve(strict=True)
    if (folder / 'courses').is_dir():
        folder = (folder / 'courses').resolve()
    boundary = next((parent for parent in (folder, *folder.parents) if parent.name.lower() == 'courses'), folder)
    initialize(path)
    totals = {'courses': 0, 'lessons': 0, 'checks': 0, 'skipped': 0}
    with closing(connect(path)) as db:
        for section, pages in sorted(html_groups(folder).items()):
            pages.sort(key=lambda page: int(next(iter(re.findall(r'\d+', page.parent.name)), '0')))
            for start in range(0, len(pages), 100):
                batch = pages[start:start + 100]
                source = '\n'.join(page.relative_to(boundary).as_posix() for page in batch)
                source_id = hashlib.sha256(source.encode()).hexdigest()
                if db.execute('SELECT 1 FROM course_imports WHERE source=?', (source_id,)).fetchone():
                    totals['skipped'] += 1
                    continue
                frames = [result for page in batch if page.stat().st_size <= 2_000_000
                          if (result := parse_frame(page, boundary))]
                if not frames:
                    continue
                heading = ' / '.join(section.relative_to(boundary).parts) or section.name
                if len(pages) > 100:
                    heading += f' · {start // 100 + 1}'
                lessons = [lesson for lesson, _ in frames]
                course = {'words': {'ru': {'title': heading[:150], 'description': 'Импорт из АОС'},
                                    'en': {'title': '', 'description': ''}, 'zh': {'title': '', 'description': ''}},
                          'subject': 'АОС', 'instructor': '', 'lessons': lessons}
                with db:
                    course_id = db.execute('INSERT INTO courses(content,published,group_id) VALUES (?,0,NULL)',
                                           (json.dumps(course, ensure_ascii=False),)).lastrowid
                    db.execute('INSERT INTO course_imports VALUES (?,?)', (source_id, course_id))
                    for lesson, assets in frames:
                        for index, image in enumerate(assets):
                            mime = PICTURES[image.suffix.lower()]
                            db.execute('INSERT INTO media VALUES (?,?,?,?,?,?)',
                                       (course_id, lesson['key'], f'illustration-{index}', image.name,
                                        mime, image.read_bytes()))
                totals['courses'] += 1
                totals['lessons'] += len(lessons)
                totals['checks'] += sum(lesson['kind'] == 'open' for lesson in lessons)
    return totals
