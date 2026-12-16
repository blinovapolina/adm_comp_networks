"""Generate the report from the current run. Requires the macOS Chrome binary."""
import html
import json
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
work, chrome, pin = sys.argv[1:]
work = Path(work)
shots = root / "report" / "screenshots"
shots.mkdir(exist_ok=True)
esc = html.escape


def capture(*flags, url):
    with tempfile.TemporaryDirectory(dir=work) as profile:
        subprocess.run([chrome, "--headless", "--disable-gpu",
                        "--no-first-run", "--no-default-browser-check",
                        "--user-data-dir=" + profile, *flags, url],
                       check=True, stdout=subprocess.DEVNULL)


def read(name):
    return (work / name).read_text().strip()


def shot(name, command, output):
    page = work / (name + ".html")
    page.write_text('<meta charset="utf-8"><style>*{box-sizing:border-box}'
                    'body{margin:0;padding:24px;background:#17212b;color:#eff4f7}'
                    'pre{font:19px/1.5 Menlo,monospace;white-space:pre-wrap;overflow-wrap:anywhere}'
                    'b{color:#8edaca}</style><pre><b>' + esc(command)
                    + '</b>\n\n' + esc(output) + '</pre>')
    height = 145 + 32 * (len(output.splitlines()) + output.count('\nPLAY RECAP'))
    capture("--window-size=1280," + str(max(350, height)),
            "--screenshot=" + str(shots / (name + ".png")), url=page.as_uri())


def summary(name):
    return next(line for line in reversed(read(name).splitlines()) if "failed=" in line)


def figure(name, caption):
    path = (shots / (name + ".png")).as_uri()
    return f'<figure><img src="{path}"><figcaption>{caption}</figcaption></figure>'


# Select lines from the unmodified command logs for readable figures.
changes = [line for line in read("file.txt").splitlines()
           if line.startswith(("TASK [", "+First", "-First", "+Second", "test !"))]
shot("01-ping", "ansible my_servers -m ping", read("ping.txt"))
shot("02-file", "ansible-playbook file_demo.yml --diff", "\n".join(changes + [summary("file.txt")]))
tasks = [line.split(" ***")[0] for line in read("deploy.txt").splitlines()
         if line.startswith(("TASK [", "RUNNING HANDLER"))]
shot("03-deploy", "ansible-playbook caddy_deploy.yml",
     "\n".join(tasks + [summary("deploy.txt"), "Second run:", summary("repeat.txt")]))
event = json.loads(read("access.json"))
shot("04-https", "curl --cacert root.crt -D - https://localhost:8443/",
     read("headers.txt") + "\n\naccess.log (selected fields)\n" +
     f'{event["request"]["method"]} {event["request"]["uri"]}   status={event["status"]}')
capture("--window-size=1100,520", "--ignore-certificate-errors-spki-list=" + pin,
        "--screenshot=" + str(shots / "05-site.png"), url="https://localhost:8443/")

titles = ["Введение", "1 Настройка Ansible", "2 Работа с файлом",
          "3 Развёртывание Caddy", "4 Проверка HTTPS", "Заключение",
          "Список использованных источников"]
intro = """<p>Цель работы — автоматизировать операции с файлом и развернуть веб-сервер Caddy с помощью Ansible [1]. Выбран вариант 2а: своя страница и дополнительный заголовок ответа.</p>
<table><tr><th>Компонент</th><th>Назначение</th></tr><tr><td>Docker Desktop, Debian 12</td><td>Локальный Linux-стенд на Mac</td></tr><tr><td>Ansible Core</td><td>Выполнение плейбуков в контейнере</td></tr><tr><td>Caddy</td><td>HTTPS и раздача файлов</td></tr><tr><td>curl, Chrome</td><td>Проверка ответа и отображения страницы</td></tr></table>"""
contents = [
    intro,
    "<h3>1.1 Подготовка стенда</h3><p>Команда <code>docker compose up -d --build</code> подготавливает контейнер Debian с Ansible. Проект доступен внутри по пути /lab. Порт 8443 опубликован на петлевом интерфейсе Mac.</p><h3>1.2 Проверка подключения</h3><p>Файл ansible.cfg указывает на inventory/hosts. Узел local_server входит в группу my_servers и использует локальное подключение внутри контейнера. Ответ pong подтверждает выполнение модуля на узле [2].</p>" + figure("01-ping", "Рисунок 1 — Ответ модуля ping"),
    "<p>Плейбук file_demo.yml выполняет четыре действия. Модуль copy записывает First version в файл /tmp/adm-lab2-demo.txt. Команда cat читает файл по тому же пути. При несовпадении текста задача завершится ошибкой. Затем copy записывает Second version, а модуль file удаляет файл. На рисунке показаны строки вывода с изменениями и проверка отсутствия файла.</p>" + figure("02-file", "Рисунок 2 — Смена содержимого и удаление файла"),
    "<h3>3.1 Установка и настройка</h3><p>Роль caddy_deploy устанавливает пакет caddy из репозитория Debian. Параметры адреса, порта, каталога сайта и журнала вынесены в vars/main.yml. Ansible собирает /etc/caddy/Caddyfile из шаблона Jinja2 и отдельной задачей копирует index.html.</p><h3>3.2 Применение конфигурации</h3><p>Supervisor запускает процесс Caddy. При изменении шаблона обработчик выполняет caddy reload. Повторный запуск проверяет, потребовались ли новые изменения.</p>" + figure("03-deploy", "Рисунок 3 — Задачи роли и итоги двух запусков"),
    "<p>Для имени localhost Caddy выпускает сертификат через локальный центр сертификации [3]. При запросе curl проверяет цепочку по корневому сертификату стенда. Заголовок X-Lab-Number задан директивой header, запрос записан в журнал в формате JSON.</p>" + figure("04-https", "Рисунок 4 — Заголовки HTTPS-ответа и запись журнала") + figure("05-site", "Рисунок 5 — Страница localhost в Chrome"),
    "<p>Плейбук проверил исходное содержимое файла, изменил текст и удалил файл. Роль развернула собственную страницу с дополнительным заголовком. Запрос к https://localhost:8443/ прошёл проверку сертификата и вернул код 200. При повторном запуске роли число изменений составило 0.</p>",
    "<ol><li>ЛР 2. Ansible + Caddy. Методические указания, 6 с.</li><li>Ansible Community Documentation. Playbooks, inventory and built-in modules. docs.ansible.com/ansible/latest/</li><li>Caddy Documentation. Automatic HTTPS, Caddyfile directives. caddyserver.com/docs/</li></ol>"
]
cover = """<div class="center">Министерство науки и высшего образования Российской Федерации<br>Федеральное государственное автономное образовательное учреждение высшего образования<br>«Национальный исследовательский университет ИТМО»</div>
<div class="center" style="margin-top:42mm"><b>ОТЧЁТ</b><br>по лабораторной работе № 2<br>по дисциплине «Администрирование компьютерных сетей»<h2>«Ansible + Caddy»</h2></div>
<div style="margin:32mm 0 0 79mm">Выполнили<br>Блинова Полина　К3339<br>Трусова Светлана　К3340<br>Бандурин Егор　К3339<br>Веселков Матвей　К3341<br>Макаров Матвей　К3339<br><br>Преподаватель Н. Ю. Самохин</div>
<div class="bottom">Санкт-Петербург<br>2026</div>"""
css = """@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font:14pt/1.35 'Times New Roman',serif;color:#111}
section{position:relative;width:210mm;height:296mm;break-after:page;padding:20mm 18mm 19mm 26mm}section:last-child{break-after:auto}
h2{font-size:17pt}h3{font-size:14pt}p{text-align:justify;text-indent:1.25cm}code{font:10.5pt monospace}figure{margin:5mm 0;text-align:center}
img{max-width:100%;max-height:73mm}figcaption{font-size:12pt}.center,.bottom,h2{text-align:center}.bottom{position:absolute;bottom:15mm;left:0;right:0}
table{width:100%;border-collapse:collapse;font-size:12pt}th,td{border:1px solid #444;padding:5px;text-align:left}li{margin:3mm 0}
.toc{display:flex;align-items:baseline;margin:3mm 0}.toc i{flex:1;border-bottom:1px dotted #555;margin:0 2mm}"""
toc = "".join(f'<div class="toc">{t}<i></i>{i}</div>' for i, t in enumerate(titles, 3))
pages = [cover, "<h2>СОДЕРЖАНИЕ</h2>" + toc] + [
    "<h2>" + title + "</h2>" + body for title, body in zip(titles, contents)]
document = work / "report.html"
document.write_text('<meta charset="utf-8"><style>' + css + '</style>' + "".join(
    "<section>" + page + (f'<div class="bottom">{i}</div>' if i > 1 else "") +
    "</section>" for i, page in enumerate(pages, 1)))
pdf = root / "Ansible_Caddy_Lab2.pdf"
capture("--no-pdf-header-footer", "--print-to-pdf=" + str(work / "report.pdf"), url=document.as_uri())
assert all((shots / (name + ".png")).stat().st_size > 1000 for name in
           ("01-ping", "02-file", "03-deploy", "04-https", "05-site"))
data = (work / "report.pdf").read_bytes()
assert data.startswith(b"%PDF-")
pdf.write_bytes(data)
