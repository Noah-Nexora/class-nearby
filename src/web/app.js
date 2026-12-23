'use strict';

const words = {
  brand: ['Класс рядом', 'Class Nearby', '身边课堂'],
  welcome: ['Учитесь вместе', 'Learn together', '一起学习'],
  intro: ['Занятия вашей группы на телефоне и компьютере.', 'Your class on a phone or computer.', '在手机或电脑上参加班级课程。'],
  student: ['Ученик', 'Student', '学生'], teacher: ['Преподаватель', 'Teacher', '教师'],
  setup: ['Создайте пароль преподавателя', 'Create the teacher password', '创建教师密码'],
  signIn: ['Войти', 'Sign in', '登录'], signOut: ['Выйти', 'Sign out', '退出'],
  password: ['Пароль', 'Password', '密码'], passwordShort: ['Введите пароль из 8 или более символов.', 'Use at least 8 characters.', '密码至少需要 8 个字符。'],
  code: ['Номер зачётки', 'Student record number', '学号'],
  codeHint: ['Введите шестизначный номер зачётки и свой пароль.', 'Enter your six-digit record number and your password.', '请输入六位学号和密码。'],
  name: ['ФИО', 'Full name', '姓名'], nameOfGroup: ['Название группы', 'Group name', '班级名称'],
  courses: ['Курсы', 'Courses', '课程'], groups: ['Группы', 'Groups', '班级'],
  students: ['Ученики', 'Students', '学生'], reviews: ['Проверка', 'Review', '批改'],
  group: ['Группа', 'Group', '班级'], allGroups: ['Все группы', 'All groups', '全部班级'],
  noCourses: ['Доступных курсов пока нет.', 'No courses available yet.', '暂无可用课程。'],
  noGroups: ['Сначала добавьте группу.', 'Create a group first.', '请先创建班级。'],
  noStudents: ['Учеников пока нет.', 'No students yet.', '暂无学生。'],
  noReviews: ['Новых ответов на проверку нет.', 'No answers to review.', '暂无待批改答案。'],
  course: ['Курс', 'Course', '课程'], lesson: ['Урок', 'Lesson', '课时'],
  title: ['Название', 'Title', '标题'], description: ['Описание', 'Description', '简介'],
  body: ['Текст урока', 'Lesson text', '课文'], picture: ['Картинка (до 2 МБ)', 'Image (up to 2 MB)', '图片（不超过 2 MB）'],
  question: ['Вопрос', 'Question', '问题'], option: ['Вариант', 'Option', '选项'],
  correct: ['Правильный вариант', 'Correct option', '正确选项'],
  translate: ['Перевод', 'Translation', '翻译'], fallback: ['Часть материалов показана на русском.', 'Some content is shown in Russian.', '部分内容以俄语显示。'],
  add: ['Добавить', 'Add', '添加'], addCourse: ['Создать курс', 'Create course', '创建课程'],
  addLesson: ['Добавить урок', 'Add lesson', '添加课时'], edit: ['Редактировать', 'Edit', '编辑'],
  cancel: ['Отмена', 'Cancel', '取消'], back: ['Назад', 'Back', '返回'],
  delete: ['Удалить', 'Delete', '删除'], removePicture: ['Убрать картинку', 'Remove image', '移除图片'],
  deleteConfirm: ['Удалить без возможности восстановления?', 'Delete permanently?', '确定永久删除吗？'],
  save: ['Сохранить', 'Save', '保存'], saved: ['Сохранено', 'Saved', '已保存'],
  reset: ['Новый пароль', 'New password', '新密码'],
  resetHint: ['Оставьте поле пустым, чтобы сохранить текущий пароль.', 'Leave blank to keep the current password.', '留空以保留当前密码。'],
  published: ['Опубликован', 'Published', '已发布'], draft: ['Черновик', 'Draft', '草稿'],
  openCourse: ['Открыть курс', 'Open course', '打开课程'], publish: ['Опубликовать для учеников', 'Publish to students', '向学生发布'],
  read: ['Материал', 'Reading', '阅读'], quiz: ['Тест', 'Quiz', '测验'], open: ['Открытый ответ', 'Written response', '问答'],
  type: ['Тип задания', 'Activity type', '活动类型'],
  done: ['Отметить прочитанным', 'Mark as read', '标记为已读'], send: ['Отправить ответ', 'Submit answer', '提交答案'],
  next: ['Следующий урок', 'Next lesson', '下一课'], answer: ['Ваш ответ', 'Your answer', '你的答案'],
  pending: ['На проверке', 'Awaiting review', '等待批改'], passed: ['Пройдено', 'Complete', '已完成'],
  retry: ['Попробуйте ещё раз', 'Try again', '再试一次'],
  feedback: ['Комментарий преподавателя', 'Teacher feedback', '教师评语'],
  accept: ['Зачесть', 'Accept', '通过'], return: ['На доработку', 'Request changes', '退回修改'],
  progress: ['Пройдено уроков', 'Lessons completed', '已完成课时'],
  online: ['Ученики онлайн', 'Students online', '在线学生'],
  waiting: ['Загрузка…', 'Loading…', '加载中…'],
  theme: ['Сменить тему', 'Switch theme', '切换主题'], language: ['Язык', 'Language', '语言'],
  credentials: ['Проверьте номер зачётки и пароль.', 'Check your record number and password.', '请检查学号和密码。'],
  teacherCredentials: ['Проверьте пароль преподавателя.', 'Check the teacher password.', '请检查教师密码。'],
  forbidden: ['Войдите снова.', 'Please sign in again.', '请重新登录。'],
  duplicateCode: ['Этот номер зачётки уже занят.', 'This record number is already in use.', '此学号已被使用。'],
  inUse: ['Запись используется. Сначала перенесите учеников и курсы в другую группу.', 'This record is in use. Move its students and courses to another group first.', '此记录正在使用。请先转移学生和课程。'],
  rate: ['Слишком много попыток. Подождите минуту.', 'Too many attempts. Wait a minute.', '尝试次数过多。请等待一分钟。'],
  invalid: ['Проверьте обязательные поля, варианты ответа и размер изображений.', 'Check required fields, answer options and image sizes.', '请检查必填字段、选项及图片大小。'],
  tooLarge: ['Слишком большой объём картинок.', 'The images are too large in total.', '图片总大小超出限制。'],
  emptyCourse: ['Чтобы опубликовать курс, добавьте хотя бы один урок.', 'Add at least one lesson before publishing.', '请至少添加一课后再发布。'],
  stale: ['Запись изменилась. Обновите страницу и повторите.', 'This item changed. Reload and try again.', '该项目已更改。请刷新后重试。'],
  missing: ['Запись больше недоступна.', 'This item is no longer available.', '此项目已不可用。'],
  network: ['Сервер недоступен. Проверьте подключение к сети.', 'Server unavailable. Check your connection.', '无法连接服务器。请检查网络。'],
  moveUp: ['Выше', 'Move up', '上移'], moveDown: ['Ниже', 'Move down', '下移'],
  subject: ['Предмет', 'Subject', '科目'], instructor: ['Преподаватель курса', 'Course teacher', '课程教师'],
  lecture: ['Файл лекции (до 20 МБ)', 'Lecture file (up to 20 MB)', '讲义文件（不超过 20 MB）'],
  downloadLecture: ['Скачать лекцию', 'Download lecture', '下载讲义'],
  removeLecture: ['Убрать файл', 'Remove file', '移除文件'],
  importTests: ['Импорт тестов из Excel / CSV', 'Import quizzes from Excel / CSV', '从 Excel / CSV 导入测验'],
  template: ['Скачать шаблон CSV', 'Download CSV template', '下载 CSV 模板'],
  importFormat: ['Проверьте формат файла по шаблону и соответствие вариантов ответа.',
    'Check the file against the template and verify the choices.', '请检查文件格式与模板一致，并核对选项。'],
  imported: ['Тесты добавлены. Сохраните курс.', 'Quizzes added. Save the course.', '测验已添加，请保存课程。'],
  export: ['Выгрузка Excel', 'Excel export', '导出 Excel'], downloadExcel: ['Скачать Excel', 'Download Excel', '下载 Excel'],
  allStudents: ['Все ученики', 'All students', '所有学生'], allCourses: ['Все курсы', 'All courses', '所有课程'],
  allSubjects: ['Все предметы', 'All subjects', '所有科目'], results: ['Мои результаты', 'My results', '我的成绩'],
  noAnswer: ['Нет ответа', 'No answer yet', '尚未作答'], busy: ['Сервер занят. Повторите попытку.', 'Server is busy. Try again.', '服务器繁忙，请重试。'],
  activate: ['Первый вход', 'First sign-in', '首次登录'],
  activateHint: ['Введите номер зачётки из списка преподавателя и придумайте пароль из 6–32 цифр.',
    'Enter your registered record number and choose a password with 6–32 digits.', '请输入已登记的学号并设置 6 至 32 位数字密码。'],
  pinFormat: ['Пароль ученика должен содержать от 6 до 32 цифр.', 'Use 6 to 32 digits for the student password.', '学生密码须为 6 至 32 位数字。'],
  activateFailed: ['Зачётка ещё не добавлена или пароль уже задан. Проверьте номер или обратитесь к преподавателю.',
    'Check the number: it may be missing from the roster or already activated.', '请核对学号，学号可能尚未登记或已激活。'],
  resetPin: ['Сбросить пароль', 'Reset password', '重置密码'],
  resetConfirm: ['Сбросить пароль? Ученик снова сможет задать его через «Первый вход».',
    'Reset the password so this student can use First sign-in again?', '重置密码并允许学生重新首次登录？'],
  newAccount: ['Ожидает первого входа', 'Awaiting first sign-in', '等待首次登录'],
  forgotTeacher: ['Забыли пароль? Откройте «Сбросить пароль преподавателя» в окне сервера на компьютере.',
    'Forgot your password? Use Reset teacher password in the Windows server window.', '忘记密码？请在 Windows 服务器窗口重置教师密码。'],
  notes: ['Мои заметки', 'My notes', '我的笔记'],
  note: ['Личная заметка', 'Private note', '私人笔记'],
  noNotes: ['Сохранённые заметки из уроков появятся здесь.', 'Notes saved in lessons will appear here.', '在课程中保存的笔记会显示在这里。'],
  noteHint: ['Заметка видна только вам. Чтобы удалить её, очистите поле и сохраните.',
    'Only you can see this note. To delete it, clear the field and save.', '只有你能看到此笔记。清空并保存即可删除。'],
  questions: ['Вопросы к урокам', 'Lesson questions', '课时提问'],
  unclear: ['Мне непонятно', 'I need help', '我有疑问'],
  fragment: ['Фрагмент урока или теста', 'Lesson or quiz excerpt', '课文或测验片段'],
  ask: ['Отправить вопрос', 'Send question', '发送问题'],
  askHint: ['Выделите фрагмент на странице и нажмите «Мне непонятно» или опишите вопрос своими словами.',
    'Select text and choose I need help, or describe the question in your own words.', '选择文本后点击“我有疑问”，也可直接描述问题。'],
  questionText: ['Что непонятно?', 'What needs clarification?', '哪里不明白？'],
  questionEmpty: ['Добавьте фрагмент или напишите вопрос.', 'Add an excerpt or write a question.', '请添加片段或写下问题。'],
  waitingReply: ['Ждёт ответа преподавателя', 'Awaiting teacher reply', '等待教师回复'],
  teacherReply: ['Ответ преподавателя', 'Teacher reply', '教师答复'],
  reply: ['Ответить', 'Reply', '回复'], sent: ['Отправлено', 'Sent', '已发送'],
  noQuestions: ['Вопросов пока нет.', 'No questions yet.', '暂无提问。'],
  checkReplies: ['Обновить ответы', 'Refresh replies', '刷新回复'],
  unanswered: ['Без ответа', 'Unanswered', '未答复'],
  markWhole: ['Уточнить весь урок', 'Ask about the whole lesson', '就整个课时提问'],
  chooseOne: ['Выберите один вариант.', 'Select one option.', '请选择一个选项。'],
  chooseMany: ['Выберите все подходящие варианты.', 'Select all that apply.', '请选择所有适用选项。'],
  courseText: ['Заполните поле или сократите его до указанного числа символов.',
    'Complete this field or shorten it to the indicated limit.', '请填写此字段或将内容缩短至所示限制。'],
  courseQuiz: ['По-русски нужны хотя бы два варианта и выбранный правильный ответ.',
    'Add at least two Russian options and select the correct answer.', '请填写至少两个俄语选项并选择正确答案。'],
  courseQuizOptions: ['В каждом варианте может быть не более 300 символов.',
    'Each option can have at most 300 characters.', '每个选项最多 300 个字符。'],
  courseQuizTranslation: ['Добавьте русский текст для каждого переведённого варианта.',
    'Add Russian text for each translated option.', '请为每个翻译选项添加俄语文本。'],
  coursePicture: ['Проверьте картинку. Поддерживаются PNG, JPEG, WebP и GIF до 2 МБ.',
    'Check the image. Use PNG, JPEG, WebP or GIF up to 2 MB.', '请检查图片。支持不超过 2 MB 的 PNG、JPEG、WebP 和 GIF。'],
  courseLecture: ['Проверьте имя и формат файла лекции.',
    'Check the lecture file name and type.', '请检查讲义文件的名称和类型。'],
  courseLessonLimit: ['В одном курсе может быть до 100 уроков.',
    'A course can have up to 100 lessons.', '一门课程最多包含 100 课时。'],
  lessonPicker: ['Перейти к уроку', 'Jump to a lesson', '跳转到课时'],
  editorPicker: ['Раздел курса', 'Course section', '课程部分'],
  previous: ['Предыдущий урок', 'Previous lesson', '上一课'],
  importFile: ['Файл Excel или CSV', 'Excel or CSV file', 'Excel 或 CSV 文件'],
};

const languages = {ru: 'Русский', en: 'English', zh: '简体中文'};
const app = document.querySelector('#app');
const header = document.querySelector('#header');
const notice = document.querySelector('#notice');
const state = {
  lang: localStorage.getItem('class.language') || 'ru',
  theme: localStorage.getItem('class.theme') || 'light',
  me: null, data: null, tab: 'courses', login: 'student', course: null, lesson: 0,
  entity: null, draft: null, editorLang: 'ru', editorLesson: -1,
};
let noticeTimer;

function t(key) {
  return words[key]?.[Object.keys(languages).indexOf(state.lang)] || words[key]?.[0] || key;
}

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (value === undefined || value === null || value === false) continue;
    if (key.startsWith('on')) node.addEventListener(key.slice(2), value);
    else node.setAttribute(key, value === true ? '' : value);
  }
  for (const child of children.flat(Infinity)) {
    if (child !== null && child !== undefined && child !== false) node.append(child);
  }
  return node;
}

const box = (className, ...children) => el('div', {class: className}, ...children);
const txt = (key, className = '') => el('p', {class: className}, t(key));
const field = (label, control) => el('label', {class: 'field'}, label, control);
const input = (attrs = {}) => el('input', attrs);
const button = (key, onclick, className = '', pressed = undefined) =>
  el('button', {type: 'button', onclick, class: className, 'aria-pressed': pressed}, t(key));
const submit = key => el('button', {type: 'submit', class: 'primary'}, t(key));
const option = (value, label, selected) => el('option', {value, selected}, label);

function toast(key) {
  notice.textContent = t(key);
  clearTimeout(noticeTimer);
  noticeTimer = setTimeout(() => { notice.textContent = ''; }, 5200);
}

async function api(path, body) {
  let response;
  try {
    response = await fetch('/api/' + path, body === undefined ? {} : {
      method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body),
    });
  } catch {
    throw new Error('network');
  }
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    const failure = new Error(error.error || 'network');
    failure.details = error;
    throw failure;
  }
  return response.json();
}

function form(action, ...children) {
  return el('form', {class: 'stack', onsubmit: async event => {
    event.preventDefault();
    const current = event.currentTarget;
    const control = current.querySelector('[type=submit]');
    if (control.disabled) return;
    control.disabled = true;
    try { await action(new FormData(current)); }
    catch (error) { toast(error.message); }
    finally { control.disabled = false; }
  }}, children);
}

async function refresh() {
  state.data = await api('data');
  render();
}

async function load() {
  state.me = await api('me');
  if (state.me.role) {
    await api('heartbeat', {});
    await refresh();
  } else render();
}

function render() {
  document.documentElement.lang = state.lang === 'zh' ? 'zh-Hans' : state.lang;
  document.documentElement.dataset.theme = state.theme;
  document.title = t('brand');
  const lang = el('select', {'aria-label': t('language'), onchange: event => {
    state.lang = event.target.value;
    localStorage.setItem('class.language', state.lang);
    render();
  }}, Object.entries(languages).map(([id, name]) => option(id, name, id === state.lang)));
  const theme = el('button', {type: 'button', 'aria-label': t('theme'), title: t('theme'), onclick: event => {
    state.theme = state.theme === 'light' ? 'dark' : 'light';
    localStorage.setItem('class.theme', state.theme);
    document.documentElement.dataset.theme = state.theme;
    event.currentTarget.textContent = state.theme === 'light' ? '◐' : '◑';
  }}, state.theme === 'light' ? '◐' : '◑');
  header.replaceChildren(box('top',
    box('brand', el('span', {class: 'mark', 'aria-hidden': 'true'}, '✦'), t('brand')),
    box('top-controls', lang, theme,
      state.me?.role && button('signOut', async () => {
        try {
          await api('logout', {});
          Object.assign(state, {data: null, tab: 'courses', course: null, draft: null, entity: null});
          await load();
        } catch (error) { toast(error.message); }
      })),
    state.me?.name && el('strong', {class: 'chip account-name'}, state.me.name)));
  app.replaceChildren(state.me?.role === 'teacher' ? teacherPage()
    : state.me?.role === 'student' ? studentPage() : loginPage());
}

function loginPage() {
  const role = state.me?.setup ? 'setup' : state.login;
  const activation = role === 'activate';
  const student = role === 'student' || activation;
  return box('entry',
    box('hero', el('span', {class: 'mark', 'aria-hidden': 'true'}, '✦'), el('h1', {}, t('welcome')), txt('intro')),
    box('card stack entry-card',
      role === 'setup' ? el('h2', {}, t('setup')) : el('nav', {class: 'login-tabs'},
        ['student', 'activate', 'teacher'].map(item => button(item, () => { state.login = item; render(); }, '', item === role))),
      student && txt(activation ? 'activateHint' : 'codeHint', 'muted'),
      form(async data => {
        try {
          await api('login', {role, code: data.get('code'), secret: data.get('secret')});
        } catch (error) {
          if (error.message !== 'credentials') throw error;
          throw new Error(activation ? 'activateFailed' : student ? 'credentials' : 'teacherCredentials');
        }
        await load();
      },
      student && field(t('code'), input({name: 'code', inputmode: 'numeric', pattern: '[0-9]{6}', maxlength: 6,
        autocomplete: 'username', required: true})),
      field(t('password'), input({name: 'secret', type: 'password', minlength: role === 'setup' ? 8 : undefined,
        inputmode: student ? 'numeric' : undefined, pattern: activation ? '[0-9]{6,32}' : undefined,
        maxlength: activation ? 32 : 200,
        autocomplete: role === 'setup' || activation ? 'new-password' : 'current-password', required: true})),
      submit(role === 'setup' || activation ? 'save' : 'signIn')),
      role === 'teacher' && txt('forgotTeacher', 'muted')));
}

function teacherPage() {
  const data = state.data;
  if (state.draft) return courseEditor();
  const pending = activeReviews();
  return box('teacher-home',
    box('hero', el('h1', {}, t('teacher'))),
    box('grid stats', [['online', data.online], ['students', data.students.length], ['reviews', pending.length],
      ['unanswered', data.questions.filter(item => !item.reply).length]]
      .map(([label, count]) => box('card compact', el('div', {class: 'muted'}, t(label)),
        el('span', {class: 'number', id: label + '-count'}, String(count))))),
    el('nav', {class: 'teacher-tabs', 'aria-label': t('teacher')}, ['courses', 'groups', 'students', 'reviews', 'questions', 'export'].map(tab =>
      button(tab, async () => {
        Object.assign(state, {tab, entity: null});
        if (tab === 'questions') {
          try { state.data.questions = await api('questions'); } catch (error) { toast(error.message); }
        }
        render();
      }, '', state.tab === tab))),
    box('region stack', state.tab === 'courses' ? teacherCourses()
      : state.tab === 'reviews' ? reviewList(pending) : state.tab === 'export' ? exportPage()
        : state.tab === 'questions' ? teacherQuestions() : entityList(state.tab)));
}

function teacherQuestions(courseId, lessonKey) {
  const questions = state.data.questions.filter(item =>
    !courseId || item.course_id === courseId && item.lesson_key === lessonKey);
  return [
    box('row between', el('h2', {}, t('questions')), button('checkReplies', async () => {
      try { await refresh(); } catch (error) { toast(error.message); }
    })),
    !questions.length && txt('noQuestions', 'muted'),
    questions.map(item => {
      const course = state.data.courses.find(current => current.id === item.course_id);
      const index = course?.lessons.findIndex(lesson => lesson.key === item.lesson_key) ?? -1;
      const lesson = course?.lessons[index];
      return box('card stack', el('strong', {}, item.student_name),
        lesson && el('small', {}, localized(course).title + ' / ' + localized(lesson).title),
        !courseId && lesson && box('row', button('openCourse', () => {
          editCourse(course);
          state.editorLesson = index;
          render();
        })),
        item.excerpt && el('blockquote', {class: 'content status'}, item.excerpt),
        item.body && el('p', {class: 'content'}, item.body),
        !item.reply && txt('waitingReply', 'muted'),
        form(async data => {
          await api('question-reply', {id: item.id, reply: data.get('reply')});
          await refresh();
          toast('sent');
        }, field(t('teacherReply'), el('textarea', {name: 'reply', maxlength: 6000, required: true}, item.reply)),
        box('row', submit('reply'))));
    }),
  ];
}

function exportPage() {
  const {groups, students, courses} = state.data;
  const subjects = [...new Set(courses.map(course => course.subject).filter(Boolean))].sort();
  const filter = (name, all, items) => el('select', {name}, option('', t(all)), items);
  return box('card stack', el('h2', {}, t('export')),
    el('form', {class: 'stack', method: 'get', action: '/api/export'},
      box('grid',
        field(t('group'), filter('group', 'allGroups', groups.map(group => option(group.id, group.name)))),
        field(t('student'), filter('student', 'allStudents', students.map(student =>
          option(student.id, student.name + ' · ' + student.code)))),
        field(t('course'), filter('course', 'allCourses', courses.map(course => option(course.id, localized(course).title)))),
        field(t('subject'), filter('subject', 'allSubjects', subjects.map(subject => option(subject, subject))))),
      box('row', submit('downloadExcel'))));
}

function activeReviews() {
  return state.data.answers.filter(answer => {
    if (answer.state !== 'pending') return false;
    const lesson = state.data.courses.find(course => course.id === answer.course_id)
      ?.lessons.find(item => item.key === answer.lesson_key);
    return lesson?.kind === 'open' && lesson.revision === answer.revision;
  });
}

function teacherCourses() {
  const courses = state.data.courses;
  return [
    box('row between', el('h2', {}, t('courses')), button('addCourse', () => editCourse(), 'primary')),
    courses.length ? box('grid', courses.map(course => box('card stack',
      box('row between', el('h3', {}, localized(course).title), el('span', {class: 'chip'}, t(course.published ? 'published' : 'draft'))),
      el('small', {}, [groupName(course.group_id), course.subject, course.instructor].filter(Boolean).join(' · ')),
      box('row', button('edit', () => editCourse(course)), removeButton('course', course.id))
    ))) : txt('noCourses', 'muted'),
  ];
}

function groupName(id) {
  return state.data.groups.find(group => group.id === id)?.name || t('allGroups');
}

function dropGroups(id, all) {
  return el('select', {name: 'group_id', required: !all},
    all && option('', t('allGroups'), id == null),
    state.data.groups.map(group => option(group.id, group.name, group.id === id)));
}

function removeButton(type, id) {
  return button('delete', async () => {
    if (!confirm(t('deleteConfirm'))) return;
    try {
      await api(type, {id, remove: true});
      state.entity = null;
      await refresh();
      toast('saved');
    } catch (error) { toast(error.message); }
  }, 'danger');
}

function entityList(tab) {
  const student = tab === 'students';
  const type = student ? 'student' : 'group';
  const records = state.data[tab];
  const available = !student || state.data.groups.length > 0;
  const current = state.entity;
  return [
    box('row between', el('h2', {}, t(tab)),
      available && button('add', () => { state.entity = {}; render(); }, 'primary')),
    !available && txt('noGroups', 'muted'),
    current && box('card', form(async data => {
      await api(type, {id: current.id, name: data.get('name'),
        ...(student && {code: data.get('code'), group_id: Number(data.get('group_id'))})});
      state.entity = null;
      await refresh();
      toast('saved');
    },
    field(t(student ? 'name' : 'nameOfGroup'), input({name: 'name', value: current.name,
      required: true, maxlength: student ? 120 : 100})),
    student && field(t('group'), dropGroups(current.group_id, false)),
    student && field(t('code'), input({name: 'code', value: current.code, required: true,
      inputmode: 'numeric', pattern: '[0-9]{6}', maxlength: 6})),
    student && !current.activated && el('small', {}, t('newAccount')),
    box('row', submit('save'), button('cancel', () => { state.entity = null; render(); })))),
    !records.length && available && txt(student ? 'noStudents' : 'noGroups', 'muted'),
    records.map(record => box('card compact row between',
      box('', el('strong', {}, record.name), student && el('div', {class: 'muted'},
        record.code + ' · ' + groupName(record.group_id) + (record.activated ? '' : ' · ' + t('newAccount')))),
      box('row', student && record.activated && button('resetPin', async () => {
        if (!confirm(t('resetConfirm'))) return;
        try {
          await api('student', {...record, reset: true});
          await refresh();
          toast('saved');
        } catch (error) { toast(error.message); }
      }), button('edit', () => { state.entity = record; render(); }), removeButton(type, record.id)))),
  ];
}

function emptyWords(lesson = false) {
  return Object.fromEntries(Object.keys(languages).map(lang => [lang, lesson
    ? {title: '', body: '', prompt: '', options: ['', '', '', '']}
    : {title: '', description: ''}]));
}

function editCourse(course) {
  state.editorIssue = null;
  state.draft = course ? JSON.parse(JSON.stringify(course))
    : {words: emptyWords(), subject: '', instructor: '', published: false, group_id: null, lessons: []};
  for (const lesson of state.draft.lessons) {
    for (const value of Object.values(lesson.words)) value.options ||= ['', '', '', ''];
    if (lesson.legacy_options?.length <= 4 && lesson.kind === 'open') {
      lesson.legacy_options.forEach((value, index) => { lesson.words.ru.options[index] = value; });
    }
    lesson.correct ??= 0;
  }
  state.editorLang = 'ru';
  state.editorLesson = -1;
  render();
  window.scrollTo(0, 0);
}

function bound(label, object, key, attrs, multiline = false) {
  const oninput = event => { object[key] = event.target.value; };
  const control = multiline
    ? el('textarea', {...attrs, oninput}, object[key])
    : input({...attrs, oninput, value: object[key]});
  return field(label, control);
}

function courseEditor() {
  const draft = state.draft;
  const index = state.editorLesson;
  const active = draft.lessons[index];
  const lang = state.editorLang;
  const addLesson = () => {
    draft.lessons.push(blankLesson());
    state.editorLesson = draft.lessons.length - 1;
    render();
  };
  const sections = [{index: -1, label: t('course')}, ...draft.lessons.map((lesson, i) => ({
    index: i, label: (i + 1) + '. ' + (localized(lesson).title || t('lesson')),
  }))];
  return box('stack editor-page',
    box('page-heading', button('back', () => {
      state.draft = null;
      render();
    }), el('h2', {}, localized(draft).title || t('addCourse'))),
    box('layout',
      lessonNavigation('editorPicker', sections, index, selected => { state.editorLesson = selected; render(); },
        button('addLesson', addLesson),
        el('details', {class: 'editor-import'}, el('summary', {}, t('importTests')),
          box('inset', testImport(draft)))),
      box('card stack editor-panel',
        el('nav', {class: 'editor-languages', 'aria-label': t('translate')}, Object.entries(languages).map(([id, name]) =>
          el('button', {type: 'button', 'aria-pressed': lang === id, onclick: () => { state.editorLang = id; render(); }}, name))),
        form(async () => {
          const lessons = draft.lessons.map(item => ({...item,
            picture: item.picture?.startsWith('/api/media/') ? 'stored' : item.picture}));
          try {
            await api('course', {...draft, lessons});
          } catch (error) {
            const details = error.details || {};
            if (Number.isInteger(details.lessonIndex)) state.editorLesson = details.lessonIndex;
            else if (details.field) state.editorLesson = -1;
            if (languages[details.lang]) state.editorLang = details.lang;
            state.editorIssue = {code: error.message, ...details};
            render();
            return;
          }
          state.draft = null;
          state.editorIssue = null;
          await refresh();
          toast('saved');
        }, state.editorIssue && courseIssue(state.editorIssue, draft),
        active ? lessonFields(draft, active, index, lang) : courseFields(draft, lang),
        box('row form-action', submit('save'))),
        active && draft.id && box('stack', teacherQuestions(draft.id, active.key)))));
}

function lessonNavigation(label, sections, current, onSelect, ...tools) {
  return box('card stack lesson-navigation',
    box('lesson-picker', field(t(label), el('select', {
      onchange: event => onSelect(Number(event.target.value)),
    }, sections.map(item => option(item.index, item.label, item.index === current))))),
    el('nav', {class: 'stack lesson-list', 'aria-label': t(label)}, sections.map(item =>
      el('button', {type: 'button', 'aria-pressed': item.index === current,
        onclick: () => onSelect(item.index)}, item.label))),
    tools);
}

function courseIssue(issue, draft) {
  const lesson = draft.lessons[issue.lessonIndex];
  const fieldKey = issue.field === 'prompt' ? 'question' : issue.field;
  const parts = [
    lesson && t('lesson') + ' ' + (issue.lessonIndex + 1) + ' — ' + localized(lesson).title,
    fieldKey && t(fieldKey) + ' · ' + languages[issue.lang] + ' · ' + issue.maximum,
    t(issue.code),
  ].filter(Boolean);
  return el('div', {class: 'status course-issue', role: 'alert'}, parts.map(value => el('div', {}, value)));
}

function blankLesson(kind = 'read') {
  const key = Array.from(crypto.getRandomValues(new Uint8Array(12)),
    value => value.toString(16).padStart(2, '0')).join('');
  return {key, kind, correct: 0, words: emptyWords(true), picture: '', lecture: null};
}

function readDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = () => reject(new Error('invalid'));
    reader.readAsDataURL(file);
  });
}

function testImport(draft) {
  const template = 'question;option1;option2;option3;option4;correct;lang;key\r\n'
    + 'Сколько будет 2 + 2?;3;4;;;2;ru;q1\r\n'
    + 'What is 2 + 2?;3;4;;;2;en;q1\r\n'
    + '2 加 2 等于多少？;3;4;;;2;zh;q1\r\n';
  return box('stack',
    field(t('importFile'), input({type: 'file', accept: '.xlsx,.csv', onchange: async event => {
      const control = event.target;
      const file = control.files[0];
      if (!file) return;
      control.disabled = true;
      try {
        if (file.size > 4_000_000) throw new Error('tooLarge');
        const content = (await readDataUrl(file)).split(',')[1];
        const {rows} = await api('import', {name: file.name, content});
        const tests = new Map();
        rows.forEach((row, i) => {
          const [question, ...cells] = row.map(value => String(value ?? '').trim());
          const options = Array.from({length: 4}, (_, index) => cells[index] || '');
          const correct = Number(cells[4]) - 1;
          const language = cells[5] || 'ru';
          const key = cells[6] || String(i);
          if (!Number.isInteger(correct) || correct < 0 || correct > 3
            || !options[correct] || !Object.hasOwn(languages, language) || !question || question.length > 2000
            || options.some(text => text.length > 300) || options.filter(Boolean).length < 2) throw new Error('importFormat');
          if (!tests.has(key)) tests.set(key, blankLesson('quiz'));
          const lesson = tests.get(key);
          if (lesson.words[language].title
            || (Object.values(lesson.words).some(value => value.title) && lesson.correct !== correct)) {
            throw new Error('importFormat');
          }
          Object.assign(lesson.words[language], {title: question.slice(0, 150), prompt: question, options});
          lesson.correct = correct;
        });
        if (draft.lessons.length + tests.size > 100 || [...tests.values()].some(test =>
          !test.words.ru.title || ['en', 'zh'].some(lang =>
            test.words[lang].options.some((value, i) => value && !test.words.ru.options[i])))) {
          throw new Error('importFormat');
        }
        state.editorLesson = draft.lessons.length;
        draft.lessons.push(...tests.values());
        render();
        toast('imported');
      } catch (error) { toast(error.message); }
      finally { control.disabled = false; control.value = ''; }
    }})),
    el('a', {download: 'quiz-template.csv',
      href: 'data:text/csv;charset=utf-8,' + encodeURIComponent('\ufeff' + template)}, t('template')));
}

function courseFields(draft, lang) {
  const labels = draft.words[lang];
  const groups = dropGroups(draft.group_id, true);
  groups.addEventListener('change', () => { draft.group_id = groups.value ? Number(groups.value) : null; });
  return [
    bound(t('title'), labels, 'title', {maxlength: 150, required: lang === 'ru'}),
    bound(t('description'), labels, 'description', {maxlength: 3000}, true),
    bound(t('subject'), draft, 'subject', {maxlength: 120}),
    bound(t('instructor'), draft, 'instructor', {maxlength: 120}),
    field(t('group'), groups),
    el('label', {class: 'row'}, input({type: 'checkbox', checked: draft.published,
      onchange: event => { draft.published = event.target.checked; }}), t('publish')),
  ];
}

function lessonFields(draft, lesson, index, lang) {
  const label = lesson.words[lang];
  function move(offset) {
    const target = index + offset;
    [draft.lessons[index], draft.lessons[target]] = [draft.lessons[target], draft.lessons[index]];
    state.editorLesson = target;
    render();
  }
  return [
    box('row', index > 0 && button('moveUp', () => move(-1)),
      index < draft.lessons.length - 1 && button('moveDown', () => move(1)),
      button('delete', () => {
        if (!confirm(t('deleteConfirm'))) return;
        draft.lessons.splice(index, 1);
        state.editorLesson = index - 1;
        render();
      }, 'danger')),
    bound(t('title'), label, 'title', {required: lang === 'ru', maxlength: 150}),
    bound(t('body'), label, 'body', {class: 'long', maxlength: 30000}, true),
    field(t('picture'), input({type: 'file', accept: 'image/png,image/jpeg,image/webp,image/gif', onchange: event => {
      const file = event.target.files[0];
      if (!file) return;
      if (file.size > 2_000_000) { toast('tooLarge'); return; }
      if (!/^image\/(png|jpeg|webp|gif)$/.test(file.type)) { toast('invalid'); return; }
      const reader = new FileReader();
      reader.onload = () => { lesson.picture = reader.result; render(); };
      reader.onerror = () => toast('invalid');
      reader.readAsDataURL(file);
    }})),
    lesson.picture && el('img', {class: 'lesson-image', src: lesson.picture, alt: label.title}),
    illustrations(lesson, label.title),
    lesson.picture && button('removePicture', () => { lesson.picture = ''; render(); }),
    field(t('lecture'), input({type: 'file', accept: '.pdf,.docx,.pptx,.txt,.odt,.odp', onchange: async event => {
      const control = event.target;
      const file = control.files[0];
      if (!file) return;
      control.disabled = true;
      try {
        if (file.size > 20_000_000) throw new Error('tooLarge');
        if (!/\.(pdf|docx|pptx|txt|odt|odp)$/i.test(file.name)) throw new Error('invalid');
        lesson.lecture = {name: file.name, content: (await readDataUrl(file)).split(',')[1]};
        render();
      } catch (error) { toast(error.message); }
      finally { control.disabled = false; control.value = ''; }
    }})),
    lesson.lecture && box('row', el('span', {}, lesson.lecture.name),
      button('removeLecture', () => { lesson.lecture = null; render(); })),
    field(t('type'), el('select', {onchange: event => { lesson.kind = event.target.value; render(); }},
      ['read', 'quiz', 'open'].map(kind => option(kind, t(kind), lesson.kind === kind)))),
    lesson.kind !== 'read' && bound(t('question'), label, 'prompt', {maxlength: 2000, required: lang === 'ru'}, true),
    lesson.kind === 'quiz' && label.options.map((_, i) =>
      bound(t('option') + ' ' + (i + 1), label.options, i, {maxlength: 300})),
    lesson.kind === 'quiz' && field(t('correct'), el('select', {onchange: event => { lesson.correct = Number(event.target.value); }},
      [0, 1, 2, 3].map(i => option(i, t('option') + ' ' + (i + 1), lesson.correct === i)))),
  ];
}

function reviewList(answers) {
  if (!answers.length) return txt('noReviews', 'muted');
  return answers.map(answer => {
    const course = state.data.courses.find(item => item.id === answer.course_id);
    const lesson = course.lessons.find(item => item.key === answer.lesson_key);
    return box('card stack', el('h3', {}, answer.student_name), el('small', {},
      localized(course).title + ' / ' + localized(lesson).title),
    el('p', {class: 'content status'}, answer.answer),
    form(async data => {
      await api('review', {...answer, state: data.get('state'), feedback: data.get('feedback')});
      await refresh();
      toast('saved');
    }, field(t('feedback'), el('textarea', {name: 'feedback', maxlength: 4000})),
    field(t('reviews'), el('select', {name: 'state'}, option('passed', t('accept')), option('retry', t('return')))),
    submit('save')));
  });
}

function localized(item) {
  const base = item.words.ru;
  const translated = item.words[state.lang] || {};
  const result = {};
  let fallback = false;
  for (const [key, value] of Object.entries(base)) {
    if (Array.isArray(value)) {
      result[key] = value.map((text, i) => {
        if (state.lang !== 'ru' && text && !translated[key]?.[i]) fallback = true;
        return translated[key]?.[i] || text;
      });
    } else {
      result[key] = translated[key] || value;
      if (state.lang !== 'ru' && value && !translated[key]) fallback = true;
    }
  }
  return {...result, fallback};
}

function savedAnswer(course, lesson) {
  return state.data.answers.find(answer => answer.course_id === course.id
    && answer.lesson_key === lesson.key && answer.revision === lesson.revision);
}

function studentPage() {
  const courses = state.data.courses;
  const course = courses.find(item => item.id === state.course);
  if (!course && state.tab === 'notes') {
    const notes = state.data.notes.flatMap(note => {
      const item = courses.find(candidate => candidate.id === note.course_id);
      const index = item?.lessons.findIndex(candidate => candidate.key === note.lesson_key) ?? -1;
      if (index < 0) return [];
      return [box('card stack', el('h2', {}, localized(item.lessons[index]).title),
        el('small', {}, localized(item).title), el('p', {class: 'content'}, note.body),
        box('row', button('openCourse', () => { state.course = item.id; state.lesson = index; render(); })))];
    });
    return box('stack', box('hero', el('h1', {}, t('notes'))),
      box('row', button('back', () => { state.tab = 'courses'; render(); })), notes.length ? notes : txt('noNotes', 'muted'));
  }
  if (state.tab === 'results' && !course) {
    return box('stack', box('hero', el('h1', {}, t('results'))),
      button('back', () => { state.tab = 'courses'; render(); }),
      courses.map(item => box('card stack', el('h2', {}, localized(item).title),
        item.lessons.map(lesson => {
          const result = savedAnswer(item, lesson);
          const lessonWords = localized(lesson);
          const answer = result && lesson.kind === 'quiz'
            ? lessonWords.options[Number(result.answer)] : result?.answer;
          return box('stack', box('row between', el('strong', {}, lessonWords.title),
            el('span', {class: 'chip'}, t(result?.state || 'noAnswer'))),
          answer && el('div', {class: 'content'}, t('answer') + ' — ' + answer),
          result?.feedback && el('div', {class: 'content'}, t('feedback') + ' — ' + result.feedback),
          el('hr'));
        }))));
  }
  if (!course) return box('student-home',
    box('hero row between', el('h1', {}, t('courses')), box('row student-links', button('notes', () => {
      state.tab = 'notes'; render();
    }), button('results', async () => {
      state.tab = 'results';
      try { await refresh(); } catch (error) { toast(error.message); }
    }, 'primary'))),
    courses.length ? box('grid', courses.map(item => {
      const label = localized(item);
      const complete = item.lessons.filter(lesson => savedAnswer(item, lesson)?.state === 'passed').length;
      return box('card stack', el('h2', {}, label.title), label.description && el('p', {class: 'content'}, label.description),
        label.fallback && txt('fallback', 'muted'),
        el('small', {}, t('progress') + ' ' + complete + ' / ' + item.lessons.length),
        el('progress', {value: complete, max: item.lessons.length, 'aria-label': t('progress')}),
        button('openCourse', () => {
          state.course = item.id;
          state.lesson = Math.max(0, item.lessons.findIndex(lesson => savedAnswer(item, lesson)?.state !== 'passed'));
          render();
          window.scrollTo(0, 0);
        }, 'primary'));
    })) : txt('noCourses'));
  state.lesson = Math.min(state.lesson, course.lessons.length - 1);
  const lesson = course.lessons[state.lesson];
  const label = localized(lesson);
  const answer = savedAnswer(course, lesson);
  const manualChoices = lesson.kind === 'open' && lesson.legacy_choice && lesson.legacy_options?.length;
  function show(index) {
    state.lesson = index;
    render();
    window.scrollTo(0, 0);
    document.querySelector('#lesson-title')?.focus({preventScroll: true});
  }
  const sections = course.lessons.map((item, index) => ({
    index, label: (index + 1) + '. ' + localized(item).title + (savedAnswer(course, item)?.state === 'passed' ? ' ✓' : ''),
  }));
  return box('stack lesson-page',
    box('page-heading', button('back', async () => {
      state.course = null;
      try { await refresh(); } catch (error) { render(); toast(error.message); }
    }), el('h2', {}, localized(course).title)),
    box('layout',
      lessonNavigation('lessonPicker', sections, state.lesson, show),
      box('card stack lesson-panel',
        box('lesson-heading', el('small', {class: 'chip'}, t('lesson') + ' ' + (state.lesson + 1) + ' / ' + course.lessons.length),
          el('h1', {id: 'lesson-title', tabindex: -1}, label.title)),
        label.fallback && txt('fallback', 'muted'),
        label.body && el('div', {class: 'content'}, label.body),
        lesson.picture && el('img', {class: 'lesson-image', src: lesson.picture, alt: label.title}),
        illustrations(lesson, label.title),
        lesson.lecture && el('a', {href: lesson.lecture.url, class: 'status lecture-download'},
          t('downloadLecture') + ' — ' + lesson.lecture.name),
        lesson.kind !== 'read' && el('p', {class: 'content lesson-prompt'}, label.prompt),
        answer && el('div', {class: 'status', id: 'lesson-result', role: 'status', tabindex: -1}, el('strong', {}, t(answer.state)),
          lesson.kind === 'quiz' && el('p', {class: 'content'}, t('answer') + ' — ' + label.options[Number(answer.answer)]),
          answer.feedback && el('p', {class: 'content'}, t('feedback') + ' — ' + answer.feedback)),
        !['passed', 'pending'].includes(answer?.state) && form(async data => {
          const value = lesson.kind === 'quiz' ? Number(data.get('answer'))
            : manualChoices ? data.getAll('answer').map(Number) : data.get('answer');
          await api('answer', {course_id: course.id, lesson_key: lesson.key, revision: lesson.revision, answer: value});
          await refresh();
          const result = document.querySelector('#lesson-result');
          result?.focus({preventScroll: true});
          result?.scrollIntoView({block: 'nearest'});
        },
        lesson.kind === 'quiz' && label.options.map((text, index) => text && el('label', {class: 'option'},
          input({type: 'radio', name: 'answer', value: index, required: true}), el('span', {}, text))),
        manualChoices ? [
          txt(lesson.legacy_choice === 'single' ? 'chooseOne' : 'chooseMany', 'muted'),
          lesson.legacy_options.map((text, index) => el('label', {class: 'option'},
            input({type: lesson.legacy_choice === 'single' ? 'radio' : 'checkbox',
              name: 'answer', value: index, required: lesson.legacy_choice === 'single'}), el('span', {}, text))),
        ] : lesson.kind === 'open' && field(t('answer'), el('textarea', {name: 'answer', required: true, maxlength: 8000})),
        box('row form-action', submit(lesson.kind === 'read' ? 'done' : 'send'))),
        lessonTools(course, lesson),
        course.lessons.length > 1 && el('nav', {class: 'lesson-steps', 'aria-label': t('lessonPicker')},
          state.lesson > 0 && button('previous', () => show(state.lesson - 1)),
          state.lesson + 1 < course.lessons.length && button('next', () => show(state.lesson + 1), 'primary')))));
}

function illustrations(lesson, title) {
  if (!lesson.illustration_urls?.length) return null;
  return box('illustrations', lesson.illustration_urls.map(src =>
    el('a', {href: src, target: '_blank', rel: 'noopener'},
      el('img', {class: 'lesson-image', loading: 'lazy', src, alt: title}))));
}

function questionCards(courseId, lessonKey) {
  return state.data.questions.filter(item => item.course_id === courseId && item.lesson_key === lessonKey).map(item =>
    box('status stack', item.excerpt && el('blockquote', {class: 'content'}, item.excerpt),
      item.body && el('div', {class: 'content'}, item.body),
      item.reply ? [el('strong', {}, t('teacherReply')), el('div', {class: 'content'}, item.reply)]
        : el('small', {}, t('waitingReply'))));
}

function lessonTools(course, lesson) {
  const key = {course_id: course.id, lesson_key: lesson.key, revision: lesson.revision};
  const ownNote = state.data.notes.find(item => item.course_id === course.id && item.lesson_key === lesson.key);
  const replies = el('div', {class: 'stack', id: 'lesson-replies'}, questionCards(course.id, lesson.key));
  const excerpt = el('textarea', {name: 'excerpt', maxlength: 1000, rows: 2});
  const composer = el('details', {},
    el('summary', {}, t('unclear')), box('stack inset', txt('askHint', 'muted'),
      form(async data => {
        await api('question', {...key, body: data.get('body'), excerpt: data.get('excerpt')});
        state.data.questions = await api('questions');
        replies.replaceChildren(...questionCards(course.id, lesson.key));
        excerpt.value = '';
        questionBody.value = '';
        composer.open = false;
        toast('sent');
      }, field(t('fragment'), excerpt), box('row', button('markWhole', () => {
        const label = localized(lesson);
        excerpt.value = label.prompt || label.title;
        if (excerpt.value.length > 1000) excerpt.value = excerpt.value.slice(0, 1000);
      })), field(t('questionText'),
        el('textarea', {name: 'body', maxlength: 6000, rows: 3})), box('row', submit('ask')))));
  const questionBody = composer.querySelector('[name=body]');
  const capture = () => {
    const selection = window.getSelection()?.toString().trim();
    if (selection) excerpt.value = selection.slice(0, 1000);
  };
  composer.querySelector('summary').addEventListener('pointerdown', capture);
  return box('stack lesson-tools',
    el('details', {}, el('summary', {}, t('note')),
      box('stack inset', txt('noteHint', 'muted'), form(async data => {
        const body = String(data.get('body')).trim();
        await api('note', {...key, body});
        state.data.notes = state.data.notes.filter(item => item.course_id !== course.id || item.lesson_key !== lesson.key);
        if (body) state.data.notes.push({...key, body});
        toast('saved');
      }, field(t('note'), el('textarea', {name: 'body', maxlength: 6000}, ownNote?.body)), box('row', submit('save'))))),
    composer, replies);
}

async function heartbeat() {
  if (!state.me?.role) return;
  try {
    await api('heartbeat', {});
    const counter = document.querySelector('#online-count');
    if (counter) {
      const summary = await api('online');
      counter.textContent = summary.online;
      const unanswered = document.querySelector('#unanswered-count');
      if (unanswered) unanswered.textContent = summary.unanswered;
    }
    const replies = document.querySelector('#lesson-replies');
    const course = replies && state.data.courses.find(item => item.id === state.course);
    if (course) {
      const lesson = course.lessons[state.lesson];
      const questions = await api('questions');
      if (replies.isConnected && lesson) {
        state.data.questions = questions;
        replies.replaceChildren(...questionCards(course.id, lesson.key));
      }
    }
  } catch (error) {
    if (error.message !== 'forbidden') return;
    state.me = null;
    state.draft = null;
    await load().catch(failure => toast(failure.message));
    toast('forbidden');
  }
}

app.append(txt('waiting'));
load().catch(error => { render(); toast(error.message); });
setInterval(heartbeat, 25_000);
