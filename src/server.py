import hashlib
import hmac
import io
import json
import os
import re
import secrets
import sqlite3
import time
from contextlib import closing
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path, PurePath
from urllib.parse import parse_qs, quote, urlsplit

from files import AOS_COVER_BACKGROUND, LECTURES, decode, safe_name, test_rows, workbook_bytes

WEB = Path(__file__).parent / 'web'
LANGS = ('ru', 'en', 'zh')
IMAGE = re.compile(r'data:image/(?:png|jpeg|webp|gif);base64,[A-Za-z0-9+/=]+')


class Invalid(Exception):
    def __init__(self, status, code, **location):
        self.status, self.code = status, code
        self.location = location


def require(condition, code='invalid', status=400):
    if not condition:
        raise Invalid(status, code)


def password_hash(password, salt):
    return hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 600_000).hex()


def connect(path):
    db = sqlite3.connect(path, timeout=15)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    return db


def initialize(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(connect(path)) as db, db:
        db.execute('PRAGMA journal_mode=WAL')
        db.executescript('''
            CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS groups(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
                code TEXT NOT NULL UNIQUE, password TEXT NOT NULL,
                group_id INTEGER NOT NULL REFERENCES groups ON DELETE RESTRICT);
            CREATE TABLE IF NOT EXISTS courses(id INTEGER PRIMARY KEY AUTOINCREMENT, content TEXT NOT NULL,
                published INTEGER NOT NULL, group_id INTEGER REFERENCES groups ON DELETE RESTRICT);
            CREATE TABLE IF NOT EXISTS answers(student_id INTEGER REFERENCES students ON DELETE CASCADE,
                course_id INTEGER REFERENCES courses ON DELETE CASCADE, lesson_key TEXT NOT NULL,
                revision TEXT NOT NULL, answer TEXT NOT NULL, state TEXT NOT NULL, feedback TEXT NOT NULL,
                PRIMARY KEY(student_id, course_id, lesson_key));
            CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, student_id INTEGER REFERENCES students
                ON DELETE CASCADE, seen INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS media(course_id INTEGER REFERENCES courses ON DELETE CASCADE,
                lesson_key TEXT NOT NULL, kind TEXT NOT NULL, name TEXT NOT NULL, mime TEXT NOT NULL,
                content BLOB NOT NULL, PRIMARY KEY(course_id, lesson_key, kind));
            CREATE TABLE IF NOT EXISTS notes(student_id INTEGER REFERENCES students ON DELETE CASCADE,
                course_id INTEGER REFERENCES courses ON DELETE CASCADE, lesson_key TEXT NOT NULL,
                body TEXT NOT NULL, PRIMARY KEY(student_id, course_id, lesson_key));
            CREATE TABLE IF NOT EXISTS questions(id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER REFERENCES students ON DELETE CASCADE,
                course_id INTEGER REFERENCES courses ON DELETE CASCADE, lesson_key TEXT NOT NULL,
                excerpt TEXT NOT NULL, body TEXT NOT NULL, reply TEXT NOT NULL DEFAULT '',
                created INTEGER NOT NULL);
            CREATE INDEX IF NOT EXISTS questions_student ON questions(student_id, course_id, lesson_key);
            CREATE TABLE IF NOT EXISTS course_imports(source TEXT PRIMARY KEY,
                course_id INTEGER REFERENCES courses ON DELETE CASCADE);
            CREATE INDEX IF NOT EXISTS session_activity ON sessions(seen);
            CREATE INDEX IF NOT EXISTS student_group ON students(group_id);
            CREATE INDEX IF NOT EXISTS course_group ON courses(group_id, published);
        ''')


def clean_text(value, length, required=False, code='invalid'):
    require(isinstance(value, str) and len(value) <= length and (not required or value.strip()), code)
    return value.strip()


def store_password(secret):
    salt = os.urandom(16)
    return salt.hex() + ':' + password_hash(secret, salt)


def check_password(stored, secret):
    salt, expected = stored.split(':')
    return hmac.compare_digest(expected, password_hash(secret, bytes.fromhex(salt)))


def clean_translations(data, fields):
    require(isinstance(data, dict))
    result = {}
    for lang in LANGS:
        values = data.get(lang, {})
        require(isinstance(values, dict))
        result[lang] = {}
        for field, (maximum, mandatory) in fields.items():
            try:
                result[lang][field] = clean_text(values.get(field, ''), maximum, mandatory and lang == 'ru')
            except Invalid as error:
                raise Invalid(400, 'courseText', field=field, lang=lang, maximum=maximum) from error
    return result


def clean_course(data):
    result = {'words': clean_translations(data.get('words'), {
        'title': (150, True), 'description': (3000, False),
    }), 'lessons': [], 'subject': clean_text(data.get('subject', ''), 120),
        'instructor': clean_text(data.get('instructor', ''), 120)}
    lessons = data.get('lessons')
    require(isinstance(lessons, list) and len(lessons) <= 100, 'courseLessonLimit')
    keys = set()
    for index, item in enumerate(lessons):
        try:
            lesson = clean_lesson(item, keys)
        except Invalid as error:
            error.location['lessonIndex'] = index
            raise
        result['lessons'].append(lesson)
        keys.add(lesson['key'])
    return result


def clean_lesson(item, keys):
    require(isinstance(item, dict))
    key = item.get('key')
    require(isinstance(key, str) and re.fullmatch('[a-zA-Z0-9-]{8,64}', key) and key not in keys)
    kind = item.get('kind')
    require(kind in ('read', 'quiz', 'open'))
    words = clean_translations(item.get('words'), {
        'title': (150, True), 'body': (30000, False), 'prompt': (2000, kind != 'read'),
    })
    correct = item.get('correct') if kind == 'quiz' else None
    if kind == 'quiz':
        require(type(correct) is int and 0 <= correct < 4, 'courseQuiz')
        for lang in LANGS:
            options = item['words'].get(lang, {}).get('options', [])
            try:
                require(isinstance(options, list) and len(options) == 4, 'courseQuizOptions')
                words[lang]['options'] = [clean_text(option, 300, code='courseQuizOptions') for option in options]
            except Invalid as error:
                error.location['lang'] = lang
                raise
        require(words['ru']['options'][correct] and sum(map(bool, words['ru']['options'])) >= 2, 'courseQuiz')
        for lang in ('en', 'zh'):
            if any(value and not words['ru']['options'][index] for index, value in enumerate(words[lang]['options'])):
                raise Invalid(400, 'courseQuizTranslation', lang=lang)
    picture = item.get('picture', '')
    require(isinstance(picture, str) and len(picture) <= 2_800_000 and
            (not picture or IMAGE.fullmatch(picture) or picture == 'stored'), 'coursePicture')
    lecture = item.get('lecture')
    require(lecture is None or lecture == '' or isinstance(lecture, dict), 'courseLecture')
    try:
        lecture_name = safe_name(lecture.get('name')) if lecture else ''
    except ValueError as error:
        raise Invalid(400, 'courseLecture') from error
    if lecture:
        require(PurePath(lecture_name).suffix.lower() in LECTURES, 'courseLecture')
    illustrations = item.get('illustrations', 0)
    require(type(illustrations) is int and 0 <= illustrations <= 12)
    legacy = item.get('legacy_options', [])
    require(isinstance(legacy, list) and len(legacy) <= 12)
    choice = item.get('legacy_choice', '')
    require(choice in ('', 'single', 'multiple'))
    return dict(key=key, kind=kind, words=words, correct=correct, picture='stored' if picture else '',
                lecture=lecture_name, illustrations=illustrations, legacy_choice=choice,
                legacy_options=[clean_text(value, 300) for value in legacy])


def revision(lesson):
    russian = lesson['words']['ru']
    fields = [lesson['kind'], russian['prompt'], russian.get('options'), lesson['correct']]
    if lesson.get('legacy_choice') and lesson.get('legacy_options') and lesson['kind'] == 'open':
        fields.extend([lesson['legacy_choice'], lesson['legacy_options']])
    return hashlib.sha256(json.dumps(fields).encode()).hexdigest()


def course_data(row, db=None):
    course = dict(id=row['id'], group_id=row['group_id'], published=bool(row['published']),
                  **json.loads(row['content']))
    hidden = set()
    if db is not None and any(lesson.get('illustrations') for lesson in course['lessons']):
        hidden = {(entry['lesson_key'], entry['kind']) for entry in db.execute(
            "SELECT lesson_key, kind FROM media WHERE course_id=? AND kind LIKE 'illustration-%' AND lower(name)=?",
            (course['id'], AOS_COVER_BACKGROUND))}
    for lesson in course['lessons']:
        lesson['revision'] = revision(lesson)
        base = f"/api/media/{course['id']}/{lesson['key']}/"
        if lesson['picture'] == 'stored':
            lesson['picture'] = base + 'picture'
        if lesson.get('lecture'):
            lesson['lecture'] = dict(name=lesson['lecture'], url=base + 'lecture')
        else:
            lesson['lecture'] = None
        kinds = (f'illustration-{index}' for index in range(lesson.get('illustrations', 0)))
        lesson['illustration_urls'] = [base + kind for kind in kinds if (lesson['key'], kind) not in hidden]
    return course


def online_count(db, now=None):
    return db.execute('SELECT COUNT(DISTINCT student_id) FROM sessions WHERE seen>?',
                      ((now or int(time.time())) - 75,)).fetchone()[0]


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 192

    def __init__(self, address, path):
        self.path = path
        self.failed = {}
        self.remote_seen = {}
        initialize(path)
        super().__init__(address, Handler)


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(15)

    def log_message(self, *_):
        pass

    def send(self, body, content_type, status=200, cookie=None, filename=None):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        policy = "default-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
        if content_type == 'image/svg+xml':
            policy = "sandbox; default-src 'none'; style-src 'unsafe-inline'; img-src data:"
        self.send_header('Content-Security-Policy', policy)
        if cookie is not None:
            self.send_header('Set-Cookie', 'class_session=' + cookie +
                             '; Path=/; HttpOnly; SameSite=Strict' + ('; Max-Age=0' if not cookie else ''))
        if filename:
            self.send_header('Content-Disposition', "attachment; filename*=UTF-8''" + quote(filename, safe=''))
        self.end_headers()
        self.wfile.write(body)

    def json(self, value, status=200, cookie=None):
        self.send(json.dumps(value, ensure_ascii=False).encode(), 'application/json; charset=utf-8', status, cookie)

    def handle_api(self, method):
        db = connect(self.server.path)
        try:
            with db:
                data = {}
                if method == 'POST':
                    require(self.headers.get_content_type() == 'application/json')
                    origin = self.headers.get('Origin')
                    require(not origin or origin == 'http://' + self.headers.get('Host', ''), 'forbidden', 403)
                    size = int(self.headers.get('Content-Length', '0'))
                    require(0 < size <= 36_000_000, 'tooLarge', 413)
                    data = json.loads(self.rfile.read(size))
                    require(isinstance(data, dict))
                result, cookie = self.dispatch(db, urlsplit(self.path).path, method, data)
            if isinstance(result, tuple):
                body, mime, filename = result
                self.send(body, mime, filename=filename)
            else:
                self.json(result, cookie=cookie)
        except Invalid as error:
            self.json({'error': error.code, **error.location}, error.status)
        except (ValueError, KeyError, TypeError):
            self.json({'error': 'invalid'}, 400)
        except sqlite3.IntegrityError:
            self.json({'error': 'inUse'}, 409)
        except sqlite3.OperationalError as error:
            if 'locked' not in str(error):
                raise
            self.json({'error': 'busy'}, 503)
        finally:
            db.close()

    def dispatch(self, db, path, method, data):
        now = int(time.time())
        cookies = SimpleCookie(self.headers.get('Cookie', ''))
        token = cookies['class_session'].value if 'class_session' in cookies else ''
        session = db.execute('SELECT student_id FROM sessions WHERE token=? AND seen>?', (token, now - 86400)).fetchone()
        teacher = session is not None and session['student_id'] is None
        student = None
        if session and not teacher:
            student = db.execute('SELECT * FROM students WHERE id=?', (session['student_id'],)).fetchone()
        role = 'teacher' if teacher else 'student' if student else None

        if path == '/api/me' and method == 'GET':
            setup = not db.execute("SELECT 1 FROM settings WHERE key='password'").fetchone()
            return dict(role=role, setup=setup and self.client_address[0] == '127.0.0.1',
                        name=student['name'] if student else None), None
        if path == '/api/login' and method == 'POST':
            ip = self.client_address[0]
            failures, since = self.server.failed.get(ip, (0, now))
            if now - since >= 60:
                failures, since = 0, now
            require(failures < 10, 'rate', 429)
            secret = clean_text(data.get('secret'), 200, True)
            student_id = None
            checked_credential = None
            if data.get('role') == 'setup':
                require(ip == '127.0.0.1', 'forbidden', 403)
                require(len(secret) >= 8, 'passwordShort')
                db.execute("INSERT INTO settings VALUES ('password', ?)",
                           (store_password(secret),))
                valid = True
            elif data.get('role') == 'teacher':
                stored = db.execute("SELECT value FROM settings WHERE key='password'").fetchone()
                valid = bool(stored and check_password(stored['value'], secret))
                if valid:
                    checked_credential = stored['value']
            elif data.get('role') in ('student', 'activate'):
                code = clean_text(data.get('code'), 6, True)
                require(re.fullmatch('[0-9]{6}', code))
                match = db.execute('SELECT id,password FROM students WHERE code=?', (code,)).fetchone()
                if data['role'] == 'activate':
                    require(re.fullmatch('[0-9]{6,32}', secret), 'pinFormat')
                    valid = bool(match and not match['password'])
                    if valid:
                        stored = store_password(secret)
                        claimed = db.execute('UPDATE students SET password=? WHERE id=? AND password=?',
                                             (stored, match['id'], '')).rowcount
                        valid = bool(claimed)
                else:
                    valid = bool(match and match['password'] and check_password(match['password'], secret))
                    if valid:
                        checked_credential = match['password']
                student_id = match['id'] if valid else None
            else:
                raise Invalid(400, 'invalid')
            if not valid:
                self.server.failed[ip] = failures + 1, since
                raise Invalid(401, 'credentials')
            if checked_credential:
                db.execute('BEGIN IMMEDIATE')
                if student_id is None:
                    current = db.execute("SELECT value FROM settings WHERE key='password'").fetchone()
                else:
                    current = db.execute('SELECT password FROM students WHERE id=?', (student_id,)).fetchone()
                require(current and current[0] == checked_credential, 'credentials', 401)
            self.server.failed.pop(ip, None)
            db.execute('DELETE FROM sessions WHERE seen<? OR token=?', (now - 86400, token))
            token = secrets.token_urlsafe(32)
            db.execute('INSERT INTO sessions VALUES (?,?,?)', (token, student_id, now))
            return {}, token
        if path == '/api/logout' and method == 'POST':
            db.execute('DELETE FROM sessions WHERE token=?', (token,))
            return {}, ''
        require(role, 'forbidden', 403)
        if path == '/api/heartbeat' and method == 'POST':
            db.execute('UPDATE sessions SET seen=? WHERE token=?', (now, token))
            return {}, None
        if path == '/api/online' and method == 'GET':
            require(teacher, 'forbidden', 403)
            return dict(online=online_count(db, now), unanswered=db.execute(
                "SELECT COUNT(*) FROM questions WHERE reply=''").fetchone()[0]), None
        if path == '/api/questions' and method == 'GET':
            return self.questions(db, student['id'] if student else None), None
        if path.startswith('/api/media/') and method == 'GET':
            return self.media(db, path, teacher, student), None
        if path == '/api/export' and method == 'GET':
            require(teacher, 'forbidden', 403)
            return self.export(db, parse_qs(urlsplit(self.path).query)), None
        if path == '/api/data' and method == 'GET':
            if teacher:
                result = self.teacher_data(db, now)
            else:
                result = self.student_data(db, student)
            return result, None
        require(method == 'POST', 'missing', 404)
        if teacher:
            return self.mutate(db, path, data), None
        if path == '/api/answer':
            return self.answer(db, student, data), None
        if path in ('/api/note', '/api/question'):
            course, lesson = self.get_lesson(db, data, student)
            key = student['id'], course['id'], lesson['key']
            body = clean_text(data.get('body', ''), 6000)
            if path == '/api/note':
                if body:
                    db.execute('INSERT INTO notes VALUES (?,?,?,?) ON CONFLICT(student_id,course_id,lesson_key) '
                               'DO UPDATE SET body=excluded.body', (*key, body))
                else:
                    db.execute('DELETE FROM notes WHERE student_id=? AND course_id=? AND lesson_key=?', key)
            else:
                excerpt = clean_text(data.get('excerpt', ''), 1000)
                require(body or excerpt, 'questionEmpty')
                db.execute('INSERT INTO questions(student_id,course_id,lesson_key,excerpt,body,created) VALUES (?,?,?,?,?,?)',
                           (*key, excerpt, body, now))
            return {}, None
        raise Invalid(403, 'forbidden')

    def questions(self, db, student_id=None):
        selected = 'WHERE q.student_id=?' if student_id is not None else ''
        params = (student_id,) if student_id is not None else ()
        return [dict(row) for row in db.execute(
            'SELECT q.*, s.name AS student_name FROM questions q JOIN students s ON s.id=q.student_id '
            f'{selected} ORDER BY q.id DESC', params)]

    def teacher_data(self, db, now):
        return dict(groups=[dict(row) for row in db.execute('SELECT * FROM groups ORDER BY name')],
                    students=[dict(row) for row in db.execute(
                        "SELECT id,name,code,group_id,password<>'' AS activated FROM students ORDER BY name")],
                    courses=[course_data(row, db) for row in db.execute('SELECT * FROM courses ORDER BY id')],
                    answers=[dict(row) for row in db.execute(
                        'SELECT a.*, s.name AS student_name FROM answers a JOIN students s ON s.id=a.student_id')],
                    online=online_count(db, now), questions=self.questions(db))

    def student_data(self, db, student):
        courses = []
        for row in db.execute('SELECT * FROM courses WHERE published=1 AND (group_id IS NULL OR group_id=?)',
                              (student['group_id'],)):
            course = course_data(row, db)
            for lesson in course['lessons']:
                lesson.pop('correct')
            courses.append(course)
        answers = [dict(row) for row in db.execute('SELECT * FROM answers WHERE student_id=?', (student['id'],))]
        notes = [dict(row) for row in db.execute('SELECT * FROM notes WHERE student_id=?', (student['id'],))]
        return dict(courses=courses, answers=answers, notes=notes, questions=self.questions(db, student['id']))

    def mutate(self, db, path, data):
        key = data.get('id')
        require(key is None or type(key) is int and key > 0)
        if path == '/api/import':
            try:
                return dict(rows=test_rows(data.get('name'), data.get('content')))
            except Exception as error:
                raise Invalid(400, 'importFormat') from error
        if path in ('/api/group', '/api/student', '/api/course'):
            table = {'/api/group': 'groups', '/api/student': 'students', '/api/course': 'courses'}[path]
            if key is not None:
                require(db.execute(f'SELECT 1 FROM {table} WHERE id=?', (key,)).fetchone(), 'missing', 404)
            if data.get('remove') is True:
                require(key is not None)
                db.execute(f'DELETE FROM {table} WHERE id=?', (key,))
                return {}
            if table == 'groups':
                fields = dict(name=clean_text(data.get('name'), 100, True))
            elif table == 'students':
                require(type(data.get('group_id')) is int)
                code = clean_text(data.get('code'), 6, True)
                require(re.fullmatch('[0-9]{6}', code))
                require(not db.execute('SELECT 1 FROM students WHERE code=? AND id<>?', (code, key or 0)).fetchone(),
                        'duplicateCode', 409)
                fields = dict(name=clean_text(data.get('name'), 120, True), group_id=data['group_id'], code=code)
                secret = clean_text(data.get('secret', ''), 200)
                reset = data.get('reset') is True
                if secret:
                    require(bool(re.fullmatch('[0-9]{6,32}', secret)) or len(secret) >= 8, 'pinFormat')
                    fields['password'] = store_password(secret)
                elif key is None or reset:
                    fields['password'] = ''
                if key is not None:
                    old_code = db.execute('SELECT code FROM students WHERE id=?', (key,)).fetchone()['code']
                    if secret or reset or old_code != code:
                        db.execute('DELETE FROM sessions WHERE student_id=?', (key,))
            else:
                require(data.get('group_id') is None or type(data['group_id']) is int)
                require(type(data.get('published')) is bool)
                course = clean_course(data)
                require(not data['published'] or course['lessons'], 'emptyCourse')
                fields = dict(content=json.dumps(course, ensure_ascii=False),
                              published=data['published'], group_id=data.get('group_id'))
            if key is None:
                columns = ','.join(fields)
                placeholders = ','.join('?' for _ in fields)
                key = db.execute(f'INSERT INTO {table} ({columns}) VALUES ({placeholders})',
                                 tuple(fields.values())).lastrowid
            else:
                assignments = ','.join(column + '=?' for column in fields)
                db.execute(f'UPDATE {table} SET {assignments} WHERE id=?', (*fields.values(), key))
            if table == 'courses':
                self.update_media(db, key, data['lessons'], course['lessons'])
                keys = [lesson['key'] for lesson in course['lessons']]
                params = ','.join('?' for _ in keys)
                for related in ('questions', 'notes'):
                    db.execute(f'DELETE FROM {related} WHERE course_id=? AND lesson_key NOT IN ({params})', (key, *keys))
            return dict(id=key)
        if path == '/api/question-reply':
            reply = clean_text(data.get('reply'), 6000, True)
            require(db.execute('UPDATE questions SET reply=? WHERE id=?', (reply, key)).rowcount, 'missing', 404)
            return {}
        if path == '/api/review':
            require(data.get('state') in ('passed', 'retry'))
            course, lesson = self.get_lesson(db, data)
            require(lesson['kind'] == 'open')
            feedback = clean_text(data.get('feedback', ''), 4000)
            changed = db.execute('UPDATE answers SET state=?, feedback=? WHERE student_id=? AND course_id=? '
                                 'AND lesson_key=? AND revision=? AND state=? AND answer=?',
                                 (data['state'], feedback, data.get('student_id'), course['id'], lesson['key'],
                                  revision(lesson), 'pending', data.get('answer'))).rowcount
            require(changed, 'stale', 409)
            return {}
        raise Invalid(404, 'missing')

    def update_media(self, db, course_id, inputs, lessons):
        desired = set()
        for item, lesson in zip(inputs, lessons):
            key = lesson['key']
            picture = item.get('picture')
            lecture = item.get('lecture')
            if picture:
                desired.add((key, 'picture'))
                if picture != 'stored':
                    head, encoded = picture.split(',', 1)
                    content = decode(encoded, 2_000_000)
                    db.execute('INSERT OR REPLACE INTO media VALUES (?,?,?,?,?,?)',
                               (course_id, key, 'picture', 'image', head[5:].split(';')[0], content))
            desired.update((key, f'illustration-{index}') for index in range(lesson['illustrations']))
            if lecture:
                desired.add((key, 'lecture'))
                if 'content' in lecture:
                    content = decode(lecture['content'], 20_000_000)
                    require(content)
                    db.execute('INSERT OR REPLACE INTO media VALUES (?,?,?,?,?,?)',
                               (course_id, key, 'lecture', lesson['lecture'], 'application/octet-stream', content))
        existing = {(row['lesson_key'], row['kind']) for row in db.execute(
            'SELECT lesson_key, kind FROM media WHERE course_id=?', (course_id,))}
        require(desired <= existing)
        db.executemany('DELETE FROM media WHERE course_id=? AND lesson_key=? AND kind=?',
                       [(course_id, key, kind) for key, kind in existing - desired])

    def media(self, db, path, teacher, student):
        match = re.fullmatch(r'/api/media/([0-9]+)/([a-zA-Z0-9-]{8,64})/(picture|lecture|illustration-[0-9]{1,2})', path)
        require(match, 'missing', 404)
        course_id, key, kind = match.groups()
        course = db.execute('SELECT published, group_id FROM courses WHERE id=?', (course_id,)).fetchone()
        require(course and (teacher or course['published'] and course['group_id'] in (None, student['group_id'])),
                'missing', 404)
        row = db.execute('SELECT name, mime, content FROM media WHERE course_id=? AND lesson_key=? AND kind=?',
                         (course_id, key, kind)).fetchone()
        require(row and not (kind.startswith('illustration-') and row['name'].casefold() == AOS_COVER_BACKGROUND),
                'missing', 404)
        return row['content'], row['mime'], row['name'] if kind == 'lecture' else None

    def export(self, db, query):
        def filter_value(name):
            return query.get(name, [''])[0]

        group = filter_value('group')
        student = filter_value('student')
        course_id = filter_value('course')
        subject = filter_value('subject')
        for number in (group, student, course_id):
            require(not number or re.fullmatch('[0-9]+', number))
        roster = list(db.execute('SELECT s.id, s.name, s.code, s.group_id, g.name AS group_name '
                                 'FROM students s JOIN groups g ON g.id=s.group_id '
                                 'WHERE (?="" OR s.group_id=CAST(? AS INTEGER)) AND (?="" OR s.id=CAST(? AS INTEGER)) '
                                 'ORDER BY g.name, s.name', (group, group, student, student)))
        courses = [course_data(row) for row in db.execute('SELECT * FROM courses ORDER BY id')
                   if not course_id or row['id'] == int(course_id)]
        if subject:
            courses = [course for course in courses if course.get('subject') == subject]
        results = {(row['student_id'], row['course_id'], row['lesson_key']): row for row in db.execute('SELECT * FROM answers')}
        statuses = {'passed': 'Пройдено', 'pending': 'На проверке', 'retry': 'Требуется повтор', '': 'Нет ответа'}
        summary = []
        detail = []
        for pupil in roster:
            for course in courses:
                if course['group_id'] not in (None, pupil['group_id']):
                    continue
                identity = [pupil['group_name'], pupil['name'], pupil['code'], course.get('subject', ''),
                            course.get('instructor', ''), course['words']['ru']['title']]
                completed = 0
                for lesson in course['lessons']:
                    result = results.get((pupil['id'], course['id'], lesson['key']))
                    if result and result['revision'] != lesson['revision']:
                        result = None
                    status, answer, feedback = (result['state'], result['answer'], result['feedback']) if result else ('', '', '')
                    if lesson['kind'] == 'quiz' and answer.isdecimal():
                        answer = lesson['words']['ru']['options'][int(answer)]
                    completed += status == 'passed'
                    detail.append(identity + [lesson['words']['ru']['title'], statuses[status], answer, feedback])
                summary.append(identity + [completed, len(course['lessons'])])
        headings = ['Группа', 'ФИО', 'Зачётка', 'Предмет', 'Преподаватель', 'Курс']
        body = workbook_bytes([
            ('Сводка', headings + ['Пройдено', 'Всего уроков'], summary),
            ('По урокам', headings + ['Урок', 'Статус', 'Ответ', 'Комментарий'], detail),
        ])
        return body, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'Результаты.xlsx'

    def get_lesson(self, db, data, student=None):
        row = db.execute('SELECT * FROM courses WHERE id=?', (data.get('course_id'),)).fetchone()
        require(row and (student is None or row['published'] and row['group_id'] in (None, student['group_id'])),
                'missing', 404)
        course = course_data(row)
        lesson = next((item for item in course['lessons'] if item['key'] == data.get('lesson_key')), None)
        require(lesson, 'missing', 404)
        require(data.get('revision') == revision(lesson), 'stale', 409)
        return course, lesson

    def answer(self, db, student, data):
        db.execute('BEGIN IMMEDIATE')
        course, lesson = self.get_lesson(db, data, student)
        version = revision(lesson)
        key = (student['id'], course['id'], lesson['key'])
        previous = db.execute('SELECT * FROM answers WHERE student_id=? AND course_id=? AND lesson_key=?', key).fetchone()
        if previous and previous['revision'] == version and previous['state'] in ('passed', 'pending'):
            return dict(state=previous['state'])
        answer = ''
        state = 'passed'
        if lesson['kind'] == 'quiz':
            option = data.get('answer')
            require(type(option) is int and 0 <= option < 4 and lesson['words']['ru']['options'][option])
            answer = str(option)
            state = 'passed' if option == lesson['correct'] else 'retry'
        elif lesson['kind'] == 'open':
            choices = lesson.get('legacy_options')
            if choices and lesson.get('legacy_choice'):
                selected = data.get('answer')
                require(isinstance(selected, list) and 1 <= len(selected) <= len(choices))
                require(all(type(index) is int and 0 <= index < len(choices) for index in selected))
                require(len(set(selected)) == len(selected) and
                        (lesson['legacy_choice'] == 'multiple' or len(selected) == 1))
                answer = '\n'.join(choices[index] for index in selected)
            else:
                answer = clean_text(data.get('answer'), 8000, True)
            state = 'pending'
        db.execute('INSERT INTO answers VALUES (?,?,?,?,?,?,?) ON CONFLICT(student_id,course_id,lesson_key) '
                   'DO UPDATE SET revision=excluded.revision, answer=excluded.answer, state=excluded.state, feedback=excluded.feedback',
                   (*key, version, answer, state, ''))
        return dict(state=state)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ('/', '/connection') and self.client_address[0] != '127.0.0.1':
            self.server.remote_seen[self.client_address[0]] = time.monotonic()
        if path == '/connection':
            self.send('Связь есть. Сервер «Класс рядом» доступен.\nConnection OK.\n'.encode(),
                      'text/plain; charset=utf-8')
            return
        if path.startswith('/api/'):
            self.handle_api('GET')
            return
        assets = {'/': ('index.html', 'text/html'), '/app.js': ('app.js', 'text/javascript'),
                  '/style.css': ('style.css', 'text/css')}
        if path not in assets:
            self.json({'error': 'missing'}, 404)
            return
        file, content_type = assets[path]
        self.send((WEB / file).read_bytes(), content_type + '; charset=utf-8')

    def do_POST(self):
        self.handle_api('POST')
